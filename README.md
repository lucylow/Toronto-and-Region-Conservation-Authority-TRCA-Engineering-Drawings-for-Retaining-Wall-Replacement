# RETAIN-LAB
## Technical Documentation for a Transparent Retaining-Wall Screening Prototype

<p align="center">
  <strong>Educational geotechnical calculation workflow · Streamlit · Python · Plotly</strong><br>
  <em>Rankine active-pressure demonstration, result-state guardrails, interactive teaching model, and auditable evidence bundles</em>
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.10%2B-blue">
  <img alt="Streamlit" src="https://img.shields.io/badge/UI-Streamlit-FF4B4B">
  <img alt="Plotly" src="https://img.shields.io/badge/Visualization-Plotly-3F4F75">
  <img alt="Status" src="https://img.shields.io/badge/Status-Educational%20prototype-orange">
  <img alt="Safety" src="https://img.shields.io/badge/For%20construction%20use-NO-red">
</p>

> **Critical engineering limitation**
>
> RETAIN-LAB is an educational software prototype. It is **not** a retaining-wall design tool, professional engineering opinion, sealed drawing package, geotechnical report, building-permit submission, TRCA permit submission, or construction instruction. It does not establish that a wall is safe, stable, code-compliant, or suitable for a particular site. Its numerical outputs are restricted arithmetic screens under deliberately simplified assumptions. A licensed professional engineer with appropriate experience must independently investigate, design, review, and take responsibility for any real project.

---

## Document map — 20 technical chapters

| Chapter | Subject |
|---:|---|
| 01 | Project overview and intent |
| 02 | Real-world case-study context and scope boundary |
| 03 | System architecture |
| 04 | Repository layout and module responsibilities |
| 05 | Application lifecycle and data flow |
| 06 | Supported physical idealization |
| 07 | Coordinates, sign conventions, and units |
| 08 | Rankine active earth-pressure model |
| 09 | Pressure profile, resultants, and moments |
| 10 | Synthetic wall block and force ledger |
| 11 | Eccentricity and contact-pressure state |
| 12 | Unsupported-condition gates and validation |
| 13 | Interactive 3D teaching visualization |
| 14 | Typed inputs and serialized data contracts |
| 15 | Evidence bundles, provenance, and integrity |
| 16 | Testing and verification strategy |
| 17 | Installation, execution, and developer workflow |
| 18 | Demonstration walkthrough and interpretation |
| 19 | Limitations, hazards, and real-project information gaps |
| 20 | Roadmap, governance, and reference material |

---

# 01 — Project overview and intent

RETAIN-LAB is a local-first Streamlit prototype for demonstrating a small, transparent slice of retaining-wall calculation logic. Its central educational objective is to make the chain from typed input parameters to pressure distribution, force resultants, toe moments, and a limited base-contact screen visible and inspectable.

The prototype combines four concerns:

1. **Calculation transparency** — equations, units, substitutions, intermediate values, and force/moment bookkeeping are exposed rather than hidden behind a single output.
2. **Explicit scope control** — unsupported conditions are represented by stop gates that prevent the supported calculation chain from running.
3. **Visual explanation** — an interactive Plotly model shows a simplified wall and backfill, pressure face, pressure arrows, dimensions, and selectable orthographic views.
4. **Evidence integrity** — a submitted run can be exported with its inputs, outputs, calculation records, project documents, metadata, and SHA-256 checksums.

The prototype is intentionally narrow. It is not intended to replace a geotechnical investigation, structural design, product-specific retaining-wall design, or professional engineering judgment.

### Design principles

| Principle | Implementation approach |
|---|---|
| Explainability | Named calculation steps and a force ledger |
| Fail closed | Unsupported conditions block calculation |
| Typed boundaries | Dataclasses and strict input validation |
| Repeatable evidence | Versioned manifests and deterministic fingerprints |
| Separation of concerns | Domain, calculation, services, UI, and visualization modules |
| Honest result states | Illustrative result vs. blocked unsupported condition |
| Local-first operation | No database or external API in the prototype |

### What the prototype demonstrates

- Rankine active coefficient for a vertical smooth wall with level, drained, cohesionless backfill.
- A triangular soil self-weight pressure component.
- A constant lateral surcharge-pressure component.
- Closed-form force and moment resultants per metre of wall.
- A synthetic solid-rectangle wall-weight representation.
- Arithmetic sliding and overturning ratios without acceptance criteria.
- Resultant location, eccentricity, and a middle-third full-contact screen.
- A structured run record and downloadable evidence ZIP.

### What it does not demonstrate

- A complete retaining-wall design.
- A product-specific SienaStone design or installation layout.
- Global stability, bearing-capacity resistance, settlement, drainage, or structural capacity.
- Water pressure, seismic effects, sloping or cohesive backfill, reinforcement, or construction-stage loading.
- Regulatory approval or professional certification.

---

# 02 — Case-study context and scope boundary

The associated portfolio brief concerns a proposed like-for-like replacement of an existing natural-stone retaining wall for a property in the Toronto and Region Conservation Authority (TRCA) context.

The repository brief describes the following reported conditions:

- An existing L-shaped natural-stone retaining wall is leaning and failing.
- The north property-line portion is approximately 70 ft long, with a terraced portion reported as approximately 25 ft.
- A west-side portion is approximately 21 ft long and adjacent to TRCA land.
- The existing wall height is reported as not exceeding 1 m.
- A landscape contractor is identified in the brief.
- SienaStone by Risi Stone / Unilock is identified as the intended replacement product.
- The requested professional deliverables in the underlying brief are detailed engineering drawings and an engineering letter for a TRCA application.

