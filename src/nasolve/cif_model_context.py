"""Read-only ordinary-model context for explicit dictionary requests.

This compiler checks standard phosphodiester connectivity using the ordinary
phosphate auditor. It does not qualify a source dictionary, edit a model, assign
protonation, interpret NAR stack edges or enable automatic PostMR adoption.
"""
from copy import deepcopy
from hashlib import sha256
from math import dist, isfinite
from pathlib import Path
import re

from .backbone import requested_backbone_policy
from .cif_dictionary_sites import _links, _model_inventory, _need, _read
from .cif_dictionary_store import _bytes, _json
from .phosphate import _atoms, _MAX_PO, UnverifiedIncomingPhosphate, audit_phosphates, requested_op3_sites

POLICY_ID = 'cif-prepared-model-context-v1'
SULFUR_POLICY_ID = 'cif-prepared-model-phosphorothioate-context-v1'
_BACKBONE = {"O5'", "C5'", "C3'", "O3'"}
_PHOSPHATE = {'P', 'OP1', 'OP2', 'OP3'}


def _intent(report):
    _need(isinstance(report, dict) and isinstance(report.get('post_mr_plan'), dict),
          'Require a frozen ordinary post-MR plan')
    allowed = requested_op3_sites(report)
    backbone = requested_backbone_policy(report)
    _need(not backbone['experimental_passthrough_sites'],
          'Nonstandard backbone needs a separately qualified context adapter')
    postmr = report.get('postmr')
    _need(postmr is None or isinstance(postmr, dict), 'Malformed frozen PostMR report')
    if isinstance(postmr, dict) and 'backbone_chemistry' in postmr:
        actual = postmr['backbone_chemistry']
        fields = ('schema_version', 'default', 'sites', 'experimental_passthrough_sites')
        _need(isinstance(actual, dict) and all(k in actual for k in fields)
              and _bytes({k: actual[k] for k in fields}) == _bytes({k: backbone[k] for k in fields}),
              'PostMR backbone context differs from frozen intent')
    plan = dict(allow_op3_sites=list(allowed), backbone_policy=backbone)
    if 'phosphate_intent' in report['post_mr_plan']:
        plan['phosphate_intent'] = deepcopy(report['post_mr_plan']['phosphate_intent'])
    if 'phosphorothioate_recipe' in report['post_mr_plan']:
        from .phosphorothioate_recipe import phosphorothioate_manifest_path
        ref = report['post_mr_plan']['phosphorothioate_recipe']
        phosphorothioate_manifest_path(ref)
        plan['phosphorothioate_recipe'] = deepcopy(ref)
    return _json(_bytes(dict(post_mr_plan=plan)))


def _local_backbone(model, intent, codes, *, review_open=False, phosphorothioates=None):
    """Measure the written ASU. Only the review reader can retain an unverified incoming end."""
    model = Path(model); data = _read(model); lines = data.decode('utf-8').splitlines()
    _need(not any(l.startswith(('MODEL ', 'ENDMDL')) for l in lines),
          'Explicit MODEL records need a separately reviewed model selector')
    for line in lines:
        if not line.startswith(('ATOM  ', 'HETATM')): continue
        _need(len(line) >= 54 and all(isfinite(float(line[i:i+8])) for i in (30, 38, 46)),
              'Require finite complete model coordinates')
    sites = _model_inventory(model)
    _need(all(any(r['code'] == c for r in sites.values()) for c in codes),
          'Selected component is absent from the prepared model')
    selected = {s for s, r in sites.items() if r['code'] in codes}
    phosphorus = {s for s, r in sites.items() if 'P' in r['atoms']}
    relevant = selected | phosphorus
    for site, row in sites.items():
        names = row['atoms']
        _need(not names & {'O1P', 'O2P', 'O3P', 'O3*', 'O5*', 'C3*', 'C5*'},
              'Prepared-model context requires canonical backbone atom names')
        if site not in relevant: continue
        _need(re.fullmatch(r'[A-Za-z0-9_]:-?[0-9]+', site) is not None
              and _BACKBONE <= names, 'Incomplete or unsupported standard backbone at '+site)
        _need('P' in names or not names & _PHOSPHATE, 'Incomplete phosphate at '+site)
    plan = intent['post_mr_plan']
    _need(set(plan['backbone_policy']['sites']) <= set(sites), 'Frozen backbone intent names an absent site')
    open_sites = ()
    try:
        audit = audit_phosphates(model, allow_op3_sites=tuple(plan['allow_op3_sites']),
                                 inspect_sites=tuple(sorted(phosphorus)),
                                 **({'phosphorothioates': phosphorothioates} if phosphorothioates else {}))
    except UnverifiedIncomingPhosphate as error:
        if not review_open:
            raise
        open_sites, audit = error.sites, error.audit
        _need(not audit['removed'], 'Unrequested internal OP3 remains at ' +
              ', '.join(row['site'] for row in audit['removed']))
    pairs = sorted([row['incoming_site'], row['site']] for row in audit['checked'] if row['incoming_site'] is not None)
    # The ordinary audit respects chain/TER boundaries. An additional nearby
    # endpoint across such a boundary must not silently become a free terminus.
    atoms = _atoms(lines)
    contacts = sorted([o.site, p.site] for p in atoms if p.name == 'P'
                      for o in atoms if o.name == "O3'" and dist(o.xyz, p.xyz) <= _MAX_PO)
    _need(contacts == pairs, 'Unexplained O3-prime/P contact across a boundary or within a residue')
    _links(model, [], pairs)  # Reuse the complete unbranched-link contract.
    outgoing = dict(pairs)
    for a, b in pairs:
        _need(_BACKBONE <= sites[a]['atoms'], 'Incoming backbone endpoint is incomplete at '+a)
    for site in outgoing:
        visited = set(); current = site
        while current in outgoing:
            _need(current not in visited, 'Cyclic backbone needs a separately qualified context adapter')
            visited.add(current); current = outgoing[current]
    for row in audit['checked']:
        _need(row['outgoing_site'] == outgoing.get(row['site']), 'Audited backbone endpoints disagree')
    _need(audit['input_sha256'] == sha256(data).hexdigest() and _read(model) == data,
          'Prepared model changed during context derivation')
    return sites, pairs, audit, open_sites


