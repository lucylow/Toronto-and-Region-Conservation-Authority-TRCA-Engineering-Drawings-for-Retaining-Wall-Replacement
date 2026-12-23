# RETAIN-LAB engineering specification

**Application release:** 0.1.39  
**Calculation method:** `rankine-active-level-drained-rectangular-screen-v0.1`, method release 0.1.1  
**Input schema:** 2.0.0  
**Specification status:** Educational prototype specification; not a design basis

## Version and change control

The application release identifies the packaged app and its user-facing behavior. The input-schema version identifies accepted field names, types, provenance values, and numeric bounds. The method version identifies the calculation assumptions, equations, supported conditions, and result-state logic.

Change the input-schema version when serialized input fields, field types, provenance values, or accepted bounds change. Change the method version when its equations, assumptions, supported method envelope, or contact-state logic changes. Change the application release when packaging or user-visible behavior changes. The current schema version records tightened numeric bounds; field names are unchanged. RETAIN-LAB does not implement automatic input migration.

The evidence fingerprint also covers this specification and the scope documents. A documentation change after a run therefore requires a new run before export, even when the calculation method is unchanged.

## Purpose and boundary

This specification defines the calculation and software behavior implemented by RETAIN-LAB. It supports an educational portfolio demonstration of a restricted calculation chain. It does not define site design criteria, a retaining-wall design, or construction requirements.

The model uses a synthetic two-dimensional wall cross-section with a one-metre out-of-plane length. All inputs are synthetic or hypothetical. The application does not use project survey, geotechnical investigation, product, code, or permit data.

## Supported physical idealization

The retained-soil surface is horizontal. The wall face is vertical and smooth. The backfill is drained and cohesionless. The wall is assumed to move enough to mobilize Rankine active conditions. Soil unit weight and friction angle are uniform with depth.

Lateral actions include soil self-weight pressure and a uniform surcharge represented by constant lateral pressure. The application credits no passive resistance. The model does not represent hydrostatic pressure, surface slope, cohesion, seismic demand, interacting terraced walls, geogrid reinforcement, point or line loads, or construction-stage loads.

The wall is a single solid rectangle of height `H` and base width `B`. Its equivalent unit weight is an input used to calculate self-weight and centroid. The model does not represent a segmental product, stem-and-base geometry, reinforcement, connections, or embedded depth.

Only six unsupported conditions have selectable stop gates: groundwater or hydrostatic pressure, sloping backfill, cohesive backfill, seismic demand, interacting terrace, and geogrid reinforcement. Point or line loads and construction-stage conditions have no corresponding input field or automatic detector. Their absence from the stop-gate list does not extend the supported method.

## Coordinate and sign convention

Depth `z` is measured vertically downward from the retained-soil crest, with `0 ≤ z ≤ H`. The base is at `z = H`. Lateral pressure is positive toward the wall.

The base coordinate `x` begins at the toe and increases toward the heel. The wall-weight resultant acts at `x = B/2`. The net vertical resultant is reported as `xR` measured from the toe. Eccentricity is `e = B/2 − xR`; positive `e` means the resultant shifts toward the toe.

Toe pressure increases with positive `e`; heel pressure decreases. Positive lateral action creates overturning moment about the toe. Positive wall-weight moment resists that overturning action.

## Typed input API and serialized input

The calculation API accepts a `DesignInputSet` Python dataclass. Its nested fields must be `SoilParameters`, `WallParameters`, `LoadParameters`, and `UnsupportedConditions` instances. `calculate` does not accept or parse arbitrary JSON or dictionaries. The app serializes the typed object with `dataclasses.asdict` when it writes `input.json` to an evidence bundle.

The JSON-compatible `input.json` object has exactly these top-level fields: `case_name`, `provenance`, `soil`, `wall`, `loads`, and `unsupported`. The input schema version is stored in `manifest.json`; `input.json` has no `schema_version` field.

The starter file `data/demo.json` uses the same exact top-level and nested fields. All six unsupported-condition flags must be present explicitly. Duplicate JSON object keys, missing fields, and unexpected fields stop app startup and show recovery guidance. Duplicate keys are rejected rather than silently keeping the last value.

```json
{
  "case_name": "Synthetic example",
  "provenance": "synthetic_demo",
  "soil": {
    "unit_weight_kN_m3": 18.0,
    "friction_angle_deg": 30.0
  },
  "wall": {
    "retained_height_m": 2.0,
    "base_width_m": 1.0,
    "equivalent_unit_weight_kN_m3": 24.0,
    "base_friction_coefficient": 0.5
  },
  "loads": {
    "uniform_surcharge_kPa": 0.0
  },
  "unsupported": {
    "groundwater_or_hydrostatic_pressure": false,
    "sloping_backfill": false,
    "cohesive_backfill": false,
    "seismic_demand": false,
    "interacting_terrace": false,
    "geogrid_reinforcement": false
  }
}
```

Schema version `2.0.0` records the current accepted numeric bounds. The field names remain unchanged from the prior schema version.

| Input | Serialized field | Python/JSON type | Symbol | Units | Inclusive software bounds |
|---|---|---|---:|---|---:|
| Case label | `case_name` | `str` / string | — | — | 1–80 characters; not whitespace-only |
| Provenance | `provenance` | `str` / string | — | — | `synthetic_demo` or `hypothetical_user_input` |
| Retained height | `wall.retained_height_m` | `int` or `float` / number | `H` | m | `0.01–10` |
| Base width | `wall.base_width_m` | `int` or `float` / number | `B` | m | `0.01–10` |
| Soil unit weight | `soil.unit_weight_kN_m3` | `int` or `float` / number | `γ` | kN/m³ | `0.1–30` |
| Soil friction angle | `soil.friction_angle_deg` | `int` or `float` / number | `φ` | degrees | `0.1–44.9` |
| Equivalent wall unit weight | `wall.equivalent_unit_weight_kN_m3` | `int` or `float` / number | `γwall` | kN/m³ | `0.1–30` |
| Base friction coefficient | `wall.base_friction_coefficient` | `int` or `float` / number | `μ` | dimensionless | `0–1` |
| Uniform surcharge | `loads.uniform_surcharge_kPa` | `int` or `float` / number | `q` | kPa | `0–1000` |
| Unsupported flags | Six named fields under `unsupported` | `bool` / boolean | — | — | Each must be exactly `true` or `false` |