These are **brief-level statements**, not verified survey or engineering facts. The prototype does not ingest a survey, site photographs, geotechnical report, product submittal, TRCA correspondence, or a verified property plan. The figures above must not be treated as construction dimensions.

### Context diagram — reported project geometry

```mermaid
flowchart TB
    N["North property-line segment<br/>reported ≈ 70 ft"]
    T["Terraced portion<br/>reported ≈ 25 ft"]
    W["West-side segment<br/>reported ≈ 21 ft"]
    P["Neighbouring property"]
    R["TRCA-adjacent land"]
    N --- T
    N --- P
    W --- R
    C["Reported L-shaped wall replacement context"]
    N --> C
    T --> C
    W --> C
```

This is a relationship diagram only. It is **not** a site plan, measured drawing, boundary survey, wall alignment, elevation, or indication of jurisdictional limits.

### Why the software model is not the project design

The calculation model uses one synthetic two-dimensional section with a one-metre out-of-plane length. It does not model the reported L-shaped alignment, its terraced geometry, transitions, corners, property constraints, or product-specific block configuration.

The application must therefore remain separate from any future professional deliverable. A real design process would require independently verified site information and a project-specific design basis prepared and accepted by the responsible professional.

### Regulatory context references

These links are included as project-context resources only. Their inclusion does not mean that RETAIN-LAB interprets the rules or establishes that an application is complete.

