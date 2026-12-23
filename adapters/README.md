Raw output → canonical scene, no silent repair, unstated = unknown.
Implemented: `canonical_json.py`, `mjcf.py` (Stage 3 R2S2R object packages;
floor/gravity absence recorded in `raw_observations`, not repaired),
`hifi_objects.py` (Stage 6 HiFiScenes `objects.json` part records +
optional USD physics metadata when `pxr` is importable, plus a separate
rigid-group scene; group mass never allocated to parts, supports never
inferred). Import it as `from adapters.hifi_objects import
HiFiObjectsAdapter`.
Planned: URDF/GLB (Proxima, Dallas go required).