The numeric limits are inclusive software guardrails. The typed validator and Streamlit controls use the same limits. They prevent invalid or numerically unsafe inputs. They are not engineering ranges, design recommendations, code limits, or acceptance criteria. A zero surcharge and a zero base-friction coefficient are valid inputs. With `μ = 0`, the represented base-friction resistance and sliding ratio are zero.

Numeric fields accept Python integers or floats, excluding booleans. Validation converts each numeric value to a float for checking finite representation and bounds. It does not replace the original dataclass value. Calculation uses local float conversions, but serialization retains whether a supplied value was an integer or float. Therefore numerically equivalent inputs such as `1` and `1.0` can produce different canonical input fingerprints and run IDs.

`case_name` must contain at least one non-whitespace character and must not exceed 80 characters. The accepted text is not trimmed. `provenance` must match one of the two declared values. The six stop-gate attributes default to `false` in the typed input model.

### Meaning of the numeric parameters

| Parameter | Meaning in this implementation | Not inferred or represented |
|---|---|---|
| `soil.unit_weight_kN_m3` | One constant soil unit weight used directly with depth. | The app does not classify it as total, moist, saturated, or effective unit weight. It does not convert it for groundwater. |
| `soil.friction_angle_deg` | One constant drained friction angle used in `Ka`. | No depth variation, wall friction, or site-specific parameter selection is modeled. |
| `loads.uniform_surcharge_kPa` | A uniform surface surcharge applied over the retained height as `Ka q`. | No traffic-specific, point-load, line-load, or construction-stage load distribution is modeled. |
| `wall.equivalent_unit_weight_kN_m3` | Unit weight multiplied by the full rectangle dimensions to obtain `W`. | No product density, stem/base geometry, voids, reinforcement, or segment weight is inferred. |
| `wall.base_friction_coefficient` | An assumed dimensionless coefficient multiplied by `W` to obtain `Rslide`. | The app does not derive `μ` from soil friction angle or model interface cohesion, anchors, or passive resistance. |

All parameter meanings are software definitions. The app does not select or recommend input values for a real site.

## Validation order and result precedence

`calculate` validates before inspecting stop gates. Validation is fail-fast; it raises the first `InputValidationError` encountered rather than aggregating input errors. Checks proceed in this order:

1. The root value must be a `DesignInputSet` instance.
2. The soil, wall, loads, and unsupported attributes must be instances of their declared dataclass types.
3. `case_name` and `provenance` must be strings, and each stop-gate attribute must be an actual boolean.
4. The case label must be nonblank and no longer than 80 characters; provenance must be allowed.
5. Numeric fields are checked in this order: retained height, base width, soil unit weight, friction angle, wall unit weight, base friction coefficient, and surcharge. Each must be an integer or float but not a boolean, convert to a finite float, and fall within its inclusive bound.

Invalid input raises `InputValidationError`, a `ValueError` subclass, and produces no `CalculationResult`. If validation succeeds and one or more stop gates are true, the calculation returns a blocked result. All active gate labels are returned in the declared field order. A blocked result contains no values, ledger rows, pressure-profile rows, or calculation steps.

The standalone `rankine_active_coefficient` helper has a separate API contract. A wrong type raises `TypeError`. A non-finite angle or an angle outside `0 < φ < 45°` raises `ValueError`. The main input contract is narrower at `0.1–44.9°`.

| Input state | Calculation outcome | Serialized result |
|---|---|---|
| Validation fails | `calculate` raises `InputValidationError`; the UI clears the prior saved run. | No `CalculationResult` is created. |
| Validation passes and one or more stop gates are true | Calculation is blocked before any supported-method equations run. | `BLOCKED_UNSUPPORTED_CONDITION`; numerical result collections are empty. |
| Validation passes and every stop gate is false | The restricted arithmetic chain runs. | `ILLUSTRATIVE_RESULT`; this is not a design pass/fail state. |

## Streamlit run lifecycle and provenance

The Streamlit form calculates only after the user selects **Run educational screen**. Form widgets buffer edits in the browser, so unsent edits are not available to the Python app. Before rendering a saved record, the app checks its input, result, and manifest fingerprints, validates the manifest schema, and confirms that manifest provenance and result status match their payloads. It also checks the field types required by the display. An incomplete or changed record is cleared and the user is asked to submit again. The saved result remains displayed until the next submission. Whenever a result is displayed, an information message states that it represents the last submitted run and that form edits are not applied until submission.

A validation error on submission clears the saved result and displays the error. A missing or unreadable project file during run-record creation also clears the saved result and asks the user to restore access before submitting again. An I/O or integrity error during export withholds the ZIP download but leaves the submitted result displayed with recovery guidance.

The app assigns `synthetic_demo` only when all seven numeric values and the case label match the bundled demo and all stop gates are false. Any difference is labeled `hypothetical_user_input`. This provenance describes how the current UI inputs compare with the demo; it does not verify external evidence or establish that values came from a real site.

A valid run with an active stop gate is saved as a blocked run. Its gate labels and blocked status remain available for display and evidence export. No numerical results are produced for that run.

## Equations and units

The Rankine active coefficient is

`Ka = tan²(45° − φ/2)`.

At depth `z`, lateral-pressure components are

`psoil(z) = Ka γ z`,

`pq(z) = Ka q`,

`ptotal(z) = psoil(z) + pq(z)`.

Pressure is in kPa, equivalent to kN/m². Per-metre force and moment resultants are

`Psoil = 0.5 Ka γ H²`  `[kN/m]`,

