import csv
import tempfile

import matplotlib
matplotlib.use("Agg")

import ggseg


ATLAS_ROWS = [
    {
        "label": "region_a_left", "region": "region_a", "hemi": "left",
        "view": "lateral", "x": "0", "y": "0", ".group": "1",
        "subgroup": "1", ".feature_id": "a"
    },
    {
        "label": "region_a_left", "region": "region_a", "hemi": "left",
        "view": "lateral", "x": "1", "y": "0", ".group": "1",
        "subgroup": "1", ".feature_id": "a"
    },
    {
        "label": "region_a_left", "region": "region_a", "hemi": "left",
        "view": "lateral", "x": "0", "y": "1", ".group": "1",
        "subgroup": "1", ".feature_id": "a"
    },
    {
        "label": "region_b_left", "region": "region_b", "hemi": "left",
        "view": "lateral", "x": "2", "y": "0", ".group": "2",
        "subgroup": "1", ".feature_id": "b"
    },
    {
        "label": "region_b_left", "region": "region_b", "hemi": "left",
        "view": "lateral", "x": "3", "y": "0", ".group": "2",
        "subgroup": "1", ".feature_id": "b"
    },
    {
        "label": "region_b_left", "region": "region_b", "hemi": "left",
        "view": "lateral", "x": "2", "y": "1", ".group": "2",
        "subgroup": "1", ".feature_id": "b"
    },
]


def _write_atlas_csv(rows):
    f = tempfile.NamedTemporaryFile("w", newline="", suffix=".csv", delete=False)
    with f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    return f.name


def test_read_polygon_atlas_and_validate_schema():
    path = _write_atlas_csv(ATLAS_ROWS)
    atlas = ggseg.read_polygon_atlas(path)
    assert len(atlas) == 6
    assert atlas[0]["x"] == 0.0
    assert atlas[2]["y"] == 1.0
    assert ggseg.validate_polygon_atlas(atlas) is True


def test_join_polygon_values_by_label():
    atlas = [dict(row) for row in ATLAS_ROWS]
    joined = ggseg.join_polygon_values(
        atlas,
        {"region_a_left": 1.5, "region_b_left": 2.5},
        match_column="label",
    )
    values = set(row["value"] for row in joined)
    assert values == {1.5, 2.5}


def test_join_polygon_values_strict_reports_unmatched():
    atlas = [dict(row) for row in ATLAS_ROWS]
    try:
        ggseg.join_polygon_values(
            atlas,
            {"missing_region": 1.5},
            match_column="label",
            strict=True,
        )
    except ValueError as exc:
        assert "missing_region" in str(exc)
    else:
        raise AssertionError("strict join should fail for unmatched labels")


def test_plot_polygons_with_fill_hex_identity_colors():
    atlas = []
    for row in ATLAS_ROWS:
        out = dict(row)
        out["fill_hex"] = "#FF0000" if out["label"] == "region_a_left" else "#0000FF"
        atlas.append(out)

    ax = ggseg.plot_polygons(
        atlas,
        fill_column="fill_hex",
        background="w",
        edgecolor="k",
        add_colorbar=False,
        show=False,
    )
    assert len(ax.patches) == 2
