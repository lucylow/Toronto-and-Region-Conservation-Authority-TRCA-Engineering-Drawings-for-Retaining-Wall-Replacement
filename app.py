from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

import streamlit as st

from retain_lab import __version__
from retain_lab.domain import (
    NUMERIC_GUARDRAILS,
    DesignInputSet,
    InputValidationError,
    LoadParameters,
    SoilParameters,
    UnsupportedConditions,
    WallParameters,
    validate_inputs,
)
from retain_lab.gravity_screen import (
    METHOD_ID,
    STATUS_BLOCKED_UNSUPPORTED_CONDITION,
    STATUS_ILLUSTRATIVE_RESULT,
    result_contract_is_valid,
)
from retain_lab.services import (
    INPUT_SCHEMA_VERSION,
    RunRecord,
    export_bundle,
    run_record_payloads_match_fingerprints,
    run_screen,
)
from retain_lab.visuals import build_wall_model_figure

APP_DIR = Path(__file__).resolve().parent
DEMO_REQUIRED_FIELDS = frozenset(
    {"case_name", "provenance", "soil", "wall", "loads", "unsupported"}
)
DEMO_SECTION_REQUIRED_FIELDS = {
    "soil": frozenset({"unit_weight_kN_m3", "friction_angle_deg"}),
    "wall": frozenset(
        {
            "retained_height_m",
            "base_width_m",
            "equivalent_unit_weight_kN_m3",
            "base_friction_coefficient",
        }
    ),
    "loads": frozenset({"uniform_surcharge_kPa"}),
    "unsupported": frozenset(
        {
            "groundwater_or_hydrostatic_pressure",
            "sloping_backfill",
            "cohesive_backfill",
            "seismic_demand",
            "interacting_terrace",
            "geogrid_reinforcement",
        }
    ),
}


def _unique_json_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON field: {key!r}.")
        result[key] = value
    return result


def _bounded_number_input(
    label: str, guardrail: str, value: float, step: float
) -> float:
    minimum, maximum = NUMERIC_GUARDRAILS[guardrail]
    return st.number_input(
        label,
        min_value=minimum,
        max_value=maximum,
        value=value,
        step=step,
    )


st.set_page_config(
    page_title="RETAIN-LAB | Educational Wall Screen", page_icon="RL", layout="wide"
)


def _load_demo_data() -> dict[str, object]:
    try:
        demo = json.loads(
            (APP_DIR / "data" / "demo.json").read_text(encoding="utf-8"),
            object_pairs_hook=_unique_json_object,
        )
        if not isinstance(demo, dict):
            raise TypeError("Starter scenario must contain a JSON object.")
        if set(demo) != DEMO_REQUIRED_FIELDS:
            raise TypeError("Starter scenario fields do not match the required schema.")
        for section, required_fields in DEMO_SECTION_REQUIRED_FIELDS.items():
            section_data = demo[section]
            if (
                not isinstance(section_data, dict)
                or set(section_data) != required_fields
            ):
                raise TypeError(
                    f"Starter scenario {section} fields do not match the required schema."
                )
        unsupported = UnsupportedConditions(**demo["unsupported"])
        validate_inputs(
            DesignInputSet(
                case_name=demo["case_name"],
                provenance=demo["provenance"],
                soil=SoilParameters(**demo["soil"]),
                wall=WallParameters(**demo["wall"]),
                loads=LoadParameters(**demo["loads"]),
                unsupported=unsupported,
            )
        )
        demo["unsupported"] = asdict(unsupported)
    except (KeyError, OSError, RecursionError, TypeError, ValueError) as exc:
        st.error(f"Starter scenario unavailable: {exc}")
        st.info(
            "Restore a valid, readable `data/demo.json` file, then reload RETAIN-LAB."
        )
        st.stop()
    return demo


DEMO = _load_demo_data()
DEMO_WALL = DEMO["wall"]
DEMO_SOIL = DEMO["soil"]
DEMO_LOADS = DEMO["loads"]