def derive_prepared_model_context(model, report, components, *, phosphorothioates=None):
    """Derive exact selected sites and audited, acyclic local backbone links.

    A missing explicit OP3 request is never filled from coordinate presence.
    Numbering, sequence order and NAR pairing/stacking are not covalent evidence.
    Source chemistry and full-model native qualification remain separate gates.
    """
    _need(isinstance(components, (list, tuple)) and 1 <= len(components) <= 16
          and all(isinstance(c, str) and re.fullmatch(r'[A-Za-z0-9]{1,3}', c) for c in components)
          and len(set(components)) == len(components), 'Require one to sixteen unique selected components')
    codes = sorted(components); intent = _intent(report)
    has_sulfur = 'phosphorothioate_recipe' in intent['post_mr_plan']
    _need(has_sulfur == bool(phosphorothioates)
          and (not has_sulfur or set(phosphorothioates) <= set(codes)),
          'Phosphorothioate recipe needs its bound sources and all selected components')
    model = Path(model)
    sites, pairs, audit, _ = _local_backbone(model, intent, codes, phosphorothioates=phosphorothioates)
    incoming = {b: a for a, b in pairs}; outgoing = dict(pairs)
    contexts = {code: [dict(site=s, incoming_site=incoming.get(s), outgoing_site=outgoing.get(s),
        five_prime_state='linked' if s in incoming else 'phosphate' if 'P' in sites[s]['atoms'] else 'free_OH',
        three_prime_state='linked' if s in outgoing else 'free_OH')
        for s in sorted(sites) if sites[s]['code'] == code] for code in codes}
    _links(model, [c for group in contexts.values() for c in group], pairs)
    digest = audit['input_sha256']
    _need(sha256(_read(model)).hexdigest() == digest,
          'Prepared model changed during context derivation')
    chemistry = {}
    if has_sulfur:
        for code, authority in phosphorothioates.items():
            fields = ('site', 'incoming_site', 'outgoing_site', 'five_prime_state', 'three_prime_state')
            declared = [{k: row.get(k) for k in fields} for row in authority['contexts']]
            _need(sorted(declared, key=lambda row: row['site']) == contexts[code],
                  'Declared phosphorothioate flanks differ from model connectivity')
        chemistry = {row['site']: row['chemistry'] for row in audit['checked'] if 'chemistry' in row}
        _need(set(chemistry) == {row['site'] for group in phosphorothioates.values() for row in group['contexts']},
              'Phosphorothioate chemistry does not cover the declared sites')
    return dict(schema_version=2 if has_sulfur else 1,
                policy_id=SULFUR_POLICY_ID if has_sulfur else POLICY_ID, model_sha256=digest,
                components=codes, intent=intent, contexts=contexts, expected_links=pairs,
                **({'phosphorothioate_sites': chemistry} if has_sulfur else {}),
                phosphate_audit=audit, scientific_qualification='NOT_ASSESSED')


