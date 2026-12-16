"""Persistent, user-level NASolve configuration."""

from __future__ import annotations

import json
import os
import sys
import tempfile
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Mapping


class ConfigError(RuntimeError):
    """Raised when NASolve's saved configuration cannot be read or written."""


@dataclass
class PhenixSettings:
    root: str | None = None
    setup_script: str | None = None
    version: str | None = None
    executables: dict[str, str] = field(default_factory=dict)
    validated_utc: str | None = None


@dataclass
class CootSettings:
    executable: str | None = None
    version: str | None = None
    validated_utc: str | None = None


@dataclass
class WorkspaceSettings:
    dataset: str | None = None
    run: str | None = None


@dataclass
class AppConfig:
    schema_version: int = 1
    phenix: PhenixSettings = field(default_factory=PhenixSettings)
    coot: CootSettings = field(default_factory=CootSettings)
    workspace: WorkspaceSettings = field(default_factory=WorkspaceSettings)
    private_donors: bool = True


def default_config_path(
    environ: Mapping[str, str] | None = None,
    home: Path | None = None,
) -> Path:
    """Return a platform-appropriate user config path without external packages."""
    env = os.environ if environ is None else environ
    override = env.get("NASOLVE_CONFIG_FILE")
    if override:
        return Path(override).expanduser()

    user_home = Path.home() if home is None else home
    if sys.platform == "darwin":
        return user_home / "Library" / "Application Support" / "NASolve" / "config.json"
    if os.name == "nt":
        base = Path(env.get("APPDATA", user_home / "AppData" / "Roaming"))
        return base / "NASolve" / "config.json"
    base = Path(env.get("XDG_CONFIG_HOME", user_home / ".config"))
    return base / "nasolve" / "config.json"


# Earlier schema-1 writers discard unknown keys on unrelated workspace saves.
# Keep an explicit stop beside this config as well as inside it. Only an
# explicit opt-in can clear it. Status checks never create or migrate files.
_PAUSE_BYTES = b"NASolve private donors off v1\n"


def _pause_marker(config_path: Path) -> Path:
    return config_path.with_name(config_path.name + ".private-donors-off")


def _paused(config_path: Path) -> bool:
    try:
        _pause_marker(config_path).lstat()
    except FileNotFoundError:
        return False
    except OSError as exc:
        raise ConfigError(f"Cannot check private donor preference: {exc}") from exc
    return True


def _record_pause(config_path: Path) -> None:
    marker = _pause_marker(config_path)
    if not _paused(config_path):
        # An interruption even before the write completes keeps lookup off.
        with marker.open("xb") as handle:
            handle.write(_PAUSE_BYTES)


def _clear_pause(config_path: Path) -> None:
    marker = _pause_marker(config_path)
    if _paused(config_path):
        if (marker.is_symlink() or not marker.is_file()
                or marker.stat().st_size != len(_PAUSE_BYTES) or marker.read_bytes() != _PAUSE_BYTES):
            raise ConfigError(f"Cannot remove an unrecognized privacy marker: {marker}")
        marker.unlink()


def load_config(path: Path | None = None) -> AppConfig:
    config_path = default_config_path() if path is None else Path(path)
    paused = _paused(config_path)
    if not config_path.exists():
        return AppConfig(private_donors=not paused)
    try:
        payload = json.loads(config_path.read_text(encoding="utf-8"))
        if not isinstance(payload, Mapping):
            raise TypeError("configuration root must be a JSON object")
        phenix_payload = payload.get("phenix", {})
        coot_payload = payload.get("coot", {})
        workspace_payload = payload.get("workspace", {})
        private_donors = payload.get("private_donors", True)
        if not isinstance(private_donors, bool):
            raise TypeError("private_donors must be true or false")
        if not isinstance(phenix_payload, Mapping):
            raise TypeError("phenix configuration must be a JSON object")
        if not isinstance(coot_payload, Mapping):
            raise TypeError("coot configuration must be a JSON object")
        if not isinstance(workspace_payload, Mapping):
            raise TypeError("workspace configuration must be a JSON object")
        workspace_dataset = workspace_payload.get("dataset")
        workspace_run = workspace_payload.get("run")
        if workspace_dataset is not None and not isinstance(workspace_dataset, str):
            raise TypeError("workspace dataset must be a string or null")
        if workspace_run is not None and not isinstance(workspace_run, str):
            raise TypeError("workspace run must be a string or null")
        executables = phenix_payload.get("executables", {})
        if not isinstance(executables, Mapping) or not all(
            isinstance(key, str) and isinstance(value, str)
            for key, value in executables.items()
        ):
            raise TypeError("phenix executables must be a string-to-string object")
        return AppConfig(
            schema_version=int(payload.get("schema_version", 1)),
            private_donors=private_donors and not paused,
            phenix=PhenixSettings(
                root=phenix_payload.get("root"),
                setup_script=phenix_payload.get("setup_script"),
                version=phenix_payload.get("version"),
                executables=dict(executables),
                validated_utc=phenix_payload.get("validated_utc"),
            ),
            coot=CootSettings(
                executable=coot_payload.get("executable"),
                version=coot_payload.get("version"),
                validated_utc=coot_payload.get("validated_utc"),
            ),
            workspace=WorkspaceSettings(
                dataset=workspace_dataset,
                run=workspace_run,
            ),
        )
    except (OSError, TypeError, ValueError, json.JSONDecodeError) as exc:
        raise ConfigError(f"Could not read NASolve configuration {config_path}: {exc}") from exc


def save_config(config: AppConfig, path: Path | None = None, *, enable_private_donors: bool = False) -> Path:
    """Save atomically, retaining any newer personal pause on ordinary saves."""
    config_path = default_config_path() if path is None else Path(path)
    temporary: Path | None = None
    try:
        config_path.parent.mkdir(parents=True, exist_ok=True)
        payload = asdict(config)
        if enable_private_donors or (config.private_donors and load_config(config_path).private_donors):
            del payload["private_donors"]
        else:
            _record_pause(config_path)
            payload["private_donors"] = False
        data = json.dumps(payload, indent=2, sort_keys=True) + "\n"
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=config_path.parent,
            prefix=".nasolve-", suffix=".tmp", delete=False,
        ) as handle:
            handle.write(data)
            temporary = Path(handle.name)
        os.replace(temporary, config_path)
        if enable_private_donors:
            # Clear last. An incomplete enable must leave the pause in force.
            _clear_pause(config_path)
    except (OSError, TypeError) as exc:
        if temporary is not None:
            try:
                temporary.unlink(missing_ok=True)
            except OSError:
                pass
        raise ConfigError(f"Could not save NASolve configuration {config_path}: {exc}") from exc
    return config_path
