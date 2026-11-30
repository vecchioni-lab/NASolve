"""Explicit ordinary dispatch for a held metal's first mixed XYZ/DNA-B return.

The native worker, process owner and registry receiver remain separate owners.
This entry only joins their qualified stages, preserving every numbered attempt.
"""
from copy import deepcopy
from dataclasses import dataclass
import math
import os
from pathlib import Path
import re
import time

from .campaign_process import exclusive_lock, run_owned_command, _group_alive
from .campaign_records import read_record, write_record, now
from .metal_mixed_input import bind_metal_mixed_input
from .refinement_inputs import _bound_path
from .refinement_mixed_execution import prepare_execution, refinement_command
from .refinement_mixed_checkpoint import (
    RECIPE, PROCESS_OWNER_SHA256, _process_owner_sha256,
    finish_execution, publish_completed_execution,
)


@dataclass(frozen=True)
class MixedRequest:
    """A checked input reference and bounded deadlines, never an inferred recipe."""
    reference: dict
    preflight_timeout_seconds: float = 120
    refinement_timeout_seconds: float = 600

    def __post_init__(self):
        for value in (self.preflight_timeout_seconds, self.refinement_timeout_seconds):
            if type(value) not in (int, float) or not math.isfinite(value) or not 0 < value <= 1800:
                raise ValueError('Mixed refinement requires finite deadlines between 0 and 1800 seconds')
        object.__setattr__(self, 'reference', deepcopy(self.reference))


def _validate(request, options):
    from .autorefine import AutoRefineError
    exact = dict(recipe=RECIPE, phenix_version='2.2.1-6174', use_experimental_phases=True,
        real_space_sites=False, adp_mode='group', refine_occupancies=False,
        anomalous_mode='fixed', refine_coordinates=True, auto_select_success=False,
        correct_native_parallelity=True, counted_pair_geometry=False, observe_declared_sites=False)
    for name, expected in exact.items():
        actual = options[name]
        if type(actual) is not type(expected) or actual != expected:
            raise AutoRefineError(f'Mixed refinement requires explicit {name}={expected!r}')
    if not isinstance(request, MixedRequest):
        raise AutoRefineError('Mixed refinement requires an explicit MixedRequest')
    for name in ('anomalous_groups', 'terminal_geometry_protection', 'counted_protocol',
                 'counted_pair_request', 'counted_frame', 'phosphate_request'):
        if options[name] is not None:
            raise AutoRefineError(f'Mixed refinement cannot combine {name} with its frozen input policy')
    if options['extra_restraints']:
        raise AutoRefineError('Mixed refinement requires restraints in its checked input, not extra overrides')
    cycles, processors = options['macro_cycles'], options['processor_count']
    if type(cycles) is not int or not 1 <= cycles <= 5:
        raise AutoRefineError('Mixed refinement requires one to five explicit macro cycles')
    if processors is not None and (type(processors) is not int or processors != 1):
        raise AutoRefineError('Mixed refinement requires one native process')
    python = options['phenix_python_executable']
    if python is None or not Path(python).expanduser().is_absolute():
        raise AutoRefineError('Mixed refinement requires an explicit absolute phenix.python path')
    expected = options['expected_registry_sha256']
    if not isinstance(expected, str) or re.fullmatch('[0-9a-f]{64}', expected) is None:
        raise AutoRefineError('Mixed refinement requires the admitted checkpoint registry record checksum')
    if not options['from_checkpoint']:
        raise AutoRefineError('Mixed refinement requires an explicit held construction checkpoint')
    if _process_owner_sha256() != PROCESS_OWNER_SHA256:
        raise AutoRefineError('Mixed refinement process owner differs from its qualified implementation')


def _run_phase(run, directory, command, phase, timeout, environment):
    """Persist live identity and closure using the existing bounded process owner."""
    from . import checkpoints as cp
    from .autorefine import AutoRefineError
    path = directory / f'mixed-{phase}-process.json'
    log = directory / ('phenix.refine.preflight.log' if phase == 'preflight' else 'phenix.refine.log')
    record = dict(schema_version=1, phase=phase, status='PREPARED', command=list(command),
        cwd=str(directory), timeout_seconds=timeout, process_owner_sha256=PROCESS_OWNER_SHA256,
        created_utc=now(), identity=None)
    write_record(path, record)
    start = time.monotonic()

    def started(identity):
        record.update(status='RUNNING', identity=deepcopy(identity))
        write_record(path, record, replace=True)

    try:
        code = run_owned_command(command, log_path=log, cwd=directory, environment=environment,
            timeout_seconds=timeout, on_process=started)
        identity = record['identity']
        alive = _group_alive(identity['pgid']) if identity is not None else None
        record.update(status='STOPPED', returncode=code, seconds=time.monotonic()-start,
            stopped_verified=alive is False, group_alive_after=alive, completed_utc=now())
        write_record(path, record, replace=True)
        if type(code) is not int or code != 0 or alive is not False:
            raise AutoRefineError(f'Mixed {phase} did not return a successful stopped process; retain {path}')
    except BaseException as exc:
        if record['status'] != 'STOPPED':
            record.update(status='RAISED', error=f'{type(exc).__name__}: {exc}',
                seconds=time.monotonic()-start, stopped_verified=getattr(exc, 'stopped_verified', False),
                completed_utc=now())
            write_record(path, record, replace=True)
        raise
    return cp._file_reference(path, run)