`Msoil = Psoil H/3`  `[kN·m/m]`,

`Pq = Ka q H`  `[kN/m]`,

`Mq = Pq H/2`  `[kN·m/m]`.

The total horizontal resultant is `P = Psoil + Pq` `[kN/m]`. The total overturning moment is `Mot = Msoil + Mq` `[kN·m/m]`.

For the rectangular wall block,

`W = γwall B H`  `[kN/m]`,

`Mres = W B/2`  `[kN·m/m]`,

`Rslide = μ W`  `[kN/m]`.

The application reports arithmetic ratios `Rslide/P` and `Mres/Mot`. Accepted positive lower bounds make both denominators positive. These ratios are not factors of safety and have no acceptance threshold. RETAIN-LAB does not label the wall stable or adequate.

The vertical resultant and eccentricity are

`xR = (Mres − Mot)/W`  `[m from toe]`,

`e = B/2 − xR`  `[m; positive toward toe]`.

The net vertical resultant uses wall self-weight only. The friction model does not add vertical force, and no other vertical load or bearing resistance is entered or inferred.

When the full-contact condition is met, linear base pressures are

`qtoe = (W/B)(1 + 6e/B)`  `[kPa]`,

`qheel = (W/B)(1 − 6e/B)`  `[kPa]`.

The calculation clamps computed values with `max(0, q)` to avoid a negative returned pressure from floating-point edge effects. This operation does not create a partial-contact model.

## Dimensional checks

All force and moment outputs use a one-metre out-of-plane wall length. Moments retain the notation `kN·m/m` to show that normalization.

| Quantity | Dimensional check | Reported unit |
|---|---|---|
| Lateral pressure | `Ka γ z` and `Ka q`; dimensionless × `kN/m³ × m`, or input `kPa` | kPa (`kN/m²`) |
| Lateral resultant | Pressure × height; `kPa × m` | kN/m |
| Wall weight and base friction | `γwall B H`; `μ W` with dimensionless `μ` | kN/m |
| Toe moment | Resultant × perpendicular arm; `kN/m × m` | kN·m/m |
| Base contact pressure | `W/B` multiplied by dimensionless `1 ± 6e/B` | kPa |
| Reported ratios | Force per length divided by force per length; moment per length divided by moment per length | dimensionless |

## Closed-form derivations and equilibrium

Depth `z` starts at the crest and increases downward. The lever arm from the base to a pressure applied at `z` is `H − z`. Therefore the soil resultant and its toe moment are

`Psoil = ∫₀ᴴ Ka γ z dz = 0.5 Ka γ H²`,

`Msoil = ∫₀ᴴ Ka γ z (H − z) dz = Ka γ H³/6 = Psoil H/3`.

The surcharge pressure is constant with depth, so

`Pq = ∫₀ᴴ Ka q dz = Ka q H`,

`Mq = ∫₀ᴴ Ka q (H − z) dz = Ka q H²/2 = Pq H/2`.

With other inputs fixed, doubling `H` multiplies `Psoil` by 4 and `Msoil` by 8. It multiplies `Pq` by 2 and `Mq` by 4. With `B`, `γwall`, and `μ` fixed, `W`, `Mres`, and `Rslide` each scale linearly with `H`. `test_resultants_follow_retained_height_scaling` checks these relations with nonzero surcharge.

For vertical equilibrium and toe moments, only wall weight contributes to the net vertical resultant. The moments satisfy `W xR = Mres − Mot`, which gives `xR = (Mres − Mot)/W`. Eccentricity is then `e = B/2 − xR`.

The result validator checks these identities using the serialized resisting moment, overturning moment, wall weight, and wall-mass ledger arm. It derives `B` as twice that arm. It also checks the soil and surcharge ledger arms against `H/3` and `H/2`, and requires the base-friction arm to be zero.

Within the linear full-contact model, pressure varies linearly from toe to heel. With base coordinate `x` measured from the toe, the pressure distribution can be written as

`q(x) = (W/B)[1 + 6e/B − 12e x/B²]`, for `0 ≤ x ≤ B`.

Its integral is `W`. Its first moment about the toe is `W(B/2 − e)`, which equals `W xR`. Evaluating it at `x = 0` and `x = B` gives the toe and heel equations. This distribution is used only when the resultant lies within the supported full-contact state.

## Resultant ledger invariants

The four force-ledger rows use fixed order and labels:

| Order | `component` | `role` | Force | Moment arm to toe pivot | Toe moment |
|---:|---|---|---|---|---|
| 1 | `Active soil-pressure resultant` | `driving horizontal action` | `Psoil` | `H/3` | `Msoil` |
| 2 | `Uniform-surcharge pressure resultant` | `driving horizontal action` | `Pq` | `H/2` | `Mq` |
| 3 | `Synthetic rectangular wall mass` | `vertical stabilizing action` | `W` | `B/2` | `Mres` |
| 4 | `Base friction model` | `illustrative sliding resistance only` | `Rslide` | `0` | `0` |

For each row, the reported moment equals its force multiplied by its reported moment arm. The first two forces sum to `P`, and their moments sum to `Mot`. The wall-mass row reports `W` and `Mres`. The friction row reports the modeled resistance separately; it is not combined with the driving horizontal resultant or used in the moment balance. Soil resultant and wall weight must be positive. Surcharge and friction resistance must be nonnegative, allowing zero surcharge and zero base-friction inputs.

Despite its serialized field name `lever_arm_from_base_m`, the stored arm is the perpendicular distance from the force's line of action to the toe pivot. It is vertical for horizontal pressure resultants (`H/3` or `H/2`) and horizontal from the toe for wall weight (`B/2`). It is zero for base friction acting at base level. Ledger moments are reported as positive magnitudes by role; the signed net moment relation is `Mres − Mot`.

The regression test checks these row and total identities across several supported inputs. It uses an absolute arithmetic tolerance of `1e-9` in the reported units. This is a software verification tolerance, not an engineering tolerance.

