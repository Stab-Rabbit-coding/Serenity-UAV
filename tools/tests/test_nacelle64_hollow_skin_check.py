"""Negative control for nacelle64_hollow_skin_check's --pod-nocavity guard (code review P0)."""

import sys
from pathlib import Path

import trimesh

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import nacelle64_hollow_skin_check as hs  # noqa: E402


def test_reused_mesh_as_nocavity_is_refused(tmp_path):
    pod = tmp_path / "pod.stl"
    trimesh.creation.box(extents=[50, 50, 50]).export(pod)
    cover = tmp_path / "cover.stl"
    trimesh.creation.box(extents=[5, 5, 5]).export(cover)
    rc = hs.main(["--pod-local", str(pod), "--pod-nocavity", str(pod), "--covers", str(cover)])
    assert rc == 2


def test_distinct_larger_nocavity_mesh_passes_the_guard(tmp_path, monkeypatch):
    """Positive control: a larger no-cavity solid gets past the guard (stopped right after it)."""
    pod = tmp_path / "pod.stl"
    trimesh.creation.box(extents=[40, 40, 40]).export(pod)
    nocav = tmp_path / "nocav.stl"
    trimesh.creation.box(extents=[50, 50, 50]).export(nocav)
    cover = tmp_path / "cover.stl"
    trimesh.creation.box(extents=[5, 5, 5]).export(cover)

    class Passed(Exception):
        pass

    def stop(*_a, **_k):
        raise Passed

    monkeypatch.setattr(hs.trimesh, "load", lambda p: trimesh.load_mesh(p))
    monkeypatch.setattr(hs, "radial_hits_many", stop)
    monkeypatch.setattr(hs, "near_skin", stop)
    try:
        rc = hs.main(["--pod-local", str(pod), "--pod-nocavity", str(nocav),
                      "--covers", str(cover)])
    except Passed:
        rc = None
    assert rc != 2
