from pathlib import Path

import pytest

from sampler.diff import (
    compare_snapshots,
    load_snapshot,
    save_diff_json,
)


def test_load_snapshot_calculates_self_and_total_counts(tmp_path: Path):
    snapshot = tmp_path / "sample.folded"
    snapshot.write_text(
        "tid:1;app.py:main:1;app.py:work:2 40\n"
        "tid:1;app.py:main:1;app.py:other:3 60\n",
        encoding="utf-8",
    )

    result = load_snapshot(snapshot)

    assert result["total_samples"] == 100
    assert result["total_counts"]["app.py:main:1"] == 100
    assert result["total_counts"]["app.py:work:2"] == 40
    assert result["self_counts"]["app.py:work:2"] == 40


def test_compare_snapshots_normalizes_different_sample_lengths(tmp_path: Path):
    baseline = tmp_path / "baseline.folded"
    current = tmp_path / "current.folded"

    baseline.write_text(
        "tid:1;app.py:main:1;app.py:work:2 40\n"
        "tid:1;app.py:main:1;app.py:other:3 60\n",
        encoding="utf-8",
    )

    current.write_text(
        "tid:2;app.py:main:1;app.py:work:2 140\n"
        "tid:2;app.py:main:1;app.py:other:3 60\n",
        encoding="utf-8",
    )

    results = compare_snapshots(baseline, current)
    by_function = {item["function"]: item for item in results}

    work = by_function["app.py:work:2"]
    other = by_function["app.py:other:3"]

    assert work["baseline_pct"] == 40.0
    assert work["current_pct"] == 70.0
    assert work["delta_pct"] == 30.0
    assert work["status"] == "regressed"

    assert other["baseline_pct"] == 60.0
    assert other["current_pct"] == 30.0
    assert other["status"] == "improved"


def test_compare_snapshots_identifies_new_and_removed_functions(tmp_path: Path):
    baseline = tmp_path / "baseline.folded"
    current = tmp_path / "current.folded"

    baseline.write_text(
        "tid:1;app.py:old:1 50\n"
        "tid:1;app.py:common:2 50\n",
        encoding="utf-8",
    )

    current.write_text(
        "tid:1;app.py:new:1 50\n"
        "tid:1;app.py:common:2 50\n",
        encoding="utf-8",
    )

    results = compare_snapshots(baseline, current)
    by_function = {item["function"]: item for item in results}

    assert by_function["app.py:new:1"]["status"] == "new"
    assert by_function["app.py:old:1"]["status"] == "removed"


def test_compare_snapshots_includes_self_percentages(tmp_path: Path):
    baseline = tmp_path / "baseline.folded"
    current = tmp_path / "current.folded"

    baseline.write_text(
        "tid:1;app.py:main:1;app.py:work:2 100\n",
        encoding="utf-8",
    )
    current.write_text(
        "tid:1;app.py:main:1;app.py:work:2 200\n",
        encoding="utf-8",
    )

    results = compare_snapshots(baseline, current)
    work = next(item for item in results if item["function"] == "app.py:work:2")

    assert work["self_baseline_pct"] == 100.0
    assert work["self_current_pct"] == 100.0
    assert work["self_delta_pct"] == 0.0


def test_save_diff_json(tmp_path: Path):
    output = tmp_path / "nested" / "diff.json"

    save_diff_json(
        [{"function": "app.py:work:2", "status": "regressed"}],
        output,
    )

    assert output.exists()
    assert '"status": "regressed"' in output.read_text(encoding="utf-8")


def test_load_snapshot_rejects_empty_snapshot(tmp_path: Path):
    snapshot = tmp_path / "empty.folded"
    snapshot.write_text("", encoding="utf-8")

    with pytest.raises(ValueError, match="no samples"):
        load_snapshot(snapshot)


def test_load_snapshot_rejects_invalid_sample_count(tmp_path: Path):
    snapshot = tmp_path / "invalid.folded"
    snapshot.write_text("tid:1;app.py:main:1 abc\n", encoding="utf-8")

    with pytest.raises(ValueError, match="invalid sample count"):
        load_snapshot(snapshot)


def test_load_snapshot_rejects_non_positive_sample_count(tmp_path: Path):
    snapshot = tmp_path / "invalid.folded"
    snapshot.write_text("tid:1;app.py:main:1 0\n", encoding="utf-8")

    with pytest.raises(ValueError, match="must be positive"):
        load_snapshot(snapshot)


def test_compare_identical_snapshots_reports_unchanged(tmp_path: Path):
    baseline = tmp_path / "baseline.folded"

    baseline.write_text(
        "tid:1;app.py:main:1;app.py:work:2 60\n"
        "tid:1;app.py:main:1;app.py:other:3 40\n",
        encoding="utf-8",
    )

    results = compare_snapshots(baseline, baseline)

    assert results
    assert all(item["status"] == "unchanged" for item in results)
    assert all(item["delta_pct"] == 0.0 for item in results)


def test_compare_snapshots_ranks_regressed_function_first(tmp_path: Path):
    baseline = tmp_path / "baseline.folded"
    current = tmp_path / "current.folded"

    baseline.write_text(
        "tid:1;app.py:slow_task:10 10\n"
        "tid:1;app.py:fast_task:20 90\n",
        encoding="utf-8",
    )

    current.write_text(
        "tid:1;app.py:slow_task:10 50\n"
        "tid:1;app.py:fast_task:20 50\n",
        encoding="utf-8",
    )

    results = compare_snapshots(baseline, current)

    assert results[0]["function"] == "app.py:slow_task:10"
    assert results[0]["status"] == "regressed"
    assert results[0]["delta_pct"] == 40.0