def render_evidence_download(
    record: RunRecord, label: str, *, primary: bool = False
) -> None:
    try:
        bundle = export_bundle(record)
    except (OSError, RecursionError, TypeError, ValueError) as exc:
        st.error(f"Evidence export unavailable: {exc}")
        st.info(
            "Run the educational screen again to refresh its evidence. "
            "If a required project file is missing or inaccessible, restore it "
            "or correct access before retrying."
        )
        return

    st.download_button(
        label,
        data=bundle,
        file_name=f"retain-lab-run-{record.manifest['run_id']}.zip",
        mime="application/zip",
        type="primary" if primary else "secondary",
    )
    st.caption(
        f"Input fingerprint: SHA-256 `{record.manifest['input_fingerprint_sha256']}`"
    )


def _saved_run_is_renderable(record: object) -> bool:
    if not isinstance(record, RunRecord):
        return False
    if not all(
        isinstance(value, dict)
        for value in (record.inputs, record.result, record.manifest)
    ):
        return False
    if not run_record_payloads_match_fingerprints(record):
        return False
    if not isinstance(record.inputs.get("provenance"), str):
        return False
    try:
        json.dumps(record.manifest, allow_nan=False)
    except (RecursionError, TypeError, ValueError):
        return False
    return result_contract_is_valid(record.result)


