"""Tests for the VTP export and the end-to-end pipeline outputs."""

import xml.etree.ElementTree as ET

from src import build_outputs, config, vtk_export


def test_vtp_file_created(tmp_path, points, summary):
    target = tmp_path / "out.vtp"
    vtk_export.export_vtp(points, summary, target)
    assert target.exists() and target.stat().st_size > 0


def test_vtp_is_valid_polydata(tmp_path, points, summary):
    target = tmp_path / "out.vtp"
    vtk_export.export_vtp(points, summary, target)
    root = ET.parse(target).getroot()
    assert root.tag == "VTKFile"
    assert root.attrib["type"] == "PolyData"
    piece = root.find(".//Piece")
    assert int(piece.attrib["NumberOfPoints"]) == len(points)
    assert int(piece.attrib["NumberOfLines"]) == summary["pitch_id"].nunique()


def test_by_pitch_type_export(tmp_path, points, summary):
    written = vtk_export.export_by_pitch_type(points, summary, tmp_path)
    assert len(written) == summary["pitch_type"].nunique()
    assert all(p.exists() for p in written)


def test_pipeline_produces_app_files():
    build_outputs.run()
    for path in (config.SUMMARY_CSV, config.TRAJECTORY_CSV,
                 config.PREVIEW_PNG, config.VTP_PATH, config.PVD_PATH):
        assert path.exists(), f"missing expected output: {path}"