## Contact-pressure result states

The implementation checks whether the resultant lies on the base before applying the middle-third condition. It then uses a tolerance `τ = 1e-10 m`.

| Condition, evaluated in order | `contact_pressure_status` | Pressure behavior |
|---|---|---|
| `xR < 0` or `xR > B` | `NOT_COMPUTED_RESULTANT_OUTSIDE_BASE` | Both pressure values are null. |
| Resultant is on base and `|e| > B/6 + τ` | `NOT_COMPUTED_PARTIAL_CONTACT_METHOD_REQUIRED` | Both pressure values are null; no partial-contact model is attempted. |
| Resultant is on base and `B/6 < |e| ≤ B/6 + τ` | `COMPUTED_LINEAR_FULL_CONTACT_MODEL_TOLERANCE_SNAP` | The contact-pressure calculation uses signed `B/6`; both pressures are returned. |
| Resultant is on base and `|e| ≤ B/6` | `COMPUTED_LINEAR_FULL_CONTACT_MODEL` | Both linear full-contact pressures are returned. |

The tolerance boundary `B/6 + τ` is accepted. Classification compares the computed floating-point eccentricity directly; it does not round eccentricity before applying the tolerance. Within the snap state, only the eccentricity used by the contact-pressure equations is set to signed `B/6`. The reported `eccentricity_from_base_centre_m` and `resultant_from_toe_m` retain their unsnapped calculation values. The step substitutions and pressure values use the snapped eccentricity. The returned pressures are nonnegative. The result validator checks the reported state and calculated pressures against the same classification and equations using its ledger-derived base width. The tolerance is a numerical comparison tolerance only. It is not a construction tolerance or design allowance. `bearing_resistance_status` is always `NOT_ASSESSED`.

## Pressure-profile sampling

The displayed and exported pressure profile contains 11 evenly spaced depths, `zi = iH/10` for `i = 0, …, 10`. The interval is `H/10`; the first and last samples are at the crest and base. At each sample, `psoil(zi) = Ka γ zi`, `pq(zi) = Ka q`, and `ptotal(zi) = psoil(zi) + pq(zi)`.

The samples are visualization and evidence data. Force and moment resultants come from the closed-form equations, not numerical integration of the samples. Trapezoidal integration of each linear or constant pressure component reproduces its closed-form resultant. Composite Simpson integration of pressure times the base lever arm is exact for the resulting quadratic integrands. The serialized-result validator checks the sample depths, linear soil-pressure progression, constant surcharge pressure, component sums, separate component resultants, and component overturning moments with an absolute tolerance of `1e-9`.

The submitted-result UI also provides an interactive Plotly 3D teaching model. Its rectangular wall uses the submitted `B` and `H` dimensions and a one-metre out-of-plane length. Restrained per-face tones distinguish the wall's top, end, and side planes to strengthen depth cues; the shading is visual only and does not represent different materials or wall properties. A translucent level-backfill volume is placed behind the heel, with a green perimeter outline and `LEVEL GRADE` annotation clarifying the assumed horizontal ground surface; its extent and styling are schematic. The volume opacity can be adjusted from 0.05 to 0.65 to reveal more or less of the wall and pressure map. This UI control affects rendering only; it does not change geometry, calculation inputs, or pressure results. A color-mapped surface at the soil-wall interface displays the calculated total lateral pressure from the submitted profile, with a kPa color scale. Eleven colored markers identify the profile sample depths on the surface; hovering a marker reports its depth and pressure from the submitted result. Distributed lateral-pressure arrows point toward the toe across the wall slice. The pressure surface and arrows share the same normalized pressure color range; arrow lengths are scaled for legibility and do not represent an additional force calculation. The compact legend independently toggles the pressure map and lateral-pressure arrows, as well as the wall, backfill, and optional surcharge arrows; profile sample markers remain available when the surface is hidden, and the colorbar remains the numeric pressure key. When `q > 0`, vertical arrows indicate the uniform surcharge on the backfill surface. B, H, and one-metre length annotations use endpoint ticks and light witness lines connected to the model geometry. Four selectable orthographic camera presets—Isometric, Wall profile, Pressure face, and Plan—provide useful fixed orientations; users may orbit within any preset. Each preset has a distinct stable Plotly UI revision, so the adjusted camera persists through app reruns while selecting another preset restores that view's baseline. The visible Plotly modebar provides view controls, including camera reset. Arrow sizes, colors, and lighting are schematic. The 3D view is illustrative and adds no stability, bearing, or product-specific assessment.

## Numerical and display precision

The calculation converts accepted numeric inputs to Python floats and does not apply engineering rounding to the calculated results. The numeric `value` fields in `values`, the ledger, the pressure profile, and the calculation steps are serialized without an application-level rounding step. JSON and CSV exports carry these numeric values; the explanatory `substitution` field is text and is not used to calculate the result.

Calculation-step substitutions are explanatory strings. Direct input terms use Python general formatting (`:g`), which defaults to six significant digits. Intermediate terms use `.8g`, which formats to eight significant digits. The resulting text may not reproduce the numeric `value` if evaluated; the numeric field is authoritative.

The app formats selected summary metrics for display. It shows `Ka`, `xR`, and `e` to four decimal places. It shows resultants, moments, wall weight, ratios, and computed contact pressures to three decimal places. Dataframe cell formatting is left to Streamlit and does not change the exported numeric values.

The independent benchmark tolerance is an absolute difference of `1e-9` in each reported numeric unit. This test tolerance checks implementation arithmetic. It is not an engineering tolerance.

## Serialized result contract

A calculation result serializes exactly these top-level fields:

| Field | JSON type | Contract |
|---|---|---|
| `status` | string | `ILLUSTRATIVE_RESULT` or `BLOCKED_UNSUPPORTED_CONDITION` |
| `method_id` | string | `rankine-active-level-drained-rectangular-screen-v0.1` |
| `method_title` | string | `Rankine active pressure with a synthetic rectangular gravity block` |
| `message` | string | Fixed state message listed below. |
| `unsupported_conditions` | array of strings | Ordered active gate labels; empty for illustrative results. |
| `values` | object | Exact keys listed below; empty for blocked results. |
| `force_ledger` | array of objects | Four ordered rows for illustrative results; empty when blocked. |
| `pressure_profile` | array of objects | Eleven rows for illustrative results; empty when blocked. |
| `calculation_steps` | array of objects | Eight common steps plus two contact-pressure steps when pressures are computed; empty when blocked. |
| `not_assessed` | array of strings | Non-empty, state-specific list of excluded checks. |

The illustrative message is `Arithmetic completed within the restricted method card. No design-adequacy conclusion is made.` The blocked message is `No calculation was run because the selected case is outside the supported method card.`

The app and evidence exporter accept only the two statuses in the result contract. A blocked result must contain at least one nonblank unsupported-condition label. Its `values`, `force_ledger`, `pressure_profile`, and `calculation_steps` fields must be empty. Invalid status contracts are rejected before display or export. For illustrative results, the validator requires the documented force-ledger identities and calculation-step identifiers, labels, equations, units, and order. It also checks force signs, ledger moments and totals, ratios, calculation-step values, pressure-profile component forces and moments, resultant equilibrium, eccentricity, contact-state classification, and computed contact pressures against related serialized fields with an absolute tolerance of `1e-9`. These checks compare serialized fields; they do not recalculate the result from inputs.

The `not_assessed` list must exactly match the ordered state-specific exclusions below. The app and exporter reject omitted, altered, or reordered limitations.

The `values` object uses these exact keys. Only the two contact-pressure fields are nullable for a valid illustrative input.

| Key | JSON type | Units | Definition or availability |
|---|---|---|---|
| `ka` | number | dimensionless | Rankine active coefficient |
| `soil_resultant_kN_per_m` | number | kN/m | `Psoil` |
| `surcharge_resultant_kN_per_m` | number | kN/m | `Pq` |
| `total_horizontal_resultant_kN_per_m` | number | kN/m | `P` |
| `soil_overturning_moment_kNm_per_m` | number | kN·m/m | `Msoil` |
| `surcharge_overturning_moment_kNm_per_m` | number | kN·m/m | `Mq` |
| `total_overturning_moment_kNm_per_m` | number | kN·m/m | `Mot` |
| `wall_weight_kN_per_m` | number | kN/m | `W` |
| `resisting_moment_kNm_per_m` | number | kN·m/m | `Mres` |
| `base_friction_resistance_kN_per_m` | number | kN/m | `Rslide` |
| `sliding_resistance_to_drive_ratio` | number | dimensionless | `Rslide/P` |
| `stabilizing_to_overturning_moment_ratio` | number | dimensionless | `Mres/Mot` |
| `resultant_from_toe_m` | number | m | `xR` |
| `eccentricity_from_base_centre_m` | number | m | `e`; positive toward the toe |
| `linear_toe_contact_pressure_kPa` | number or null | kPa | Linear full-contact model pressure at toe |
| `linear_heel_contact_pressure_kPa` | number or null | kPa | Linear full-contact model pressure at heel |
| `contact_pressure_status` | string | — | One of the four states above |
| `bearing_resistance_status` | string | — | Always `NOT_ASSESSED` |

Illustrative results list these exclusions in `not_assessed`: `bearing resistance: no geotechnical capacity or governing design framework is supplied`; `global stability of the wall, slope, or terraced system`; `settlement and deformation`; `hydrostatic pressure, drainage design, and outlet capacity`; `segmental-unit connections, reinforcement strength, and pullout`; `seismic effects and construction-stage stability`; and `permit requirements, code compliance, and construction readiness`.

Blocked results list: `earth-pressure response for the flagged condition`; `wall stability and adequacy`; and `bearing resistance, global stability, settlement, drainage, and code compliance`.

Force-ledger rows have string fields `component` and `role`, plus numeric fields `force_kN_per_m`, `lever_arm_from_base_m`, and `moment_about_toe_kNm_per_m`. The `lever_arm_from_base_m` field stores the perpendicular moment arm to the toe pivot, as defined above. Each illustrative ledger has exactly four rows.

Pressure-profile rows have numeric fields `depth_from_crest_m`, `soil_pressure_kPa`, `surcharge_pressure_kPa`, and `total_pressure_kPa`. Each illustrative profile has exactly eleven rows. Depths must span zero to the final sampled height at equal intervals. Soil pressure must vary linearly from zero to its base sample; surcharge pressure must be constant; total pressure must equal the sum of both components. Trapezoidal integration of total pressure must match `total_horizontal_resultant_kN_per_m`; separate component integrations must match the soil and surcharge resultants. Composite Simpson integration of each component multiplied by its lever arm from the base, `H − zi`, must match the corresponding overturning moment. All comparisons use the result consistency tolerance.

Calculation-step rows have string fields `step`, `quantity`, `equation`, `substitution`, and `units`, plus numeric field `value`. Step identifiers are strings. Steps 1–8 are present for every illustrative result. Steps 9–10 are present only when both contact pressures are computed.

The step schedule fixes each step identifier, quantity label, equation label, and unit. The result validator enforces those descriptors and their order. It checks numeric types and compares each step value with its corresponding result field using the same absolute tolerance.