def validate_prepared_model_context(model, record, *, phosphorothioates=None):
    """Reconstruct the declaration from the frozen model and minimal intent."""
    _declared_topology(record)
    _need('intent' in record and 'components' in record, 'Incomplete prepared-model context')
    expected = derive_prepared_model_context(model, record['intent'], record['components'],
                                            phosphorothioates=phosphorothioates)
    _need(_bytes(record) == _bytes(expected), 'Prepared-model context differs from its frozen derivation')
    return expected


def _declared_topology(record):
    fields = ('schema_version', 'policy_id', 'components', 'intent', 'contexts', 'expected_links')
    _need(isinstance(record, dict) and all(k in record for k in fields)
          and type(record['schema_version']) is int
          and (record['schema_version'], record['policy_id']) in ((1, POLICY_ID), (2, SULFUR_POLICY_ID)),
          'Unsupported prepared-model topology')
    if record['schema_version'] == 2:
        _need(isinstance(record.get('phosphorothioate_sites'), dict) and record['phosphorothioate_sites'],
              'Phosphorothioate sites are missing from prepared topology')
        fields += ('phosphorothioate_sites',)
    return {k: record[k] for k in fields}


def _polymer_sites(data, components):
    """Identify PDB polymer atoms and canonical, selected or assembled HETATM nucleotides."""
    from .cif_attachment_sites import _model as site_elements
    from .postmr import _CANONICAL_NUCLEOTIDE_CODES

    atom_sites = {(line[21:22].strip() or '_') + ':' + str(int(line[22:26]))
                  for line in data.decode('utf-8').splitlines()
                  if line.startswith('ATOM  ') and line[76:78].strip().upper() not in {'H', 'D'}}
    polymer_codes = _CANONICAL_NUCLEOTIDE_CODES.union(components)
    result = {}
    for site, row in site_elements(data).items():
        code, atoms = row['component'], row['atoms']
        if code in {'HOH', 'DOD', 'WAT', 'H2O', 'D2O', 'OH2'}:
            continue
        if site not in atom_sites and code not in polymer_codes and not _BACKBONE <= atoms.keys():
            continue
        heavy = {name: element for name, element in atoms.items() if element not in {'H', 'D'}}
        if heavy:
            result[site] = dict(component=code, heavy_atoms_sha256=sha256(_bytes(heavy)).hexdigest())
    return result


def prepared_model_topology(record, *, model=None):
    """Bind sulfur checkpoint identities to the exact original coordinate file."""
    topology = _declared_topology(record)
    if topology['schema_version'] == 2:
        if model is not None:
            data = _read(model)
            _need(sha256(data).hexdigest() == record.get('model_sha256'),
                  'Polymer identity requires the original model matching the prepared checksum')
            topology['polymer_sites'] = _polymer_sites(data, topology['components'])
        else:
            identities = record.get('polymer_sites')
            _need('model_sha256' not in record and isinstance(identities, dict) and identities,
                  'Sulfur checkpoint topology requires heavy-atom identities from the original model')
            for site, row in identities.items():
                _need(isinstance(site, str) and isinstance(row, dict) and set(row) == {'component', 'heavy_atoms_sha256'}
                      and isinstance(row['component'], str) and re.fullmatch(r'[A-Za-z0-9]{1,3}', row['component'])
                      and isinstance(row['heavy_atoms_sha256'], str) and re.fullmatch(r'[0-9a-f]{64}', row['heavy_atoms_sha256']),
                      f'Incomplete polymer heavy-atom identity at {site}')
            topology['polymer_sites'] = identities
    return deepcopy(topology)


def validate_prepared_model_topology(model, record, *, phosphorothioates=None):
    """Apply the existing connectivity audit to a later manual/refined model."""
    frozen = prepared_model_topology(record)
    _need(record == frozen, 'Unexpected prepared-model topology fields')
    if 'polymer_sites' in frozen:
        expected = frozen.pop('polymer_sites')
        data = _read(model)
        observed = _polymer_sites(data, frozen['components'])
        changed = sorted(site for site in expected.keys() | observed.keys()
                         if expected.get(site) != observed.get(site))
        _need(not changed, 'Polymer component or heavy-atom identity differs at ' + ', '.join(changed))
    actual = derive_prepared_model_context(model, frozen['intent'], frozen['components'],
                                          phosphorothioates=phosphorothioates)
    if 'polymer_sites' in record:
        _need(sha256(data).hexdigest() == actual['model_sha256'], 'Model changed during polymer identity audit')
    _need(_declared_topology(actual) == frozen,
          'Model identities or phosphate links differ from checked preparation')
    return actual['phosphate_audit']