st.markdown(
    """
    <style>
    .block-container {max-width: 1220px; padding-top: 1.6rem; padding-bottom: 3rem;}
    .rl-kicker {color:#41706d; font-size:.78rem; letter-spacing:.12em; font-weight:700; text-transform:uppercase;}
    .rl-warning {border-left:5px solid #be7b32; background:#fff7eb; padding:1rem 1.2rem; border-radius:5px;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    f'<div class="rl-kicker">Project RETAIN · prototype {__version__}</div>',
    unsafe_allow_html=True,
)
st.title("RETAIN-LAB")
st.subheader("Educational retaining-wall calculation demonstrator")
st.markdown(
    '<div class="rl-warning"><strong>Educational prototype only.</strong> '
    "This restricted example is not site-specific engineering, a design check, permit advice, or construction authorization. "
    "All starter values are synthetic; no project survey or geotechnical parameters are used.</div>",
    unsafe_allow_html=True,
)
st.image(
    str(APP_DIR / "assets" / "teaching-model.svg"),
    caption="Restricted teaching idealization. Schematic only; not to scale.",
    width="stretch",
)

with st.sidebar:
    st.markdown("### Supported calculation")
    st.markdown(
        "Rankine active pressure for a vertical wall, level drained cohesionless backfill, plus uniform surcharge. The wall mass is idealized as a solid rectangle."
    )
    st.markdown("### Stops instead of guessing")
    st.markdown(
        "Water pressure, sloping or cohesive backfill, seismic loading, interacting terraces, and geogrid effects are unsupported. Selecting one blocks calculation."
    )
    st.markdown("### Release details")
    st.code(
        f"App {__version__}\nInput schema {INPUT_SCHEMA_VERSION}\nMethod {METHOD_ID}",
        language="text",
    )

st.markdown("## Scenario inputs")
st.caption(
    "The bounds below prevent invalid or extreme software inputs. They are not recommended engineering ranges or acceptance criteria."
)

with st.form("scenario_form", clear_on_submit=False):
    col_geom, col_soil, col_load = st.columns(3)
    with col_geom:
        st.markdown("#### Geometry and wall idealization")
        case_name = st.text_input("Case label", value=DEMO["case_name"], max_chars=80)
        height = _bounded_number_input(
            "Retained height H (m)",
            "retained_height_m",
            float(DEMO_WALL["retained_height_m"]),
            0.1,
        )
        width = _bounded_number_input(
            "Equivalent base width B (m)",
            "base_width_m",
            float(DEMO_WALL["base_width_m"]),
            0.1,
        )
        gamma_wall = _bounded_number_input(
            "Equivalent wall unit weight (kN/m³)",
            "wall.equivalent_unit_weight_kN_m3",
            float(DEMO_WALL["equivalent_unit_weight_kN_m3"]),
            0.5,
        )
        mu = _bounded_number_input(
            "Base friction coefficient μ (assumed)",
            "wall.base_friction_coefficient",
            float(DEMO_WALL["base_friction_coefficient"]),
            0.05,
        )
    with col_soil:
        st.markdown("#### Backfill parameters")
        gamma_soil = _bounded_number_input(
            "Soil unit weight γ (kN/m³)",
            "soil.unit_weight_kN_m3",
            float(DEMO_SOIL["unit_weight_kN_m3"]),
            0.5,
        )
        phi = _bounded_number_input(
            "Friction angle φ (degrees)",
            "soil.friction_angle_deg",
            float(DEMO_SOIL["friction_angle_deg"]),
            0.5,
        )
        st.info(
            "The method assumes drained, cohesionless soil and a level backfill surface."
        )
    with col_load:
        st.markdown("#### Simplified loading")
        surcharge = _bounded_number_input(
            "Uniform surcharge q (kPa)",
            "loads.uniform_surcharge_kPa",
            float(DEMO_LOADS["uniform_surcharge_kPa"]),
            1.0,
        )
        st.info(
            "No water load, point load, traffic-specific load model, or construction-stage load is included."
        )

    with st.expander("Unsupported-condition stop gates", expanded=False):
        st.caption(
            "Use these to confirm that out-of-scope conditions stop the run. Any selected condition blocks the calculation."
        )
        gate_cols = st.columns(3)
        with gate_cols[0]:
            water = st.checkbox(
                "Groundwater / hydrostatic pressure present",
                value=DEMO["unsupported"]["groundwater_or_hydrostatic_pressure"],
            )
            slope = st.checkbox(
                "Backfill surface is sloping",
                value=DEMO["unsupported"]["sloping_backfill"],
            )
        with gate_cols[1]:
            cohesion = st.checkbox(
                "Cohesive backfill",
                value=DEMO["unsupported"]["cohesive_backfill"],
            )
            seismic = st.checkbox(
                "Seismic demand included",
                value=DEMO["unsupported"]["seismic_demand"],
            )
        with gate_cols[2]:
            terrace = st.checkbox(
                "Interacting terraced walls",
                value=DEMO["unsupported"]["interacting_terrace"],
            )
            geogrid = st.checkbox(
                "Geogrid-reinforced wall behaviour",
                value=DEMO["unsupported"]["geogrid_reinforcement"],
            )

    submitted = st.form_submit_button(
        "Run educational screen", type="primary", width="stretch"
    )

default_numbers = {
    "height": float(DEMO_WALL["retained_height_m"]),
    "width": float(DEMO_WALL["base_width_m"]),
    "gamma_wall": float(DEMO_WALL["equivalent_unit_weight_kN_m3"]),
    "mu": float(DEMO_WALL["base_friction_coefficient"]),
    "gamma_soil": float(DEMO_SOIL["unit_weight_kN_m3"]),
    "phi": float(DEMO_SOIL["friction_angle_deg"]),
    "surcharge": float(DEMO_LOADS["uniform_surcharge_kPa"]),
}
current_numbers = {
    "height": float(height),
    "width": float(width),
    "gamma_wall": float(gamma_wall),
    "mu": float(mu),
    "gamma_soil": float(gamma_soil),
    "phi": float(phi),
    "surcharge": float(surcharge),
}
current_unsupported = {
    "groundwater_or_hydrostatic_pressure": water,
    "sloping_backfill": slope,
    "cohesive_backfill": cohesion,
    "seismic_demand": seismic,
    "interacting_terrace": terrace,
    "geogrid_reinforcement": geogrid,
}
is_unchanged_demo = (
    current_numbers == default_numbers
    and case_name == DEMO["case_name"]
    and current_unsupported == DEMO["unsupported"]
)
inputs = DesignInputSet(
    case_name=case_name,
    provenance=(DEMO["provenance"] if is_unchanged_demo else "hypothetical_user_input"),
    soil=SoilParameters(unit_weight_kN_m3=gamma_soil, friction_angle_deg=phi),
    wall=WallParameters(
        retained_height_m=height,
        base_width_m=width,
        equivalent_unit_weight_kN_m3=gamma_wall,
        base_friction_coefficient=mu,
    ),
    loads=LoadParameters(uniform_surcharge_kPa=surcharge),
    unsupported=UnsupportedConditions(**current_unsupported),
)

if submitted:
    st.session_state.pop("retain_lab_error", None)
    st.session_state.pop("retain_lab_setup_error", None)
    try:
        st.session_state["retain_lab_record"] = run_screen(inputs)
    except InputValidationError as exc:
        st.session_state.pop("retain_lab_record", None)
        st.session_state["retain_lab_error"] = str(exc)
    except OSError as exc:
        st.session_state.pop("retain_lab_record", None)
        st.session_state["retain_lab_setup_error"] = str(exc)

if st.session_state.get("retain_lab_error"):
    st.error(st.session_state["retain_lab_error"])
if st.session_state.get("retain_lab_setup_error"):
    st.error(f"Run unavailable: {st.session_state['retain_lab_setup_error']}")
    st.info(
        "Restore any missing or unreadable project files, then submit the run again."
    )

record = st.session_state.get("retain_lab_record")
if record is not None and not _saved_run_is_renderable(record):
    st.session_state.pop("retain_lab_record", None)
    st.error("Saved run record is incomplete, changed, or cannot be displayed.")
    st.info("Submit the run again to create a fresh result record.")
    record = None

if record is None:
    st.info(
        "Enter or keep the synthetic example values, then select **Run educational screen** to create a versioned run record."
    )
else:
    st.info(
        "Displayed results are from the last submitted run. Form edits are not applied until you select **Run educational screen**."
    )
    provenance_label = (
        "Synthetic demonstration values"
        if record.inputs["provenance"] == "synthetic_demo"
        else "Hypothetical user-entered values; no site evidence has been verified"
    )
    st.caption(f"Input provenance: {provenance_label}.")
    result = record.result
    if result["status"] == STATUS_BLOCKED_UNSUPPORTED_CONDITION:
        st.error(
            "Run blocked: the selected conditions are outside this release's method card."
        )
        for condition in result["unsupported_conditions"]:
            st.write(f"- {condition}")
        st.caption(
            "No pressure, force, moment, or ratio results were calculated for this run."
        )
        st.json(record.manifest)
        render_evidence_download(
            record,
            "Download blocked-run evidence (.zip)",
        )
    elif result["status"] == STATUS_ILLUSTRATIVE_RESULT:
        st.success(
            "Arithmetic completed within the restricted example. This is not a design pass/fail result."
        )
        values = result["values"]
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Rankine coefficient Ka", f"{values['ka']:.4f}")
        m2.metric(
            "Horizontal resultant",
            f"{values['total_horizontal_resultant_kN_per_m']:.3f} kN/m",
        )
        m3.metric(
            "Overturning moment about toe",
            f"{values['total_overturning_moment_kNm_per_m']:.3f} kN·m/m",
        )
        m4.metric("Synthetic wall weight", f"{values['wall_weight_kN_per_m']:.3f} kN/m")

        st.markdown("### Calculation outputs")
        (
            tab_model,
            tab_ledger,
            tab_contact,
            tab_profile,
            tab_limits,
            tab_bundle,
        ) = st.tabs(
            [
                "3D teaching model",
                "Force & moment ledger",
                "Base screen",
                "Pressure profile",
                "Method limits",
                "Run evidence",
            ]
        )
        with tab_model:
            st.caption(
                "Choose a named orthographic view below. Orbit and zoom it as needed; camera position is retained through app reruns within that preset, while choosing another preset restores its baseline. Adjust backfill opacity to expose more or less of the pressure map; this affects display only. Subtle face shading clarifies wall geometry only and does not indicate material changes. B, H, and the one-metre length use witness lines and end ticks; markers identify the submitted pressure-profile samples. The pressure surface and lateral arrows share one pressure color scale and can be toggled independently in the legend. Use the visible Plotly toolbar to reset the view and the legend to isolate model layers; arrow lengths and backfill extent remain schematic."
            )
            camera_view = st.radio(
                "Camera view",
                ("Isometric", "Wall profile", "Pressure face", "Plan"),
                horizontal=True,
                key="retain_lab_3d_camera_view",
            )
            backfill_opacity = st.slider(
                "Backfill volume opacity",
                min_value=0.05,
                max_value=0.65,
                value=0.30,
                step=0.05,
                help="Display-only control. Lower opacity makes the pressure surface and wall easier to see; it does not change model inputs or calculation results.",
            )
            model_figure = build_wall_model_figure(
                height_m=record.inputs["wall"]["retained_height_m"],
                base_width_m=record.inputs["wall"]["base_width_m"],
                pressure_profile=result["pressure_profile"],
                surcharge_kpa=record.inputs["loads"]["uniform_surcharge_kPa"],
                camera_view=camera_view,
                backfill_opacity=backfill_opacity,
            )
            st.plotly_chart(
                model_figure,
                width="stretch",
                config={
                    "displayModeBar": True,
                    "displaylogo": False,
                    "scrollZoom": True,
                },
            )
        with tab_ledger:
            st.dataframe(result["force_ledger"], width="stretch", hide_index=True)
            st.dataframe(result["calculation_steps"], width="stretch", hide_index=True)
            ratio_cols = st.columns(2)
            ratio_cols[0].metric(
                "Illustrative sliding resistance / drive",
                f"{values['sliding_resistance_to_drive_ratio']:.3f}",
                help="Arithmetic ratio only. No acceptance threshold is applied.",
            )
            ratio_cols[1].metric(
                "Illustrative stabilizing / overturning moment",
                f"{values['stabilizing_to_overturning_moment_ratio']:.3f}",
                help="Arithmetic ratio only. No acceptance threshold is applied.",
            )
            st.caption(
                "Ratios are shown to expose calculation components. This app does not apply code criteria or declare stability."
            )
        with tab_contact:
            st.write(
                f"**Contact-pressure state:** `{values['contact_pressure_status']}`"
            )
            st.write(f"**Resultant from toe:** {values['resultant_from_toe_m']:.4f} m")
            st.write(
                f"**Eccentricity from base centre:** {values['eccentricity_from_base_centre_m']:.4f} m"
            )
            st.write(
                "**Bearing resistance:** Not assessed. No allowable or ultimate bearing capacity is entered or inferred."
            )
            if values["linear_toe_contact_pressure_kPa"] is None:
                st.warning(
                    "Linear full-contact pressures were not computed. A partial-contact or resultant-outside-base condition needs a different model."
                )
            else:
                qcols = st.columns(2)
                qcols[0].metric(
                    "Linear toe pressure (model only)",
                    f"{values['linear_toe_contact_pressure_kPa']:.3f} kPa",
                )
                qcols[1].metric(
                    "Linear heel pressure (model only)",
                    f"{values['linear_heel_contact_pressure_kPa']:.3f} kPa",
                )
        with tab_profile:
            st.caption(
                "Rankine lateral-pressure components at 11 depths. Values are per metre of wall and exclude water pressure."
            )
            st.dataframe(result["pressure_profile"], width="stretch", hide_index=True)
            profile_plot = [
                {
                    "Depth from crest (m)": row["depth_from_crest_m"],
                    "Soil pressure (kPa)": row["soil_pressure_kPa"],
                    "Surcharge pressure (kPa)": row["surcharge_pressure_kPa"],
                    "Total pressure (kPa)": row["total_pressure_kPa"],
                }
                for row in result["pressure_profile"]
            ]
            st.line_chart(
                profile_plot,
                x="Depth from crest (m)",
                y=[
                    "Soil pressure (kPa)",
                    "Surcharge pressure (kPa)",
                    "Total pressure (kPa)",
                ],
                x_label="Depth from crest (m)",
                y_label="Lateral pressure (kPa)",
            )
        with tab_limits:
            st.markdown("#### Assumptions in this calculation")
            st.markdown(
                "- Vertical wall face and level backfill.\n"
                "- Drained, cohesionless soil with a single friction angle and unit weight.\n"
                "- Rankine active state; smooth wall idealization and sufficient movement to mobilize active pressure.\n"
                "- Uniform surcharge represented as a constant lateral-pressure component.\n"
                "- Wall idealized as a solid rectangular mass. The entered unit weight and dimensions are hypothetical.\n"
                "- Base resistance represented only by μW. No passive resistance is credited."
            )
            st.markdown("#### Not assessed")
            for item in result["not_assessed"]:
                st.write(f"- {item}")
        with tab_bundle:
            st.write(
                "The ZIP contains versioned inputs, raw result values, calculation steps, force ledger, pressure profile, and this run's method card."
            )
            st.json(record.manifest)
            render_evidence_download(
                record,
                "Download reproducible run evidence (.zip)",
                primary=True,
            )
    else:
        st.error(
            f"Unknown result status `{result['status']}`. No calculation metrics were displayed."
        )
        st.json(record.manifest)

st.divider()
st.markdown(
    "**Scope boundary:** RETAIN-LAB illustrates a restricted calculation chain from pressure profile to force and moment bookkeeping. "
    "It does not assess bearing capacity, global or internal stability, drainage, settlement, product-specific configuration, or regulatory compliance."
)