| Step | Quantity | Equation | Units | Availability |
|---:|---|---|---|---|
| `1` | `Rankine coefficient Ka` | `tan²(45° − φ/2)` | dimensionless | Every illustrative result |
| `2` | `Soil resultant Pa,soil` | `0.5 Ka γ H²` | kN/m | Every illustrative result |
| `3` | `Surcharge resultant Pa,q` | `Ka q H` | kN/m | Every illustrative result |
| `4` | `Soil moment about toe` | `Pa,soil × H/3` | kN·m/m | Every illustrative result |
| `5` | `Surcharge moment about toe` | `Pa,q × H/2` | kN·m/m | Every illustrative result |
| `6` | `Synthetic wall weight` | `γwall B H` | kN/m | Every illustrative result |
| `7` | `Base-friction resistance` | `μ W` | kN/m | Every illustrative result |
| `8` | `Resultant location from toe` | `(MR − MO) / W` | m | Every illustrative result |
| `9` | `Linear toe contact pressure` | `(W/B) × (1 + 6e/B)` | kPa | Only when full-contact pressures are computed |
| `10` | `Linear heel contact pressure` | `(W/B) × (1 − 6e/B)` | kPa | Only when full-contact pressures are computed |

In step 8, `MR` denotes `Mres` and `MO` denotes `Mot`. Step substitutions are explanatory text; they do not drive the numeric calculation. The total horizontal resultant `P`, total overturning moment `Mot`, resisting moment `Mres`, ratios, and eccentricity are result fields but do not have separate step rows.

## CSV evidence files

Each CSV export has one header row followed by rows in the same order as its corresponding JSON result array. Column order is fixed as follows.

| File | Columns, in order |
|---|---|
| `calculation_steps.csv` | `step`, `quantity`, `equation`, `substitution`, `value`, `units` |
| `force_ledger.csv` | `component`, `role`, `force_kN_per_m`, `lever_arm_from_base_m`, `moment_about_toe_kNm_per_m` |
| `pressure_profile.csv` | `depth_from_crest_m`, `soil_pressure_kPa`, `surcharge_pressure_kPa`, `total_pressure_kPa` |

Files use UTF-8 without a byte-order mark and comma delimiters. They use minimal quoting: fields containing a comma, quote, or line break are enclosed in double quotes, and embedded quotes are doubled. Record terminators are CRLF. The exporter writes stored values without display formatting or application-level rounding. Numeric cells therefore round-trip to the corresponding JSON numbers when parsed as floats. JSON remains the type-preserving result contract; CSV fields are text cells.

Declared CSV columns must be nonempty strings and unique; the exporter checks this even when the row collection is empty. Each row collection must be a list or the exporter raises `TypeError`. Each row must be a dictionary with exactly the declared columns; a non-dictionary row or a row with missing or extra columns raises `ValueError`.

If a valid result array is empty, its CSV file is zero bytes and has no header. Blocked results therefore contain three empty calculation CSV files.

## JSON evidence files

`manifest.json`, `input.json`, and `result.json` are encoded as UTF-8 without a byte-order mark. They use two-space indentation, preserve Unicode characters, reject non-finite numbers, and end with one line feed. Object key order follows the in-memory mapping and is not a semantic contract; consumers should use the documented field schemas.

These readable JSON files are separate from the canonical JSON byte sequence used for fingerprints. Canonical fingerprint JSON sorts keys, uses compact separators, preserves Unicode, and rejects non-finite numbers. Hashes are computed from canonical JSON, not from the formatted evidence-file bytes.

## Run identity and evidence bundle

Each exported evidence ZIP has one root directory named `retain-lab-run-<run_id>`. It contains `manifest.json`, `input.json`, `result.json`, `calculation_steps.csv`, `force_ledger.csv`, `pressure_profile.csv`, `README.txt`, `engineering-specification.md`, `method-card.md`, `references.md`, `implementation-scope.md`, and `checksums.sha256`.

The manifest records the run ID, UTC creation time, application name and version, input-schema version, method ID/version and contact tolerance, environment record, implementation record, input and result fingerprints, provenance, result status, and intended use. The timestamp uses ISO 8601 with seconds and a `+00:00` UTC offset.

The manifest has exactly these top-level fields:

| Field path | JSON type | Contract |
|---|---|---|
| `run_id` | string | First 16 lowercase hexadecimal characters of the run-identity digest. |
| `created_at_utc` | string | ISO 8601 timestamp with seconds and UTC offset `+00:00`. |
| `application` | object | Contains exactly `name` and `version`. |
| `application.name` | string | `RETAIN-LAB`. |
| `application.version` | string | Application release, currently `0.1.39`. |
| `input_schema_version` | string | `2.0.0`. |
| `method` | object | Contains exactly `id`, `version`, and `parameters`. |
| `method.id` | string | `rankine-active-level-drained-rectangular-screen-v0.1`. |
| `method.version` | string | `0.1.1`. |
| `method.parameters` | object | Contains only `kern_eccentricity_tolerance_m`, a JSON number equal to `1e-10`. |
| `environment` | object | Contains `python`, `platform`, `packages`, and `fingerprint_sha256`. |
| `environment.python` | string | Python version. |
| `environment.platform` | string | Platform description. |
| `environment.packages` | object | Contains exactly `streamlit`, `pandas`, `numpy`, and `plotly`; each value is a version string or null if the package is unavailable. |
| `environment.fingerprint_sha256` | string | 64 lowercase hexadecimal characters. |
| `implementation` | object | Contains exactly `source_files` and `fingerprint_sha256`. |
| `implementation.source_files` | array of strings | Ordered paths listed below. |
| `implementation.fingerprint_sha256` | string | 64 lowercase hexadecimal characters. |
| `input_fingerprint_sha256` | string | 64 lowercase hexadecimal characters. |
| `result_fingerprint_sha256` | string | 64 lowercase hexadecimal characters. |
| `manifest_fingerprint_sha256` | string | SHA-256 of canonical manifest JSON with this field excluded; 64 lowercase hexadecimal characters. |
| `provenance` | string | `synthetic_demo` or `hypothetical_user_input`. |
| `result_status` | string | `ILLUSTRATIVE_RESULT` or `BLOCKED_UNSUPPORTED_CONDITION`. |
| `intended_use` | string | `Educational calculation demonstration only; not for design, permitting, or construction.` |