def _require_closed_attempts(run):
    """An abandoned owner is not permission to launch another native job."""
    from .autorefine import AutoRefineError
    from .campaign_records import path_in
    for directory in (run/'AutoRefine').iterdir():
        if re.fullmatch(r'round_[0-9]{3,}', directory.name) is None:
            continue
        for phase in ('preflight', 'refine'):
            path = path_in(run, f'AutoRefine/{directory.name}/mixed-{phase}-process.json')
            if not path.exists():
                continue
            record = read_record(path)
            closed = (record.get('process_owner_sha256') == PROCESS_OWNER_SHA256
                and record.get('stopped_verified') is True
                and (record.get('status') == 'RAISED' or
                     record.get('status') == 'STOPPED' and record.get('group_alive_after') is False))
            if not closed:
                raise AutoRefineError(f'Previous mixed process has unresolved ownership; inspect {path} before retrying')


def execute(run_directory, request, **options):
    """Dispatch only held construction → first mixed REVIEW; never auto-select."""
    from . import autorefine as ar, checkpoints as cp
    _validate(request, options)
    directory = None
    published = False
    try:
        run, registry = cp.read_registry(run_directory)
        # This lock covers explicit mixed callers; the ordinary guarded append
        # also refuses any competing registry writer, including other recipes.
        with exclusive_lock(run / 'AutoRefine/mixed-execution.lock'):
            run, registry = cp.read_registry(run)
            if registry.get('record_sha256') != options['expected_registry_sha256']:
                raise ar.AutoRefineError('Checkpoint registry changed before mixed refinement; preserve newer choices')
            parent = cp.resolve_checkpoint(registry, options['from_checkpoint'])
            if parent.get('kind') != 'metal-construction' or parent.get('usable') is not False:
                raise ar.AutoRefineError('Mixed refinement requires its held metal construction, not a continuation')
            _require_closed_attempts(run)
            bound = bind_metal_mixed_input(run, request_reference=request.reference, _registry=registry)
            if bound.receipt()['checkpoint_id'] != parent['id']:
                raise ar.AutoRefineError('Mixed input belongs to another held construction')
            checkpoint, directory = ar._allocate_round(run, registry, skip_existing=True)
            python = Path(options['phenix_python_executable']).expanduser().resolve()
            reference, command, _ = prepare_execution(run, checkpoint=checkpoint, parent=parent['id'],
                mixed_request=request.reference, python_executable=python,
                macro_cycles=options['macro_cycles'], _bound=bound)
            environment = dict(os.environ if options['environment'] is None else options['environment'])
            environment['PYTHONDONTWRITEBYTECODE'] = '1'
            progress = options['progress']
            if progress is not None:
                progress('Checking the mixed XYZ/B inputs and crystal connections', directory)
            preflight = _run_phase(run, directory, command, 'preflight', request.preflight_timeout_seconds, environment)
            command = refinement_command(run, reference, checkpoint=checkpoint,
                python_executable=python, preflight_returncode=0)
            if progress is not None:
                progress('Refining mobile coordinates and DNA group B factors', directory)
            refined = _run_phase(run, directory, command, 'refine', request.refinement_timeout_seconds, environment)
            sealed = finish_execution(run, reference, checkpoint=checkpoint, preflight_process=preflight,
                refinement_process=refined, phenix_version=options['phenix_version'])
            record = read_record(_bound_path(sealed, 'mixed execution', run))
            message = 'Mixed XYZ/B refinement completed for geometry and map review; the selected model is unchanged.'
            report = dict(schema_version=1, status='AUTOREFINE_REVIEW', message=message,
                created_utc=now(), checkpoint=checkpoint, parent_checkpoint=parent['id'],
                recipe=RECIPE, phenix_version=options['phenix_version'],
                scientific_acceptance='NOT_ASSESSED', selected_as_current=False,
                macro_cycles=options['macro_cycles'], processor_count=1,
                statistics=record['metrics'], execution=sealed, outputs=record['outputs'])
            publish_completed_execution(run, sealed, checkpoint=checkpoint,
                expected_registry_sha256=options['expected_registry_sha256'])
            published = True
            report_path = directory / 'report.json'
            write_record(report_path, report)
            ar._update_run_report(run, report)

            def output(role):
                ref = record['outputs'].get(role)
                return _bound_path(ref, 'mixed '+role, run) if ref is not None else None

            return ar.AutoRefineResult(status=report['status'], message=message, exit_code=0,
                run_directory=run, round_directory=directory, checkpoint_id=checkpoint,
                parent_checkpoint=parent['id'], report_path=report_path,
                log_path=directory/'phenix.refine.log', model_path=output('model'),
                model_cif=output('model_cif'), reflection_cif=None, map_coefficients=output('map_coefficients'),
                statistics=dict(record['metrics']), selected_as_current=False)
    except BaseException as exc:
        if directory is not None:
            write_record(directory/'mixed-failure.json', dict(schema_version=1,
                status='REPORT_INCOMPLETE' if published else 'INTERRUPTED' if isinstance(exc, KeyboardInterrupt) else 'FAILED',
                created_utc=now(), error=f'{type(exc).__name__}: {exc}', checkpoint_published=published,
                instruction='Preserve this numbered attempt and process records; never signal a saved PID.'))
        if isinstance(exc, (KeyboardInterrupt, SystemExit, ar.AutoRefineError)):
            raise
        raise ar.AutoRefineError(f'Mixed refinement stopped: {exc}') from exc
