#!/usr/bin/env python3
"""The winch's port foot: it holds the servo by its ears, stays inside the shapes that the belly
panel's removal check uses, and clears the hull (found 2027-01-02 in the 3D assembly).

AI note: Written by Claude Opus 5.6 (Anthropic) under the author's direction, 2027-01-02.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
import sys
import tarfile
import unittest
from pathlib import Path

import trimesh

ROOT = Path(__file__).resolve().parents[2]
CARGO = ROOT / "airframe/stls/fuselage/cargo"
sys.path[:0] = [str(ROOT / "tools"), str(CARGO)]
import belly_panel_fastener_fit as panel  # noqa: E402
import belly_panel_way_out as way  # noqa: E402
import cargo_hook_stow_fit as stow  # noqa: E402
import generate_cargo_mounts as g  # noqa: E402
import hull_datums as hd  # noqa: E402


def box(b, grow=0.0):
    x0, x1, z0, z1, y0, y1 = b
    return trimesh.creation.box(bounds=[[x0 - grow, y0 - grow, z0 - grow],
                                        [x1 + grow, y1 + grow, z1 + grow]])


def in_hull_frame(mesh):
    mesh = mesh.copy()
    mesh.apply_translation((0, g.AXLE_Y, g.AXLE_Z))
    return mesh


def overlap(a, b):
    return float(trimesh.boolean.intersection([a, b]).volume)


class WinchPortFoot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.foot = trimesh.load(CARGO / "cargo_winch_pedestal_port.stl")
        cls.hardware = g.winch_hardware()

    def test_published_stl_is_the_drawn_part(self):
        drawn = g.make_winch_pedestal_port()
        self.assertTrue(self.foot.is_watertight)
        self.assertAlmostEqual(self.foot.volume, drawn.volume, delta=1.0)

    def test_every_winch_part_is_inside_the_removal_check(self):
        """The old foot's skirt (X 25 to 56.9) was missing from STACK, so the check passed a winch
        that could not come out with the panel."""
        stack = trimesh.boolean.union([box(b, 0.1) for b in panel.STACK])
        port = {"port foot": self.foot, "servo": self.hardware["servo"]}
        for name, mesh in port.items():
            out = trimesh.boolean.difference([in_hull_frame(mesh), stack])
            with self.subTest(name):
                self.assertLess(float(out.volume), 0.5)

    def test_panel_is_flush_with_the_canonical_belly(self):
        """Owner 2027-01-02: no inset.  The old height (Z 87) came from the retired cargo doors."""
        self.assertEqual(min(p.bounds[1] for p in panel.plate()), hd.BELLY_Z)
        self.assertEqual(stow.BELLY_Z, hd.BELLY_Z)
        self.assertEqual(g.AXLE_Z, hd.WINCH_AXLE_Z)
        observer = trimesh.load(CARGO / "cargo_observer_mount.stl")
        self.assertAlmostEqual(float(observer.bounds[0][2]), hd.PANEL_IN_Z, places=3)

    def test_clear_of_bought_parts_and_hull(self):
        for name, mesh in self.hardware.items():
            if name != "encoder screws":               # they cut their thread in the post
                with self.subTest(name):
                    self.assertLess(overlap(self.foot, mesh), 0.05)
        tar = ROOT / "airframe/stls/fuselage/head_cargo_shell24_2mm_merged.stl.tar.gz"
        with tarfile.open(tar) as t:
            hull = trimesh.load_mesh(t.extractfile("head_cargo_shell24_2mm_merged.stl"),
                                     file_type="stl")
        near = trimesh.boolean.intersection(
            [hull, box((20, 65, 84, 140, 330, 400))])
        self.assertLess(overlap(in_hull_frame(self.foot), near), 0.05)

    def test_panel_comes_out_past_the_hull_walls(self):
        """And the check can fail: the old foot's skirt is stuck in the port wall."""
        hull = way.winch.load_hull()
        self.assertIsNotNone(way.way_out(way.stations(hull)))
        skirt = (*panel.STACK, (25, 56.9, 89, 113, 346.3, 382.3))
        self.assertIsNone(way.way_out(way.stations(hull, skirt)))

    def test_servo_holes_match_the_drawing(self):
        self.assertAlmostEqual(g.SERVO_EAR_Y[1] - g.SERVO_EAR_Y[0], 28.0)      # 8.21 + 19.79
        self.assertAlmostEqual(g.SERVO_EAR_Y[0] - g.SERVO_Y0, 2.0)             # (32 - 28) / 2


if __name__ == "__main__":
    unittest.main()