Canonical JSON is generated with sorted keys, compact separators, UTF-8 encoding, Unicode preserved, and non-finite JSON numbers rejected. The input fingerprint is SHA-256 over canonical JSON containing `schema_version`, `method_id`, `method_version`, and serialized `inputs`. The result fingerprint is SHA-256 over canonical JSON for the serialized result. The manifest fingerprint covers the complete manifest with `manifest_fingerprint_sha256` excluded, including metadata such as `created_at_utc`.

The environment record contains the Python version, platform string, and detected versions of Streamlit, pandas, NumPy, and Plotly. Its fingerprint is SHA-256 over canonical JSON of that record before the fingerprint field is added.

The implementation fingerprint uses this ordered file list: `app.py`, `assets/teaching-model.svg`, `data/demo.json`, `docs/engineering-specification.md`, `docs/implementation-scope.md`, `docs/method-card.md`, `docs/references.md`, `retain_lab/__init__.py`, `retain_lab/domain.py`, `retain_lab/gravity_screen.py`, `retain_lab/services.py`, `retain_lab/visuals.py`, `pyproject.toml`, and `requirements.txt`. For each entry, the digest receives the UTF-8 path, a null byte, the file bytes, and another null byte, in that order.

The run ID is the first 16 lowercase hexadecimal characters of SHA-256 over canonical JSON containing the input, implementation, and environment fingerprints. Creation time and ZIP metadata are excluded. Identical input representations, implementation contents, and environment records therefore produce the same run ID. Numerically equivalent integer and float inputs can have different input representations and different run IDs. Changing the timestamp invalidates the manifest fingerprint without changing the deterministic run ID.

`checksums.sha256` is UTF-8 text without a byte-order mark. It contains one line per other bundle file, sorted lexicographically by filename. Each line has a 64-character lowercase hexadecimal SHA-256 digest, two ASCII spaces, the filename relative to the bundle root, and one line feed. The index does not hash itself. It can help identify accidental file changes when compared with an intact index, but it is not a digital signature and does not authenticate who created the archive.

Before rendering or export, the app validates result fields, value types, row shapes, finite numbers, and status-specific invariants against the serialized result contract. Both paths check stored input, result, and manifest fingerprints, validate the manifest schema, and require manifest provenance and result status to match their corresponding payloads. Export also checks environment fingerprint integrity, application and method metadata, run ID, and the current implementation fingerprint. The four project documents must be present and byte-identical to their fingerprinted project copies. Export does not call the calculation function, revalidate inputs, or verify that result values are mathematically correct for the input. A result and its related hashes could be changed together without a cryptographic signature. The bundle provides traceability and consistency checks, not proof of authorship or independent engineering verification.

If source, package metadata, demo data, or fingerprinted documentation changes after a run, export rejects that run and asks the user to rerun. For blocked results, the three calculation CSV files are zero-byte files because their result collections are empty. The JSON result retains the blocked status and active gate labels.

## Verification requirements

