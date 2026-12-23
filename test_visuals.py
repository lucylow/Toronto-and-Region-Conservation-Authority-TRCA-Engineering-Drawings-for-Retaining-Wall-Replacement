from __future__ import annotations

import unittest

from retain_lab.visuals import (
    PRESSURE_COLORSCALE,
    WALL_DEPTH_M,
    build_wall_model_figure,
)


class WallModelVisualTests(unittest.TestCase):
    def setUp(self) -> None:
        self.height_m = 2.4
        self.base_width_m = 1.3
        self.profile = [
            {
                "depth_from_crest_m": self.height_m * index / 10,
                "total_pressure_kPa": 0.8 + index * 0.6,
            }
            for index in range(11)
        ]

    def test_figure_contains_dimensioned_wall_backfill_and_pressure_arrows(
        self,
    ) -> None:
        figure = build_wall_model_figure(self.height_m, self.base_width_m, self.profile)
        traces_by_name = {trace.name: trace for trace in figure.data}
        wall_mesh = traces_by_name["Wall block"]
        soil_mesh = traces_by_name["Backfill volume"]
        grade = traces_by_name["Level backfill surface (schematic)"]
        grade_label = traces_by_name["Level grade label"]
        pressure_map = traces_by_name["Pressure map"]
        profile_samples = traces_by_name["Pressure-profile sample points"]
        pressure_arrows = traces_by_name["Lateral pressure"]
        legend_names = [trace.name for trace in figure.data if trace.showlegend]
        dimension_labels = {
            text
            for trace in figure.data
            if trace.type == "scatter3d" and trace.mode == "text"
            for text in trace.text
        }
        dimension_guides = [
            trace for trace in figure.data if trace.name.startswith("Dimension guide:")
        ]
        witness_guides = [
            trace for trace in figure.data if trace.name.startswith("Witness lines:")
        ]

        self.assertEqual(wall_mesh.type, "mesh3d")
        self.assertEqual(min(wall_mesh.x), 0.0)
        self.assertEqual(max(wall_mesh.x), self.base_width_m)
        self.assertEqual(min(wall_mesh.y), 0.0)
        self.assertEqual(max(wall_mesh.y), WALL_DEPTH_M)
        self.assertEqual(min(wall_mesh.z), 0.0)
        self.assertEqual(max(wall_mesh.z), self.height_m)
        self.assertEqual(len(wall_mesh.facecolor), 12)
        self.assertGreater(len(set(wall_mesh.facecolor)), 1)
        self.assertEqual(soil_mesh.type, "mesh3d")
        self.assertEqual(min(soil_mesh.x), self.base_width_m)
        self.assertGreater(max(soil_mesh.x), self.base_width_m)
        self.assertEqual(soil_mesh.opacity, 0.3)
        self.assertEqual(grade.type, "scatter3d")
        self.assertEqual(grade.mode, "lines")
        self.assertEqual(len(grade.x), 11)
        self.assertTrue(all(elevation == self.height_m for elevation in grade.z))
        self.assertEqual(list(grade_label.text), ["LEVEL GRADE"])
        self.assertEqual(pressure_map.type, "surface")
        self.assertEqual(
            list(pressure_map.surfacecolor[0]),
            [row["total_pressure_kPa"] for row in self.profile],
        )
        self.assertEqual(pressure_map.colorbar.title.text, "Pressure (kPa)")
        self.assertTrue(pressure_map.showlegend)
        self.assertEqual(profile_samples.type, "scatter3d")
        self.assertEqual(profile_samples.mode, "markers")
        self.assertFalse(profile_samples.showlegend)
        self.assertEqual(
            list(profile_samples.marker.color),
            [row["total_pressure_kPa"] for row in self.profile],
        )
        self.assertEqual(
            list(profile_samples.z),
            [self.height_m - row["depth_from_crest_m"] for row in self.profile],
        )
        self.assertEqual(pressure_arrows.type, "cone")
        self.assertEqual(len(pressure_arrows.u), 12)
        self.assertTrue(all(vector < 0.0 for vector in pressure_arrows.u))
        self.assertGreater(abs(pressure_arrows.u[-1]), abs(pressure_arrows.u[0]))
        self.assertEqual(
            [list(stop) for stop in pressure_arrows.colorscale], PRESSURE_COLORSCALE
        )
        self.assertEqual(pressure_arrows.cmin, 0.0)
        self.assertAlmostEqual(
            pressure_arrows.cmax,
            min(self.base_width_m * 0.55, self.height_m * 0.18),
        )
        self.assertEqual(
            list(pressure_arrows.customdata[-2:]),
            [self.profile[-1]["total_pressure_kPa"]] * 2,
        )
        self.assertTrue({"B = 1.30 m", "H = 2.40 m", "L = 1.00 m"} <= dimension_labels)
        self.assertEqual(len(dimension_guides), 3)
        self.assertTrue(all(len(trace.x) == 8 for trace in dimension_guides))
        self.assertEqual(len(witness_guides), 3)
        for trace in witness_guides:
            self.assertEqual(len(trace.x), 5)
            self.assertEqual(list(trace.x)[2], None)
            self.assertEqual(list(trace.y)[2], None)
            self.assertEqual(list(trace.z)[2], None)
        self.assertNotIn("Uniform surcharge q", traces_by_name)
        self.assertEqual(figure.layout.scene.xaxis.title.text, "Toe → heel (m)")
        self.assertEqual(figure.layout.scene.aspectmode, "data")
        self.assertEqual(figure.layout.scene.dragmode, "orbit")
        self.assertEqual(figure.layout.scene.camera.projection.type, "orthographic")
        self.assertEqual(
            figure.layout.scene.uirevision,
            "retain-lab-wall-model-camera-isometric",
        )
        self.assertEqual(
            legend_names,
            ["Wall block", "Backfill volume", "Pressure map", "Lateral pressure"],
        )
        self.assertEqual(figure.layout.legend.itemclick, "toggle")

    def test_positive_surcharge_adds_uniform_vertical_arrows(self) -> None:
        figure = build_wall_model_figure(
            self.height_m,
            self.base_width_m,
            self.profile,
            surcharge_kpa=12.5,
        )
        surcharge_arrows = next(
            trace for trace in figure.data if trace.name == "Uniform surcharge q"
        )

        self.assertEqual(surcharge_arrows.type, "cone")
        self.assertEqual(len(surcharge_arrows.w), 6)
        self.assertTrue(all(vector < 0.0 for vector in surcharge_arrows.w))
        self.assertEqual(set(surcharge_arrows.customdata), {12.5})
        self.assertTrue(surcharge_arrows.showlegend)

    def test_backfill_opacity_adjusts_only_the_display_mesh(self) -> None:
        figure = build_wall_model_figure(
            self.height_m,
            self.base_width_m,
            self.profile,
            backfill_opacity=0.55,
        )
        traces_by_name = {trace.name: trace for trace in figure.data}

        self.assertEqual(traces_by_name["Backfill volume"].opacity, 0.55)
        self.assertEqual(traces_by_name["Wall block"].opacity, 1.0)
        self.assertEqual(
            list(traces_by_name["Pressure map"].surfacecolor[0]),
            [row["total_pressure_kPa"] for row in self.profile],
        )

    def test_camera_presets_use_named_orthographic_views(self) -> None:
        expected_eyes = {
            "Isometric": (1.65, 1.75, 1.2),
            "Wall profile": (0.02, 3.2, 0.06),
            "Pressure face": (3.2, 0.02, 0.06),
            "Plan": (0.02, 0.02, 3.2),
        }
        for view, expected_eye in expected_eyes.items():
            with self.subTest(view=view):
                figure = build_wall_model_figure(
                    self.height_m,
                    self.base_width_m,
                    self.profile,
                    camera_view=view,
                )
                camera = figure.layout.scene.camera
                self.assertEqual(
                    (camera.eye.x, camera.eye.y, camera.eye.z), expected_eye
                )
                self.assertEqual(camera.projection.type, "orthographic")
                self.assertEqual(
                    figure.layout.scene.uirevision,
                    f"retain-lab-wall-model-camera-{view.lower().replace(' ', '-')}",
                )

    def test_invalid_dimensions_or_surcharge_are_rejected(self) -> None:
        invalid_arguments = (
            (0.0, self.base_width_m, 0.0),
            (self.height_m, -1.0, 0.0),
            (self.height_m, self.base_width_m, -1.0),
        )
        for height, width, surcharge in invalid_arguments:
            with (
                self.subTest(height=height, width=width, surcharge=surcharge),
                self.assertRaises(ValueError),
            ):
                build_wall_model_figure(
                    height, width, self.profile, surcharge_kpa=surcharge
                )

    def test_unknown_camera_view_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            build_wall_model_figure(
                self.height_m,
                self.base_width_m,
                self.profile,
                camera_view="Perspective",
            )

    def test_invalid_backfill_opacity_is_rejected(self) -> None:
        for opacity in (-0.01, 1.01, float("nan"), float("inf"), True, "0.3"):
            with (
                self.subTest(opacity=repr(opacity)),
                self.assertRaises(ValueError),
            ):
                build_wall_model_figure(
                    self.height_m,
                    self.base_width_m,
                    self.profile,
                    backfill_opacity=opacity,
                )

    def test_empty_pressure_profile_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            build_wall_model_figure(self.height_m, self.base_width_m, [])


if __name__ == "__main__":
    unittest.main()
