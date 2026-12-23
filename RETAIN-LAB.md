# RETAIN-LAB

RETAIN-LAB is a local Streamlit prototype for a narrow educational retaining-wall calculation. It demonstrates a transparent Rankine pressure-to-force-and-moment workflow, interactive 3D teaching model with selectable orthographic views (isometric, wall profile, pressure face, and plan), orbit controls, persistent camera state, display-only backfill opacity control, independently toggleable pressure surface and arrows, subtly faceted wall shading, dimension callouts with witness lines and end ticks, a level-grade reference, data-mapped pressure-profile samples, a coordinated pressure color scale, and a compact layer-toggle legend, typed input validation, unsupported-case stop gates, and a versioned evidence bundle.

## Run locally

Use Python 3.10 or later. From this directory:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed by Streamlit, usually `http://localhost:8501`.

## Run tests

The project tests use Python's standard `unittest` runner; install the runtime dependencies first:

```bash
python -m unittest discover -s tests -v
```

The reference benchmark is a separate literal data file in `data/benchmark-rankine-rectangle.json`. Tests compare calculated values to its hand-derived targets. They also check direct Rankine-helper input validation, shared domain/UI numeric guardrails, exact numeric and label bounds, underflow-scale input rejection, input and result schemas and types, manifest fields and types, deterministic JSON UTF-8 and Unicode formatting, byte-identical ZIP exports, runtime dependency alignment and requirement fingerprinting, numeric fingerprint behavior, unrounded evidence values, fixed CSV column order, row-schema rejection, empty-row column-schema validation, numeric round-trips, and escaping of commas, quotes, and embedded line breaks. They check the calculation-step schedule, units and substitution precision, ledger force/moment invariants, profile spacing, linear soil pressure, constant surcharge, row-component sums, separate component resultants and moments, retained-height scaling, surcharge trends, malformed inputs, stop-gate precedence and aggregation, contact-pressure tolerance boundaries, exact checksum-index format and coverage, implementation and teaching-asset change rejection, blocked-run bundles and status-contract rejection, recursive JSON payload rejection, configured demo gate defaults and provenance, last-submitted result labeling, and graceful Streamlit startup, including duplicate-key, over-nested, and schema-invalid demo JSON, saved-run shape, supported-status, fingerprint recovery, run-submission, and export recovery, including malformed CSV result types.

Saved-run display and evidence export reject records where manifest provenance or result status disagrees with its associated input or result payload.
Result validation also enforces fixed force-ledger identities and calculation-step descriptors. It checks action signs, ledger totals, ratios, step values, pressure-profile components and resultants, component moments, resultant equilibrium, eccentricity, contact state, and calculated contact pressures within a 1e-9 software tolerance; it does not recalculate results from inputs.

For optional lint and format checks, install `requirements-dev.txt`, then run `ruff check app.py retain_lab tests` and `ruff format --check app.py retain_lab tests`.

## Supported method

The app release is 0.1.39; it uses input schema 2.0.0 and calculation method release 0.1.1. The [method card](docs/method-card.md) summarizes the supported calculation. The [engineering specification](docs/engineering-specification.md) defines the typed input API, serialized schemas, UI run lifecycle, coordinates, signs, units, software bounds, result states, evidence identity and integrity limits, and verification mapping. The method supports only a vertical wall, level drained cohesionless backfill, Rankine active pressure, uniform surcharge, a synthetic solid-rectangle wall mass, and a simple base-friction representation. The interface intentionally blocks water, sloping or cohesive backfill, seismic demand, interacting terraces, and geogrid effects.

Displayed sliding and moment ratios are arithmetic components, not pass/fail judgments. Linear base pressures are withheld unless the resultant remains within the middle third. Bearing resistance, global stability, settlement, drainage, product-specific behavior, structural/internal capacity, code compliance, and permit requirements are not assessed.

## Evidence bundle

Each run can be downloaded as a ZIP containing `manifest.json`, `checksums.sha256`, `input.json`, `result.json`, calculation steps, force ledger, pressure profile, the engineering specification, method card, project references, and the work-package scope map. Export requires the exact top-level and nested manifest field sets and checks stored fingerprints and run metadata against the record and current implementation, including a manifest fingerprint that covers its timestamp. It confirms bundled documents match their fingerprinted project copies and stops if recorded information changes after calculation or a required document is missing; it does not recompute equations or authenticate who created the bundle. The UI reports missing or inaccessible project files and provides a recovery message. The checksum index lists SHA-256 digests for every other file and can help detect accidental changes; it is not a signature. The specification defines readable JSON formatting, canonical fingerprint serialization, numeric identity behavior, implementation file ordering, and run-ID derivation. Identical input representations, implementation contents, and environment records produce the same run ID; timestamps and ZIP metadata vary by run.

## Data handling

The prototype runs locally and has no database or external API. It does not save runs unless the user downloads the evidence bundle. Starter values and stop-gate defaults come from `data/demo.json`; unchanged scenarios keep that file's provenance, while edits are tagged as hypothetical input. Do not enter sensitive personal or project data into this educational prototype.

## Project structure

- `app.py` — Streamlit interface and display states
- `retain_lab/domain.py` — typed inputs, provenance, validation, numeric software guardrails
- `retain_lab/gravity_screen.py` — pure calculation functions and result objects
- `retain_lab/services.py` — versioned run manifests and ZIP/JSON/CSV exports
- `retain_lab/visuals.py` — interactive Plotly 3D wall and backfill teaching model
- `pyproject.toml` — package metadata, runtime dependencies, and application release
- `data/` — synthetic starter case and independent benchmark
- `docs/method-card.md` — supported method and explicit limitations
- `docs/engineering-specification.md` — coordinates, equations, units, validation bounds, result states, and test traceability
- `docs/implementation-scope.md` — prototype traceability to selected work packages
- `docs/references.md` — project-context sources, separate from the calculation basis
- `requirements.txt` — Streamlit and Plotly runtime dependencies
- `requirements-dev.txt` — optional lint tooling
- `tests/` — benchmark, invariant, stop-state, and export tests