- [TRCA — Permit Applications](https://trca.ca/planning-permits/permit-applications/)
- [Ontario Regulation 41/24](https://www.ontario.ca/laws/regulation/r24041)
- [City of Toronto — When Do I Need a Building Permit?](https://www.toronto.ca/services-payments/building-construction/building-permit/before-you-apply-for-a-building-permit/when-do-i-need-a-building-permit/)
- [City of Toronto — Designated Structures](https://www.toronto.ca/services-payments/building-construction/building-permit/before-you-apply-for-a-building-permit/building-permit-application-guides/guides-for-structures/designated-structures/)
- [Professional Engineers Ontario — Certificate of Authorization](https://www.peo.on.ca/apply/certificate-authorization)

Always verify current requirements, site applicability, submission pathways, and professional obligations directly with the relevant authority and qualified professionals.

---

# 03 — System architecture

The codebase separates the Streamlit interface from domain validation, calculation functions, evidence services, and visualization. This arrangement keeps the numerical method independently testable and prevents UI state from becoming the calculation API.

```mermaid
flowchart TD
    U["User"] --> UI["app.py<br/>Streamlit interface"]
    UI --> D["retain_lab/domain.py<br/>typed inputs + validation"]
    D --> G{"Input valid?"}
    G -- "No" --> E["Validation feedback<br/>no result record"]
    G -- "Yes" --> S{"Unsupported gate active?"}
    S -- "Yes" --> B["Blocked result<br/>no numerical calculation"]
    S -- "No" --> C["retain_lab/gravity_screen.py<br/>calculation chain"]
    C --> R["Typed calculation result"]
    B --> R
    R --> V["app.py<br/>result presentation"]
    V --> VIS["retain_lab/visuals.py<br/>Plotly teaching model"]
    R --> X["retain_lab/services.py<br/>run manifest + exports"]
    X --> Z["Evidence ZIP"]
    T["tests/"] --> D
    T --> C
    T --> X
    T --> VIS
```

### Architectural boundaries

| Layer | Responsibility | Must not become responsible for |
|---|---|---|
| UI | Collect inputs, submit a run, display state | Defining independent engineering criteria |
| Domain | Typed structures, provenance, bounds, validation | Rendering charts or ZIP files |
| Calculation | Supported equations and result objects | Reading arbitrary UI dictionaries |
| Services | Run metadata, fingerprints, serialization, exports | Reinterpreting the calculation method |
| Visualization | Explanatory geometry and pressure graphics | Establishing a design acceptance result |
| Tests | Verify contracts, invariants, and regression behavior | Replacing professional review |

### Key architecture rule

The calculation API accepts the declared typed input object. It is not a general-purpose JSON calculation endpoint. The Streamlit application converts its validated form state into the typed domain model before invoking the calculation workflow.

---

# 04 — Repository layout and module responsibilities

```text
.
├── app.py
├── retain_lab/
│   ├── __init__.py
│   ├── domain.py
│   ├── gravity_screen.py
│   ├── services.py
│   └── visuals.py
├── data/
│   ├── demo.json
│   └── benchmark-rankine-rectangle.json
├── docs/
│   ├── engineering-specification.md
│   ├── implementation-scope.md
│   ├── method-card.md
│   └── references.md
├── assets/
│   └── teaching-model.svg
├── tests/
│   ├── test_app.py
│   ├── test_gravity_screen.py
│   ├── test_project_metadata.py
│   └── test_visuals.py
├── pyproject.toml
├── requirements.txt
└── requirements-dev.txt
```

### Module inventory

**`app.py`**
- Builds the Streamlit form and user-facing workflow.
- Loads and validates starter data.
- Displays input validation, blocked states, and illustrative results.
- Tracks the last submitted run separately from unsent form edits.
- Offers evidence-bundle download and recovery messages.

**`retain_lab/domain.py`**
- Defines the typed input dataclasses and domain-level validation.
- Defines supported provenance values and shared numerical guardrails.
- Prevents booleans from being accepted as numeric inputs.
- Provides a single contract used by both the calculation layer and UI controls.

**`retain_lab/gravity_screen.py`**
- Implements the Rankine active coefficient and supported pressure/resultant calculations.
- Builds calculation-step records, pressure-profile rows, and force-ledger rows.
- Computes resultant location, eccentricity, and contact state.
- Returns a blocked result when an unsupported-condition gate is active.

**`retain_lab/services.py`**
- Creates versioned run records and manifests.
- Serializes input, result, calculation steps, ledger, and pressure profile.
- Produces CSV and JSON evidence files.
- Fingerprints implementation and documentation files.
- Packages the evidence bundle and checksum index.

**`retain_lab/visuals.py`**
- Builds the interactive Plotly teaching model.
- Provides selectable orthographic camera views and orbit controls.
- Renders the pressure face and arrows as independently controlled layers.
- Adds dimension callouts, reference grade, and coordinated pressure colors.

**`tests/`**
- Verifies benchmark targets, input/output contracts, numerical invariants, stop gates, visual traces, metadata, and evidence integrity.

---

# 05 — Application lifecycle and data flow

A calculation is not triggered by every edit in the form. The user submits the form using the explicit run action. The application then validates the current submitted values, evaluates the unsupported-condition gates, calculates only when the supported method envelope is satisfied, and stores a record representing that submitted state.

```mermaid
sequenceDiagram
    actor User
    participant UI as Streamlit UI
    participant Domain as Domain validation
    participant Calc as Calculation module
    participant Service as Evidence service
    User->>UI: Edit inputs
    User->>UI: Select Run educational screen
    UI->>Domain: Build typed input + validate
    alt Invalid input
        Domain-->>UI: InputValidationError
        UI-->>User: Error; previous saved run cleared
    else Valid input
        Domain-->>UI: Valid typed input
        UI->>Calc: calculate(input)
        alt Unsupported condition active
            Calc-->>UI: BLOCKED_UNSUPPORTED_CONDITION
        else Supported simplified case
            Calc-->>UI: ILLUSTRATIVE_RESULT
        end
        UI->>Service: Create versioned run record
        Service-->>UI: Manifest + payload fingerprints
        UI-->>User: Show last submitted run and result state
    end
    User->>UI: Download evidence bundle
    UI->>Service: Validate record and package files
    Service-->>UI: ZIP bundle or recoverable export error
```

### Submitted-state semantics

Streamlit form widgets buffer edits in the browser. An edit that has not been submitted is not part of the Python-side calculation record. The UI therefore labels the displayed record as the **last submitted run** and communicates that form edits are not applied until a new submission.

Before displaying a saved record, the application checks relevant payload fingerprints, manifest schema, provenance consistency, result status, and display-required field types. If the record is incomplete or altered, the saved state is cleared and the user is asked to submit again.

This behavior is important for evidence traceability: a displayed result should correspond to a known submitted input payload, not an ambiguous mixture of old results and unsent form edits.

---

# 06 — Supported physical idealization

The supported method is a narrow, two-dimensional Rankine active-pressure screen.

### Assumptions encoded by the method

- Vertical wall face.
- Smooth wall assumption for the Rankine active coefficient.
- Level retained-soil surface.
- Drained, cohesionless backfill.
- Uniform soil unit weight with depth.
- Uniform drained friction angle with depth.
- Sufficient wall movement to mobilize active conditions.
- Soil self-weight and uniform surcharge are the only lateral pressure components.
- No passive resistance is credited.
- One synthetic solid rectangular wall mass.
- One-metre out-of-plane normalization.

### Idealized cross-section

```mermaid
flowchart LR
    subgraph RETAINED["Retained side"]
      G["Level grade"]
      S["Drained cohesionless soil"]
      Q["Uniform surcharge q"]
    end
    subgraph WALL["Wall idealization"]
      W["Vertical smooth face"]
      B["Rectangular wall block"]
      F["Base friction representation"]
    end
    G --- S
    S -->|"Lateral pressure toward wall"| W
    Q -->|"Constant lateral pressure component"| W
    W --- B
    B --- F
```

### Important distinctions

The term “wall” in this software refers to a mathematical rectangle. It does not refer to the geometry of a manufactured segmental retaining-wall system. No product mass, block interlock, setback, geogrid connection, drainage aggregate, embedment, leveling pad, reinforcement, or manufacturer-specific installation detail is calculated.

The model is therefore a teaching abstraction, not a product selection or installation design.

---

# 07 — Coordinates, sign conventions, and units

Consistent coordinates and signs are essential for interpreting pressure resultants and toe moments.

### Coordinate definition

- `z` is depth measured vertically downward from the retained-soil crest.
- `z = 0` at the crest.
- `z = H` at the base.
- Lateral pressure is positive toward the wall.
- Base coordinate `x` starts at the toe and increases toward the heel.
- The rectangular wall weight acts at `x = B/2`.
- The vertical resultant coordinate `xR` is measured from the toe.
- Eccentricity is `e = B/2 - xR`.
- Positive eccentricity means the resultant shifts toward the toe.

```mermaid
flowchart TB
    C["Retained-soil crest<br/>z = 0"] -->|"depth z increases downward"| M["Interior soil depth"]
    M --> B["Wall base<br/>z = H"]
    subgraph BASE["Base coordinate"]
      T["Toe<br/>x = 0"] -->|"x increases toward heel"| H["Heel<br/>x = B"]
    end
    R["Wall-weight resultant<br/>x = B/2"] -.-> BASE
```

### Sign interpretation

| Quantity | Positive direction / meaning |
|---|---|
| Lateral pressure | Toward the wall |
| Active soil force | Horizontal action on wall |
| Overturning moment | Overturning about the toe |
| Wall-weight moment | Resisting moment about the toe |
| Eccentricity `e` | Positive toward toe |
| Toe pressure trend | Increases as positive `e` increases |
| Heel pressure trend | Decreases as positive `e` increases |

### Unit conventions

| Quantity | Unit |
|---|---|
| Height, width, depth, lever arm | m |
| Soil and wall unit weight | kN/m³ |
| Pressure and contact pressure | kPa = kN/m² |
| Force resultant | kN/m |
| Moment resultant | kN·m/m |
| Friction coefficient and ratios | Dimensionless |
| Friction angle | degrees |

All force and moment outputs are normalized to a one-metre length perpendicular to the displayed section. The `/m` notation is retained to make this normalization explicit.

---

# 08 — Rankine active earth-pressure model

For the supported idealization, the Rankine active earth-pressure coefficient is:

\[
K_a = \tan^2\left(45^\circ - \frac{\phi}{2}\right)
\]

where:
- `Ka` is dimensionless;
- `φ` is the input drained soil friction angle in degrees.

At depth `z`, the soil self-weight pressure component is:

\[
p_{soil}(z) = K_a \gamma z
\]

The uniform surcharge component is:

\[
p_q(z) = K_a q
\]

The total lateral pressure is:

\[
p_{total}(z) = p_{soil}(z) + p_q(z)
\]

where `γ` is the constant soil unit weight and `q` is the uniform surcharge entered by the user.

### Pressure profile shape

```mermaid
flowchart TB
    A["At crest: z = 0"] --> B["Soil component starts at zero"]
    B --> C["Soil pressure increases linearly with depth"]
    C --> D["Surcharge component remains constant with depth"]
    D --> E["Total pressure = triangular soil + rectangular surcharge"]
```

A conceptual pressure diagram is shown below. It is schematic and not to scale.

```text
Depth z
  0 m  |  soil = 0       surcharge = constant
       |  │              ├──────►
       |  │              │
       |  ├──────────────┤
       |  │              │
       |  │              │
   H   |  └──────────────┴────────► pressure
          triangular       rectangular
          soil component   surcharge component
```

### Method envelope warning

The coefficient and pressure equations are only applied within the method's declared assumptions. The equations do not account for groundwater, hydrostatic pressure, sloping backfill, cohesion, wall friction, seismic demand, interacting terraces, geogrid effects, concentrated loads, or construction-stage loads.

The six explicit selectable stop gates cover groundwater/hydrostatic pressure, sloping backfill, cohesive backfill, seismic demand, interacting terrace, and geogrid reinforcement. The absence of a dedicated field for point loads, line loads, or construction-stage conditions does **not** mean those conditions are supported. They remain outside the method envelope.

---

# 09 — Pressure profile, resultants, and moments

The pressure profile is represented using 11 depth samples spanning the retained height. Soil and surcharge components are kept separate so the user can inspect how each contributes to the total pressure.

### Closed-form soil resultant

\[
P_{soil} = \int_0^H K_a \gamma z\, dz
          = \frac{1}{2}K_a\gamma H^2
\]

The triangular soil-pressure resultant acts at `H/3` above the base. Its toe moment is:

\[
M_{soil} = P_{soil}\frac{H}{3}
\]

### Closed-form surcharge resultant

\[
P_q = K_a q H
\]

The uniform surcharge-pressure resultant acts at `H/2` above the base. Its toe moment is:

\[
M_q = P_q\frac{H}{2}
\]

### Total lateral action

\[
P = P_{soil} + P_q
\]

\[
M_{ot} = M_{soil} + M_q
\]

### Calculation sequence

```mermaid
flowchart TD
    I["Validated inputs: H, γ, φ, q"] --> KA["Calculate Ka"]
    KA --> PS["Calculate Psoil = ½ Ka γ H²"]
    KA --> PQ["Calculate Pq = Ka q H"]
    PS --> MS["Calculate Msoil = Psoil H/3"]
    PQ --> MQ["Calculate Mq = Pq H/2"]
    MS --> MT["Sum overturning moment"]
    MQ --> MT
    PS --> PT["Sum total horizontal force"]
    PQ --> PT
    PT --> OUT["Pressure profile + resultants + ledger"]
    MT --> OUT
```

### Dimensional checks

- `Ka γ z` gives `kN/m²`, equivalent to kPa.
- `Ka q` remains kPa because `Ka` is dimensionless.
- Pressure multiplied by height gives `kN/m`.
- Force per metre multiplied by a lever arm in metres gives `kN·m/m`.

The implementation retains raw numerical values separately from formatted calculation substitutions. Display precision must not be mistaken for the precision of the stored calculation values.

---

# 10 — Synthetic wall block and force ledger

The wall is represented as one solid rectangle with retained height `H`, base width `B`, and an equivalent wall unit weight `γwall`.

The self-weight is:

\[
W = \gamma_{wall} B H
\]

The weight resultant acts at the rectangle centroid:

\[
x_W = \frac{B}{2}
\]

The resisting moment about the toe is:

\[
M_{res} = W\frac{B}{2}
\]

The simplified base-friction representation is:

\[
R_{slide} = \mu W
\]

where `μ` is an explicit user input. The application does not derive this coefficient from the soil friction angle.

### Force ledger concept

```mermaid
flowchart TB
    subgraph HORIZONTAL["Horizontal actions"]
      P1["Soil active resultant"]
      P2["Surcharge resultant"]
      P3["Total driving action P"]
      P1 --> P3
      P2 --> P3
    end
    subgraph VERTICAL["Vertical / resistance representation"]
      W["Synthetic rectangle weight W"]
      MU["Assumed base coefficient μ"]
      R["Base-friction representation μW"]
      W --> R
      MU --> R
    end
    subgraph MOMENTS["Toe moments"]
      MO["Overturning moment"]
      MR["Wall-weight resisting moment"]
    end
```

The ledger is an accounting view of the implemented arithmetic. It is not a complete free-body diagram for a real retaining structure.

### Ratios are not factors of safety

The application reports:

\[
\text{Sliding arithmetic ratio} = \frac{R_{slide}}{P}
\]

\[
\text{Moment arithmetic ratio} = \frac{M_{res}}{M_{ot}}
\]

These are component ratios only. The software does not assign acceptance thresholds, compare them with design criteria, or label a wall stable or adequate. They must not be presented as factors of safety.

---

# 11 — Eccentricity and contact-pressure state

The simplified vertical resultant location is:

\[
x_R = \frac{M_{res} - M_{ot}}{W}
\]

Eccentricity is:

\[
e = \frac{B}{2} - x_R
\]

The software reports linear base contact pressures only when the resultant remains within the middle third:

\[
|e| \leq \frac{B}{6}
\]

For that full-contact state:

\[
q_{toe} = \frac{W}{B}\left(1 + \frac{6e}{B}\right)
\]

\[
q_{heel} = \frac{W}{B}\left(1 - \frac{6e}{B}\right)
\]

```mermaid
flowchart TD
    A["Calculate xR from toe moments and W"] --> B["Calculate eccentricity e = B/2 - xR"]
    B --> C{"|e| ≤ B/6?"}
    C -- "Yes" --> D["Report linear full-contact toe and heel pressures"]
    C -- "No" --> E["Withhold linear base-pressure values"]
    D --> F["State is a limited contact screen"]
    E --> F
```

The software uses a small numerical tolerance around the middle-third boundary. It does not implement a partial-contact pressure distribution. It does not calculate bearing resistance, allowable bearing pressure, settlement, or soil failure.

The net vertical resultant in this model uses wall self-weight only. The base-friction representation does not add vertical force, and no other vertical action is entered or inferred.

---

# 12 — Unsupported-condition gates and validation

The application uses explicit stop gates to prevent unsupported cases from being passed through the simplified equations.

### Selectable stop gates

| Gate | Why it blocks the supported workflow |
|---|---|
| Groundwater or hydrostatic pressure | Water pressure is not included in the pressure model |
| Sloping backfill | The supported coefficient/pressure idealization assumes level backfill |
| Cohesive backfill | The supported model is cohesionless |
| Seismic demand | Seismic loading is not represented |
| Interacting terrace | The model does not analyze interacting retaining levels |
| Geogrid reinforcement | Reinforcement interaction and connection behavior are not represented |

### Validation precedence

1. Confirm the root object is the expected `DesignInputSet` dataclass.
2. Confirm nested soil, wall, load, and unsupported objects use the declared dataclass types.
3. Validate string fields and actual boolean stop-gate values.
4. Validate case name and provenance.
5. Validate numeric types, finite representation, and inclusive software bounds.
6. Only after input validation succeeds, evaluate unsupported-condition gates.
7. If any gate is active, return a blocked result with no numerical calculation collections.
8. Otherwise, run the restricted arithmetic chain and return an illustrative result.

```mermaid
flowchart TD
    A["Submitted typed input"] --> B["Validate object and nested types"]
    B --> C["Validate strings and boolean flags"]
    C --> D["Validate finite numeric values and bounds"]
    D --> E{"Any validation error?"}
    E -- "Yes" --> X["Raise InputValidationError"]
    E -- "No" --> F{"Any unsupported gate active?"}
    F -- "Yes" --> G["BLOCKED_UNSUPPORTED_CONDITION"]
    F -- "No" --> H["Run supported calculation"]
    H --> I["ILLUSTRATIVE_RESULT"]
```

### Software bounds are not engineering limits

The current input schema uses these inclusive software bounds:

| Field | Software bounds |
|---|---:|
| Retained height `H` | 0.01–10 m |
| Base width `B` | 0.01–10 m |
| Soil unit weight `γ` | 0.1–30 kN/m³ |
| Friction angle `φ` | 0.1–44.9° |
| Equivalent wall unit weight `γwall` | 0.1–30 kN/m³ |
| Base friction coefficient `μ` | 0–1 |
| Uniform surcharge `q` | 0–1000 kPa |
| Case label | 1–80 non-whitespace characters |

These bounds protect the software contract and numerical behavior. They are not recommended site values, engineering parameter ranges, code limits, or acceptance criteria.

---

# 13 — Interactive 3D teaching visualization

The Plotly teaching model exists to help users understand the idealized geometry and the direction and variation of lateral pressure. It is explanatory, not a survey-accurate 3D model or construction drawing.

### Visualization capabilities

- Isometric view.
- Wall-profile view.
- Pressure-face view.
- Plan view.
- Orbit controls and persistent camera state.
- Display-only backfill opacity control.
- Independent visibility controls for the pressure surface and pressure arrows.
- Subtly faceted wall shading.
- Dimension callouts with witness lines and end ticks.
- Level-grade reference.
- Pressure-profile samples mapped to the displayed pressure representation.
- Coordinated pressure color scale.
- Compact layer-toggle legend.

### Visualization composition

```mermaid
flowchart LR
    G["Synthetic wall geometry"] --> P["Plotly scene"]
    S["Backfill teaching volume"] --> P
    F["Pressure profile samples"] --> C["Pressure color mapping"]
    C --> P
    A["Pressure arrow layer"] --> P
    D["Dimensions + grade reference"] --> P
    V["Camera/view state"] --> P
    P --> O["Interactive educational model"]
```

### View intent

| View | Intended inspection |
|---|---|
| Isometric | Overall relationship of wall and retained soil |
| Wall profile | Simplified section geometry and dimensions |
| Pressure face | Pressure distribution and arrow direction |
| Plan | Plan-oriented relationship of wall and backfill volume |

Layer toggles are presentation controls. Hiding the pressure surface or arrows does not change the calculation result. Backfill opacity does not represent a material parameter or soil classification.

The project includes `assets/teaching-model.svg` as a static teaching asset. The interactive visualization is implemented in `retain_lab/visuals.py`.

---

# 14 — Typed inputs and serialized data contracts

The calculation API accepts a `DesignInputSet` Python dataclass with nested `SoilParameters`, `WallParameters`, `LoadParameters`, and `UnsupportedConditions` dataclasses. The calculation function does not accept arbitrary dictionaries or parse arbitrary JSON directly.

### Input JSON shape

The starter file uses the following top-level structure:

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

### Contract details

- Exact field sets are enforced.
- Missing and unexpected fields are rejected.
- Duplicate JSON object keys are rejected.
- All six unsupported flags must be explicitly present in the demo JSON.
- Numeric values must be integers or floats, excluding booleans.
- Numeric values must have finite float representations.
- Provenance is restricted to `synthetic_demo` or `hypothetical_user_input`.
- The schema version is recorded in the manifest rather than in `input.json`.

### Version identifiers

| Identifier | Current value | Meaning |
|---|---|---|
| Application release | `0.1.39` | Packaged app and user-visible behavior |
| Input schema | `2.0.0` | Serialized fields, types, provenance, bounds |
| Calculation method release | `0.1.1` | Equations, assumptions, method envelope, result-state logic |
| Method identifier | `rankine-active-level-drained-rectangular-screen-v0.1` | Named supported calculation method |

Changing serialized fields or accepted bounds requires an input-schema version change. Changing equations, assumptions, supported conditions, or contact-state logic requires a method version change. Packaging or visible behavior changes require an application release change. Automatic input migration is not implemented.

---

# 15 — Evidence bundles, provenance, and integrity

Each run can be exported as a ZIP evidence bundle. The bundle is designed to preserve what the prototype calculated and the implementation/document versions associated with that run.

### Bundle contents

```text
evidence-bundle.zip
├── manifest.json
├── checksums.sha256
├── input.json
├── result.json
├── calculation_steps.csv
├── force_ledger.csv
├── pressure_profile.csv
├── engineering-specification.md
├── method-card.md
├── references.md
└── implementation-scope.md
```

The exact generated names and serialized content are controlled by `retain_lab/services.py`.

### Evidence generation flow

```mermaid
flowchart TD
    R["Submitted run record"] --> M["Build versioned manifest"]
    M --> F["Fingerprint implementation + documents"]
    F --> J["Serialize input and result"]
    J --> C["Serialize calculation steps, ledger, profile"]
    C --> V["Validate schemas and provenance consistency"]
    V --> H["Build SHA-256 checksum index"]
    H --> Z["Package ZIP evidence bundle"]
    V -->|Failure| X["Withhold export and show recovery guidance"]
```

### Integrity model

The service validates exact manifest field sets and nested metadata types. It checks stored fingerprints and run metadata against the associated input/result record and current implementation. It also checks that bundled documents match their fingerprinted project copies and stops if a required document is missing or changed.

The checksum index lists SHA-256 digests for every other bundle file. This can help detect accidental changes after export.

### What integrity checks do not prove

- A checksum is not a digital signature.
- A fingerprint does not authenticate the person who created the run.
- A ZIP is not a sealed engineering record.
- The bundle does not prove that input values match actual site conditions.
- The export process does not independently recompute the engineering equations.
- A consistent manifest does not establish that the underlying method is appropriate for a real site.

### Provenance behavior

The UI assigns `synthetic_demo` only when the case label and all seven numeric values match the bundled demo and all stop gates are false. Otherwise, the UI labels the values `hypothetical_user_input`.

This is a comparison with the bundled demonstration scenario. It does not verify external evidence or establish that a value came from a survey, laboratory test, manufacturer, or engineer.

---

# 16 — Testing and verification strategy

The project uses Python's standard-library `unittest` runner. The tests are organized around independent benchmark values, numerical invariants, input and output contracts, unsupported-condition behavior, UI state handling, visualization structure, and evidence-export integrity.

### Test inventory

| Test area | Examples of checks |
|---|---|
| Independent benchmark | Calculated values compared with hand-derived targets in a separate JSON file |
| Domain validation | Dataclass types, numeric bounds, finite values, boolean rejection |
| Calculation steps | Fixed labels, equations, units, substitutions, precision |
| Pressure profile | 11-depth spacing, linear soil pressure, constant surcharge |
| Force ledger | Force totals, action signs, moment closure, component identities |
| Resultants | Soil and surcharge resultants, moments, eccentricity |
| Contact state | Middle-third tolerance and withheld pressure outside full-contact state |
| Stop gates | Gate order, aggregation, precedence over equations |
| Serialization | Exact field sets, types, JSON encoding, Unicode |
| CSV exports | Fixed headers, row schemas, escaping, numeric round-trips |
| Manifest | Metadata schema, fingerprints, provenance and status consistency |
| Evidence bundle | Checksum coverage, document mutation detection, byte-stable ZIP behavior |
| UI lifecycle | Last-submitted result, invalid input clearing, demo provenance, recovery paths |
| Visualization | Geometry traces, layers, dimensions, and view configuration |

### Run tests

```bash
python -m unittest discover -s tests -v
```

### Optional lint and formatting

```bash
python -m pip install -r requirements-dev.txt
ruff check app.py retain_lab tests
ruff format --check app.py retain_lab tests
```

### Numerical tolerances

The independent benchmark tolerance is `1e-9`. The middle-third contact logic uses a separate `1e-10 m` tolerance. These are software comparison tolerances, not engineering design tolerances.

### Verification philosophy

A passing test suite means the tested software contracts and invariants behaved as expected for the test cases. It does not validate the assumptions for a site, prove the physical model is complete, certify the output, or establish regulatory compliance.

---

# 17 — Installation, execution, and developer workflow

### Requirements

- Python 3.10 or later.
- A local environment capable of installing the packages in `requirements.txt`.
- A modern browser for the local Streamlit interface.

### Create an environment

```bash
python -m venv .venv
```

Activate it:

```bash
# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Install runtime dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Start the application:

```bash
python -m streamlit run app.py
```

Open the local address printed by Streamlit, typically:

```text
http://localhost:8501
```

Run tests:

```bash
python -m unittest discover -s tests -v
```

Optional quality checks:

```bash
python -m pip install -r requirements-dev.txt
ruff check app.py retain_lab tests
ruff format --check app.py retain_lab tests
```

### Local data behavior

The prototype has no database and no external API. It runs locally. It does not persist runs unless the user downloads an evidence ZIP. Starter values and stop-gate defaults are loaded from `data/demo.json`.

Do not enter confidential, personal, security-sensitive, or real project information into this educational prototype.

---

# 18 — Demonstration walkthrough and interpretation

The bundled demo is a synthetic example intended to exercise the supported workflow. It is not a representation of the reported TRCA project geometry or actual site soil conditions.

### Suggested demonstration sequence

1. Start the application locally.
2. Review the synthetic starter values and the declared method assumptions.
3. Submit the unchanged demo using the explicit educational-run action.
4. Inspect the Rankine coefficient and pressure components.
5. Inspect the 11-depth pressure profile.
6. Review the soil and surcharge resultants and their toe moments.
7. Review the synthetic wall weight and base-friction representation.
8. Inspect the force ledger and arithmetic ratios.
9. Review resultant location, eccentricity, and contact-pressure state.
10. Switch the 3D teaching model between its available views.
11. Toggle the pressure surface and arrows independently.
12. Download the evidence bundle and inspect its manifest, JSON, CSV, and checksum index.
13. Reopen the app and change a stop-gate flag to observe the blocked state.
14. Confirm that a blocked result has no numerical calculation collections.

### How to read the result states

| State | Meaning |
|---|---|
| `ILLUSTRATIVE_RESULT` | The input passed software validation and no selectable unsupported gate was active; the restricted arithmetic model ran |
| `BLOCKED_UNSUPPORTED_CONDITION` | Input validation passed, but at least one declared unsupported-condition gate was active; numerical calculation was withheld |
| Validation error | The submitted input did not satisfy the typed software contract; no calculation result was created |

### Do not infer

- “Illustrative” does not mean acceptable.
- A larger arithmetic ratio does not mean safe.
- A contact-pressure number is not a bearing-capacity check.
- A blocked result is not a finding that the real wall is unsafe; it means the model cannot address that case.
- A visually plausible 3D model is not a measured representation of a real site.

---

# 19 — Limitations, hazards, and real-project information gaps

The method is deliberately restricted. The following omissions are material and must remain visible to anyone reviewing the repository.

### Excluded engineering analyses

- Groundwater level, seepage, hydrostatic pressure, and drainage performance.
- Sloping backfill, layered soils, cohesive soils, and variable soil properties.
- Seismic demand.
- Interacting terraced walls.
- Geogrid reinforcement, connection capacity, and pullout.
- Point loads, line loads, traffic loads, and construction-stage loading.
- Passive resistance and embedment.
- Global stability and deep-seated failure mechanisms.
- Bearing-capacity resistance and settlement.
- Sliding and overturning acceptance criteria.
- Structural/internal capacity of blocks, connections, or other wall components.
- Product-specific geometry, unit weights, installation details, and manufacturer requirements.
- Durability, frost, erosion, scour, surface-water management, and long-term performance.
- Property boundaries, easements, utilities, environmental constraints, and permit determinations.

### Real-project information that is not supplied to the software

- Verified boundary and topographic survey.
- Existing wall condition assessment and measured cross-sections.
- Wall alignment, elevations, retained heights, offsets, and terrace spacing.
- Geotechnical investigation and professionally selected design parameters.
- Groundwater observations and drainage assessment.
- Actual surcharge inventory and construction loading.
- Product technical data and current installation instructions.
- Proposed grading, excavation, access, sequencing, and temporary works.
- Adjacent property and TRCA-regulated-area constraints.
- Applicable project-specific design criteria and authority comments.

### Professional review boundary

Any real retaining-wall replacement requires project-specific investigation and professional judgment. Drawings, calculations, engineering letters, permit materials, and construction documents must be prepared or reviewed and authenticated by appropriately qualified and authorized professionals as required by the applicable jurisdiction and project circumstances.

This README is technical software documentation, not an engineering letter. No drawing or calculation in this repository should be submitted as a professional design deliverable without independent preparation, verification, and authorization by the responsible professional.

---

# 20 — Roadmap, governance, and references

### Current implementation status

The accompanying implementation-scope document maps the prototype to selected work packages. The current slice includes the restricted Rankine baseline, pressure profile, resultants and moments, synthetic wall mass, force/moment bookkeeping, arithmetic screening ratios, eccentricity/contact states, stop gates, manifests, deterministic result objects, a benchmark, tests, interface behavior, and machine-readable exports.

The scope document explicitly identifies some work as restricted, educational-only, deferred, or not assessed. The prototype should not be described as a complete retaining-wall design workflow.

### Potential software improvements

The following are software-development possibilities, not engineering recommendations or a statement that the method should be expanded without professional oversight:

- Improve documentation navigation and glossary coverage.
- Add more independent software benchmark fixtures.
- Add CI automation for unit tests, lint, and formatting.
- Add schema compatibility tests for future input changes.
- Improve accessibility and responsive behavior in the visualization.
- Add explicit warnings for unmodeled load types that are not represented by selectable gates.
- Improve export inspection tooling and human-readable evidence summaries.
- Maintain a controlled change log for method, schema, and application releases.

Any expansion of the calculation method requires an independently reviewed engineering basis, explicit assumptions, verified implementation, suitable test cases, and clear versioning. Adding a user interface field alone does not make a physical condition supported.

### Project documents

- [`docs/method-card.md`](docs/method-card.md) — concise method summary and limitations.
- [`docs/engineering-specification.md`](docs/engineering-specification.md) — detailed typed API, schemas, equations, units, software bounds, run lifecycle, result states, evidence identity, and verification.
- [`docs/implementation-scope.md`](docs/implementation-scope.md) — prototype work-package traceability.
- [`docs/references.md`](docs/references.md) — project-context references.
- [`data/benchmark-rankine-rectangle.json`](data/benchmark-rankine-rectangle.json) — independent hand-derived benchmark targets.
- [`data/demo.json`](data/demo.json) — synthetic starter scenario.

### External context references

- [TRCA Permit Applications](https://trca.ca/planning-permits/permit-applications/)
- [Ontario Regulation 41/24](https://www.ontario.ca/laws/regulation/r24041)
- [City of Toronto — Building Permit Guidance](https://www.toronto.ca/services-payments/building-construction/building-permit/before-you-apply-for-a-building-permit/when-do-i-need-a-building-permit/)
- [City of Toronto — Designated Structures](https://www.toronto.ca/services-payments/building-construction/building-permit/before-you-apply-for-a-building-permit/building-permit-application-guides/guides-for-structures/designated-structures/)
- [Risi Stone — SienaStone](https://www.risistone.com/product/sienastone/)
- [Risi Stone — SienaStone Installation Guide](https://www.risistone.com/wp-content/uploads/2016/10/SS_Installation_Guide_E.pdf)
- [Professional Engineers Ontario — Certificate of Authorization](https://www.peo.on.ca/apply/certificate-authorization)

These are context links, not sources that establish the validity of the simplified calculation method. Check each publisher for current revisions and site applicability.

---

## License and use

No license grant is asserted by this README. Review the repository owner’s intended license and third-party dependency terms before reuse or redistribution.

**Use restriction:** Educational demonstration only. Not for design, permitting, procurement, or construction.

---

## Maintainer checklist

Before publishing a new release:

- [ ] Confirm the application, input schema, and method versions are correct.
- [ ] Run the full unit-test suite.
- [ ] Run lint and formatting checks.
- [ ] Confirm demo data still matches its documented schema.
- [ ] Confirm benchmark targets remain independent and unchanged unless intentionally revised.
- [ ] Review unsupported-condition gates and their order.
- [ ] Review calculation-step labels, units, and substitutions.
- [ ] Confirm evidence bundle fields, fingerprints, and checksum coverage.
- [ ] Confirm documentation changes are included in evidence fingerprints.
- [ ] Re-check all external reference links and their current revisions.
- [ ] Preserve the educational-only and non-construction-use warnings.
- [ ] Do not describe the prototype as stamped, certified, approved, or code-compliant.