| ID | Requirement | Verification |
|---|---|---|
| ES-01 | Enforce exact typed inputs, inclusive bounds, finite numeric values, provenance, case-label, and stop-gate rules. Streamlit controls read their numeric bounds from the same domain mapping. | `test_numeric_guardrail_endpoints_match_ui_and_reject_values_outside`; `test_numeric_widgets_use_domain_guardrails`; `test_case_name_and_provenance_valid_boundaries`; `test_malformed_inputs_raise_domain_errors`; `test_underflow_scale_direct_input_is_rejected` |
| ES-02 | Preserve exact serialized input fields and document that schema version is manifest metadata. | `test_serialized_input_schema_matches_specification` |
| ES-03 | Keep numeric validation from implying input normalization; expose integer-versus-float fingerprint behavior. | `test_numeric_equivalence_does_not_normalize_input_fingerprint` |
| ES-04 | Validate inputs before evaluating active stop gates. | `test_invalid_input_is_rejected_before_active_stop_gate` |
| ES-05 | Aggregate active gates in declared order and return blocked results with empty calculation collections. | `test_each_unsupported_condition_blocks_calculation`; `test_multiple_stop_gates_are_aggregated_in_declared_order` |
| ES-06 | Calculate the supported Rankine-active case and preserve result, ledger, profile, step keys, and JSON primitive types. Reject noncanonical ledger/step identities and inconsistent serialized numeric values before display or export. | `test_hand_calculated_reference_values`; `test_serialized_result_schema_matches_specification`; `test_result_contract_rejects_noncanonical_ledger_and_step_identities`; `test_result_contract_rejects_inconsistent_ledger_and_step_values`; `test_result_contract_rejects_negative_ledger_action`; `test_result_contract_accepts_zero_surcharge_and_friction`; `test_result_contract_rejects_inconsistent_pressure_profile`; `test_result_contract_rejects_profile_moments_inconsistent_with_results`; `test_result_contract_rejects_inconsistent_equilibrium_or_eccentricity`; `test_result_contract_rejects_inconsistent_contact_status_or_pressures`; `test_pressure_profile_integrates_to_exact_resultant`; `test_resultants_follow_retained_height_scaling`; app suppression tests for noncanonical identities, inconsistent values, pressure profiles, and resultant equilibrium |
| ES-07 | Withhold contact pressures outside the supported full-contact condition; in the tolerance-snap state preserve raw eccentricity while calculating nonnegative pressures at the signed kern limit. | `test_partial_contact_pressures_are_withheld`; `test_resultant_outside_base_is_flagged`; `test_kern_tolerance_snap_boundary_and_nonnegative_pressures`; `test_result_contract_accepts_all_contact_pressure_states` |
| ES-08 | Do not infer bearing capacity or apply pass/fail criteria to arithmetic ratios. | Result `not_assessed` contract; ratio and bearing copy in `app.py`; evidence-bundle assertions |
| ES-09 | Keep benchmark targets separate from calculation code and compare within `1e-9`. | `data/benchmark-rankine-rectangle.json`; `test_hand_calculated_reference_values` |
| ES-10 | Label displayed results as the last submitted run, verify saved input/result/manifest fingerprints and manifest-to-payload provenance/status consistency before display, preserve configured demo stop-gate defaults and provenance for unchanged inputs, and provide recovery guidance for invalid starter data, saved run state, run submission, and evidence export. | `test_saved_run_identifies_submission_boundary`; `test_incomplete_saved_result_shows_recovery_without_app_exception`; `test_changed_saved_result_is_suppressed_before_rendering`; `test_manifest_payload_mismatches_are_suppressed_before_rendering`; `test_demo_stop_gate_defaults_match_ui_and_keep_synthetic_provenance`; startup and `AppEvidenceStateTests` recovery cases |
| ES-11 | Keep run inputs, results, method, implementation, runtime requirements, package metadata, environment, and exported files traceable; fingerprint the displayed teaching asset and align the package runtime dependency range with the application requirements file. | `test_bundle_contains_versioned_machine_readable_evidence`; `test_runtime_dependencies_match_requirements_file`; `test_bundle_refuses_teaching_asset_changes_after_calculation`; `test_bundle_refuses_runtime_requirements_changes_after_calculation`; fingerprint and mutation-rejection tests, including document-copy mismatch |
| ES-12 | Preserve blocked-run JSON state, emit empty calculation CSVs, and checksum-index every other file. | `test_blocked_bundle_preserves_json_and_indexes_empty_csvs` |
| ES-13 | Preserve unrounded numeric results in machine-readable evidence while formatting selected UI metrics for display. | `test_machine_readable_evidence_preserves_unrounded_values`; summary metric formatting in `app.py` |
| ES-14 | Preserve exact manifest field sets, nested keys, JSON types, version strings, and fingerprint formats. | `test_bundle_contains_versioned_machine_readable_evidence` |
| ES-15 | Export CSV files with the specified headers, column order, row order, UTF-8 encoding, and numeric values; reject invalid row collections and schemas; leave empty result arrays as zero-byte CSVs. | `test_csv_evidence_contract_matches_json_results`; `test_csv_writer_rejects_rows_outside_declared_schema`; `test_csv_writer_rejects_invalid_columns_for_empty_rows`; `test_blocked_bundle_preserves_json_and_indexes_empty_csvs` |
| ES-16 | Export manifest, input, and result JSON as formatted UTF-8 with alphabetically sorted object keys, preserved Unicode, one trailing line feed, and no non-finite values; keep pretty-print whitespace distinct from compact fingerprint JSON. | `test_json_evidence_format_matches_specification`; `test_json_serialization_is_independent_of_mapping_insertion_order`; `test_bundle_contains_versioned_machine_readable_evidence` |
| ES-17 | Keep calculation-step identifiers, labels, equations, units, and contact-dependent row counts fixed and validate their exact order. | `test_calculation_step_schedule_matches_specification`; `test_result_contract_rejects_noncanonical_ledger_and_step_identities`; `test_serialized_result_schema_matches_specification` |
| ES-18 | Preserve force-ledger row moments, force/moment totals, and result ratios against their corresponding result fields across supported cases. | `test_resultant_ledger_closes_force_and_moment_invariants`; `test_result_contract_rejects_inconsistent_ledger_and_step_values` |
| ES-19 | Index every bundle file except the index itself using the specified lowercase digest line format, filename order, and UTF-8 encoding. | `test_bundle_contains_versioned_machine_readable_evidence`; `test_blocked_bundle_preserves_json_and_indexes_empty_csvs` |
| ES-20 | Keep formatted calculation substitutions distinct from authoritative unrounded numeric step values. | `test_calculation_step_schedule_matches_specification`; `test_machine_readable_evidence_preserves_unrounded_values` |
| ES-21 | Use fixed ZIP member metadata and compression settings so repeated exports of the same run record are byte-identical. | `test_bundle_bytes_are_deterministic_for_the_same_run_record` |

## Independent benchmark case

The benchmark is a separate literal data file. It uses `H = 2 m`, `B = 1 m`, `γ = 18 kN/m³`, `φ = 30°`, `q = 0 kPa`, `γwall = 24 kN/m³`, and `μ = 0.5`.

The following substitutions give the hand-derived reference targets:

| Quantity | Hand calculation | Target | Units |
|---|---|---:|---|
| `Ka` | `tan²(45° − 30°/2)` | `1/3` | dimensionless |
| `Psoil` | `0.5 × (1/3) × 18 × 2²` | `12` | kN/m |
| `Msoil` | `12 × 2/3` | `8` | kN·m/m |
| `Pq`, `Mq` | `Ka × 0 × 2`; `Pq × 2/2` | `0`; `0` | kN/m; kN·m/m |
| `Mot` | `Msoil + Mq` | `8` | kN·m/m |
| `W` | `24 × 1 × 2` | `48` | kN/m |
| `Mres`, `Rslide` | `48 × 1/2`; `0.5 × 48` | `24`; `24` | kN·m/m; kN/m |
| `Rslide/P`, `Mres/Mot` | `24/12`; `24/8` | `2`; `3` | dimensionless |
| `xR` | `(24 − 8)/48` | `1/3` | m from toe |
| `e` | `1/2 − 1/3` | `1/6` | m |
| `qtoe`, `qheel` | `(48/1) × [1 ± 6 × (1/6)/1]` | `96`; `0` | kPa |

The independent benchmark file stores the inputs and target values. Tests compare calculated outputs with these hand-derived targets using an absolute tolerance of `1e-9` in the reported units. The targets check arithmetic implementation; they do not establish design acceptance.

## Explicitly excluded checks

The implementation does not assess bearing resistance, global or slope stability, settlement, deformation, drainage capacity, water pressure, structural capacity, segmental-unit connections, reinforcement strength or pullout, seismic effects, construction stages, product-specific behaviour, code compliance, permits, or construction readiness. It does not select design values, factors, or acceptance criteria for a real site.
