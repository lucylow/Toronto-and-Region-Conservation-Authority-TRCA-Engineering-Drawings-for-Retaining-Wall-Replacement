"""Deterministic interactive visuals for the restricted teaching model."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from typing import Any

import plotly.graph_objects as go

WALL_DEPTH_M = 1.0
PRESSURE_ARROW_SPAN_FRACTIONS = (0.28, 0.72)
SURCHARGE_ARROW_SPAN_FRACTIONS = (0.2, 0.5, 0.8)
PRESSURE_COLORSCALE = [
    [0.0, "#f4e6a1"],
    [0.45, "#e79661"],
    [1.0, "#a83d40"],
]
CAMERA_PRESETS = {
    "Isometric": {
        "eye": {"x": 1.65, "y": 1.75, "z": 1.2},
        "up": {"x": 0.0, "y": 0.0, "z": 1.0},
    },
    "Wall profile": {
        "eye": {"x": 0.02, "y": 3.2, "z": 0.06},
        "up": {"x": 0.0, "y": 0.0, "z": 1.0},
    },
    "Pressure face": {
        "eye": {"x": 3.2, "y": 0.02, "z": 0.06},
        "up": {"x": 0.0, "y": 0.0, "z": 1.0},
    },
    "Plan": {
        "eye": {"x": 0.02, "y": 0.02, "z": 3.2},
        "up": {"x": 1.0, "y": 0.0, "z": 0.0},
    },
}


def _add_cuboid(
    figure: go.Figure,
    *,
    name: str,
    bounds: tuple[float, float, float, float, float, float],
    color: str,
    opacity: float,
    edge_color: str,
    face_colors: Sequence[str] | None = None,
) -> None:
    x0, x1, y0, y1, z0, z1 = bounds
    vertices = (
        (x0, y0, z0),
        (x1, y0, z0),
        (x1, y1, z0),
        (x0, y1, z0),
        (x0, y0, z1),
        (x1, y0, z1),
        (x1, y1, z1),
        (x0, y1, z1),
    )
    faces = (
        (0, 1, 2),
        (0, 2, 3),
        (0, 1, 5),
        (0, 5, 4),
        (1, 2, 6),
        (1, 6, 5),
        (2, 3, 7),
        (2, 7, 6),
        (3, 0, 4),
        (3, 4, 7),
        (4, 5, 6),
        (4, 6, 7),
    )
    figure.add_trace(
        go.Mesh3d(
            x=[point[0] for point in vertices],
            y=[point[1] for point in vertices],
            z=[point[2] for point in vertices],
            i=[face[0] for face in faces],
            j=[face[1] for face in faces],
            k=[face[2] for face in faces],
            color=color,
            facecolor=list(face_colors) if face_colors is not None else None,
            opacity=opacity,
            flatshading=True,
            lighting={"ambient": 0.62, "diffuse": 0.78, "specular": 0.18},
            name=name,
            hovertemplate=(
                f"{name}<br>x: %{{x:.2f}} m<br>y: %{{y:.2f}} m"
                "<br>z: %{z:.2f} m<extra></extra>"
            ),
            showlegend=True,
            showscale=False,
        )
    )
    edges = (
        (0, 1),
        (1, 2),
        (2, 3),
        (3, 0),
        (4, 5),
        (5, 6),
        (6, 7),
        (7, 4),
        (0, 4),
        (1, 5),
        (2, 6),
        (3, 7),
    )
    edge_x: list[float | None] = []
    edge_y: list[float | None] = []
    edge_z: list[float | None] = []
    for start, end in edges:
        for index in (start, end):
            edge_x.append(vertices[index][0])
            edge_y.append(vertices[index][1])
            edge_z.append(vertices[index][2])
        edge_x.append(None)
        edge_y.append(None)
        edge_z.append(None)
    figure.add_trace(
        go.Scatter3d(
            x=edge_x,
            y=edge_y,
            z=edge_z,
            mode="lines",
            line={"color": edge_color, "width": 3},
            name=f"{name} edges",
            hoverinfo="skip",
            showlegend=False,
        )
    )


def _add_dimension_guide(
    figure: go.Figure,
    *,
    start: tuple[float, float, float],
    end: tuple[float, float, float],
    witness_start: tuple[float, float, float],
    witness_end: tuple[float, float, float],
    tick_vector: tuple[float, float, float],
    label: str,
) -> None:
    half_tick = tuple(component * 0.5 for component in tick_vector)
    dimension_points = (
        start,
        end,
        None,
        tuple(start[index] - half_tick[index] for index in range(3)),
        tuple(start[index] + half_tick[index] for index in range(3)),
        None,
        tuple(end[index] - half_tick[index] for index in range(3)),
        tuple(end[index] + half_tick[index] for index in range(3)),
    )
    figure.add_trace(
        go.Scatter3d(
            x=[point[0] if point is not None else None for point in dimension_points],
            y=[point[1] if point is not None else None for point in dimension_points],
            z=[point[2] if point is not None else None for point in dimension_points],
            mode="lines",
            line={"color": "#60777f", "width": 2},
            name=f"Dimension guide: {label}",
            hoverinfo="skip",
            showlegend=False,
        )
    )
    figure.add_trace(
        go.Scatter3d(
            x=[witness_start[0], start[0], None, witness_end[0], end[0]],
            y=[witness_start[1], start[1], None, witness_end[1], end[1]],
            z=[witness_start[2], start[2], None, witness_end[2], end[2]],
            mode="lines",
            line={"color": "#a8b8bd", "width": 1},
            name=f"Witness lines: {label}",
            hoverinfo="skip",
            showlegend=False,
        )
    )
    figure.add_trace(
        go.Scatter3d(
            x=[(start[0] + end[0]) / 2.0],
            y=[(start[1] + end[1]) / 2.0],
            z=[(start[2] + end[2]) / 2.0],
            mode="text",
            text=[label],
            textfont={"color": "#35535e", "size": 12},
            name=label,
            hoverinfo="skip",
            showlegend=False,
        )
    )


def _add_backfill_grade(
    figure: go.Figure, *, base_width_m: float, extent_m: float, height_m: float
) -> None:
    end_x = base_width_m + extent_m
    figure.add_trace(
        go.Scatter3d(
            x=[
                base_width_m,
                end_x,
                None,
                base_width_m,
                end_x,
                None,
                base_width_m,
                base_width_m,
                None,
                end_x,
                end_x,
            ],
            y=[
                0.0,
                0.0,
                None,
                WALL_DEPTH_M,
                WALL_DEPTH_M,
                None,
                0.0,
                WALL_DEPTH_M,
                None,
                0.0,
                WALL_DEPTH_M,
            ],
            z=[height_m] * 11,
            mode="lines",
            line={"color": "#69866a", "width": 4},
            name="Level backfill surface (schematic)",
            hovertemplate="Level backfill surface (schematic)<extra></extra>",
            showlegend=False,
        )
    )
    figure.add_trace(
        go.Scatter3d(
            x=[base_width_m + extent_m * 0.78],
            y=[WALL_DEPTH_M * 1.04],
            z=[height_m],
            mode="text",
            text=["LEVEL GRADE"],
            textfont={"color": "#527452", "size": 10},
            name="Level grade label",
            hoverinfo="skip",
            showlegend=False,
        )
    )


def build_wall_model_figure(
    height_m: float,
    base_width_m: float,
    pressure_profile: Sequence[Mapping[str, Any]],
    surcharge_kpa: float = 0.0,
    camera_view: str = "Isometric",
    backfill_opacity: float = 0.3,
) -> go.Figure:
    """Build an interactive 3D view; backfill extent and arrow lengths are schematic."""
    if (
        not math.isfinite(height_m)
        or not math.isfinite(base_width_m)
        or height_m <= 0.0
        or base_width_m <= 0.0
    ):
        raise ValueError("The 3D model requires positive finite wall dimensions.")
    if not pressure_profile:
        raise ValueError("The 3D model requires a calculated pressure profile.")
    if not math.isfinite(surcharge_kpa) or surcharge_kpa < 0.0:
        raise ValueError("The 3D model requires a finite, nonnegative surcharge.")
    if not isinstance(camera_view, str) or camera_view not in CAMERA_PRESETS:
        raise ValueError("The 3D model camera view must be a supported preset.")
    if (
        isinstance(backfill_opacity, bool)
        or not isinstance(backfill_opacity, (int, float))
        or not math.isfinite(backfill_opacity)
        or not 0.0 <= backfill_opacity <= 1.0
    ):
        raise ValueError("Backfill opacity must be finite and between zero and one.")

    backfill_extent_m = max(base_width_m * 0.8, height_m * 0.65)
    figure = go.Figure()
    _add_cuboid(
        figure,
        name="Wall block",
        bounds=(0.0, base_width_m, 0.0, WALL_DEPTH_M, 0.0, height_m),
        color="#8ea4ad",
        opacity=1.0,
        edge_color="#3d5a66",
        face_colors=(
            "#718892",
            "#718892",
            "#a8bdc3",
            "#a8bdc3",
            "#89a2ab",
            "#89a2ab",
            "#748b94",
            "#748b94",
            "#8ea5ad",
            "#8ea5ad",
            "#c0ced1",
            "#c0ced1",
        ),
    )
    _add_cuboid(
        figure,
        name="Backfill volume",
        bounds=(
            base_width_m,
            base_width_m + backfill_extent_m,
            0.0,
            WALL_DEPTH_M,
            0.0,
            height_m,
        ),
        color="#c7aa7a",
        opacity=backfill_opacity,
        edge_color="#a18457",
    )
    _add_backfill_grade(
        figure,
        base_width_m=base_width_m,
        extent_m=backfill_extent_m,
        height_m=height_m,
    )

    elevations = [height_m - row["depth_from_crest_m"] for row in pressure_profile]
    total_pressures = [row["total_pressure_kPa"] for row in pressure_profile]
    maximum_pressure = max(total_pressures)
    interface_x = base_width_m + max(base_width_m * 1e-4, 1e-5)
    figure.add_trace(
        go.Surface(
            x=[[interface_x] * len(elevations) for _ in range(2)],
            y=[[0.0] * len(elevations), [WALL_DEPTH_M] * len(elevations)],
            z=[elevations, elevations],
            surfacecolor=[total_pressures, total_pressures],
            cmin=0.0,
            cmax=maximum_pressure,
            colorscale=PRESSURE_COLORSCALE,
            opacity=0.9,
            showscale=True,
            colorbar={
                "title": {"text": "Pressure (kPa)"},
                "thickness": 12,
                "len": 0.58,
                "x": 1.01,
            },
            name="Pressure map",
            hovertemplate=(
                "Elevation: %{z:.2f} m"
                "<br>Total lateral pressure: %{surfacecolor:.3f} kPa<extra></extra>"
            ),
            lighting={"ambient": 0.95, "diffuse": 0.12, "specular": 0.0},
            showlegend=True,
        )
    )
    figure.add_trace(
        go.Scatter3d(
            x=[interface_x + max(base_width_m * 0.002, 0.0001)] * len(elevations),
            y=[WALL_DEPTH_M * 0.5] * len(elevations),
            z=elevations,
            mode="markers",
            marker={
                "size": 5,
                "color": total_pressures,
                "colorscale": PRESSURE_COLORSCALE,
                "cmin": 0.0,
                "cmax": maximum_pressure,
                "line": {"color": "#ffffff", "width": 1.5},
            },
            customdata=[
                [row["depth_from_crest_m"], row["total_pressure_kPa"]]
                for row in pressure_profile
            ],
            name="Pressure-profile sample points",
            hovertemplate=(
                "Profile sample<br>Depth: %{customdata[0]:.2f} m"
                "<br>Total lateral pressure: %{customdata[1]:.3f} kPa<extra></extra>"
            ),
            showlegend=False,
        )
    )

    arrow_rows = list(pressure_profile[1::2])
    if pressure_profile[-1] not in arrow_rows:
        arrow_rows.append(pressure_profile[-1])
    maximum_arrow_length = min(base_width_m * 0.55, height_m * 0.18)
    if maximum_pressure > 0.0:
        arrow_samples = [
            (row, WALL_DEPTH_M * fraction)
            for row in arrow_rows
            for fraction in PRESSURE_ARROW_SPAN_FRACTIONS
        ]
        arrow_lengths = [
            maximum_arrow_length * row["total_pressure_kPa"] / maximum_pressure
            for row, _ in arrow_samples
        ]
        figure.add_trace(
            go.Cone(
                x=[base_width_m + length for length in arrow_lengths],
                y=[y_position for _, y_position in arrow_samples],
                z=[height_m - row["depth_from_crest_m"] for row, _ in arrow_samples],
                u=[-length for length in arrow_lengths],
                v=[0.0] * len(arrow_samples),
                w=[0.0] * len(arrow_samples),
                customdata=[row["total_pressure_kPa"] for row, _ in arrow_samples],
                anchor="tail",
                sizemode="absolute",
                sizeref=maximum_arrow_length * 0.2,
                colorscale=PRESSURE_COLORSCALE,
                cmin=0.0,
                cmax=maximum_arrow_length,
                showscale=False,
                name="Lateral pressure",
                showlegend=True,
                hovertemplate=(
                    "Lateral pressure: %{customdata:.3f} kPa"
                    "<br>Arrow length is scaled for display<extra></extra>"
                ),
            )
        )

    if surcharge_kpa > 0.0:
        surcharge_arrow_length = min(height_m * 0.14, base_width_m * 0.38)
        surcharge_positions = [
            (base_width_m + backfill_extent_m * fraction, WALL_DEPTH_M * depth_fraction)
            for fraction in SURCHARGE_ARROW_SPAN_FRACTIONS
            for depth_fraction in PRESSURE_ARROW_SPAN_FRACTIONS
        ]
        figure.add_trace(
            go.Cone(
                x=[x_position for x_position, _ in surcharge_positions],
                y=[y_position for _, y_position in surcharge_positions],
                z=[height_m + surcharge_arrow_length] * len(surcharge_positions),
                u=[0.0] * len(surcharge_positions),
                v=[0.0] * len(surcharge_positions),
                w=[-surcharge_arrow_length] * len(surcharge_positions),
                customdata=[surcharge_kpa] * len(surcharge_positions),
                anchor="tail",
                sizemode="absolute",
                sizeref=surcharge_arrow_length * 0.2,
                colorscale=[[0.0, "#9273ad"], [1.0, "#765b93"]],
                showscale=False,
                name="Uniform surcharge q",
                showlegend=True,
                hovertemplate=(
                    "Applied uniform surcharge q: %{customdata:.3f} kPa"
                    "<br>Arrow length is schematic<extra></extra>"
                ),
            )
        )

    figure.add_trace(
        go.Scatter3d(
            x=[0.0, base_width_m],
            y=[0.0, 0.0],
            z=[0.0, 0.0],
            text=["TOE · x = 0", "HEEL · x = B"],
            mode="markers+text",
            textposition="bottom center",
            marker={"size": 4, "color": ["#b24f43", "#536c76"]},
            name="Base references",
            hovertemplate="%{text}<extra></extra>",
            showlegend=False,
        )
    )
    _add_dimension_guide(
        figure,
        start=(0.0, -WALL_DEPTH_M * 0.1, -height_m * 0.08),
        end=(base_width_m, -WALL_DEPTH_M * 0.1, -height_m * 0.08),
        witness_start=(0.0, 0.0, 0.0),
        witness_end=(base_width_m, 0.0, 0.0),
        tick_vector=(0.0, 0.0, height_m * 0.05),
        label=f"B = {base_width_m:.2f} m",
    )
    _add_dimension_guide(
        figure,
        start=(-base_width_m * 0.08, -WALL_DEPTH_M * 0.1, 0.0),
        end=(-base_width_m * 0.08, -WALL_DEPTH_M * 0.1, height_m),
        witness_start=(0.0, 0.0, 0.0),
        witness_end=(0.0, 0.0, height_m),
        tick_vector=(base_width_m * 0.1, 0.0, 0.0),
        label=f"H = {height_m:.2f} m",
    )
    _add_dimension_guide(
        figure,
        start=(base_width_m * 0.5, 0.0, -height_m * 0.16),
        end=(base_width_m * 0.5, WALL_DEPTH_M, -height_m * 0.16),
        witness_start=(base_width_m * 0.5, 0.0, 0.0),
        witness_end=(base_width_m * 0.5, WALL_DEPTH_M, 0.0),
        tick_vector=(base_width_m * 0.1, 0.0, 0.0),
        label=f"L = {WALL_DEPTH_M:.2f} m",
    )
    figure.update_layout(
        template="plotly_white",
        margin={"l": 0, "r": 0, "t": 8, "b": 0},
        height=600,
        legend={
            "orientation": "h",
            "y": 1.02,
            "x": 0.02,
            "bgcolor": "rgba(255,255,255,0.82)",
            "bordercolor": "#d9e2e4",
            "borderwidth": 1,
            "font": {"size": 11, "color": "#35535e"},
            "itemclick": "toggle",
            "itemdoubleclick": "toggleothers",
        },
        scene={
            "aspectmode": "data",
            "dragmode": "orbit",
            "uirevision": f"retain-lab-wall-model-camera-{camera_view.lower().replace(' ', '-')}",
            "camera": {
                **CAMERA_PRESETS[camera_view],
                "projection": {"type": "orthographic"},
            },
            "xaxis": {
                "title": "Toe → heel (m)",
                "range": [
                    -base_width_m * 0.12,
                    base_width_m + backfill_extent_m * 1.08,
                ],
                "showbackground": True,
                "backgroundcolor": "#f5f8f8",
                "gridcolor": "#dce5e6",
                "zerolinecolor": "#9eb1b5",
            },
            "yaxis": {
                "title": "Wall length (m)",
                "range": [-WALL_DEPTH_M * 0.15, WALL_DEPTH_M * 1.15],
                "showbackground": True,
                "backgroundcolor": "#f5f8f8",
                "gridcolor": "#dce5e6",
                "zerolinecolor": "#9eb1b5",
            },
            "zaxis": {
                "title": "Elevation (m)",
                "range": [-height_m * 0.2, height_m * 1.2],
                "showbackground": True,
                "backgroundcolor": "#f5f8f8",
                "gridcolor": "#dce5e6",
                "zerolinecolor": "#9eb1b5",
            },
            "bgcolor": "#ffffff",
        },
    )
    return figure
