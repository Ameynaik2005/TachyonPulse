import json
from pathlib import Path

import pytest

from sampler.converter import (
    convert_file,
    convert_folded_text,
    folded_to_flamegraph_tree,
)

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_converts_pyspy_raw_to_frozen_format():
    raw = (
        "<module> (toy_target.py:27);busy (toy_target.py:18);slow_leaf (toy_target.py:13) 143\n"
        "<module> (toy_target.py:27);busy (toy_target.py:18);slow_leaf (toy_target.py:13);"
        "slow_leaf.<locals>.<genexpr> (toy_target.py:13) 356\n"
    )
    converted = convert_folded_text(raw, default_tid=42)
    lines = converted.splitlines()

    assert lines == [
        "tid:42;toy_target.py:<module>:27;toy_target.py:busy:18;toy_target.py:slow_leaf:13;"
        "toy_target.py:slow_leaf.<locals>.<genexpr>:13 356",
        "tid:42;toy_target.py:<module>:27;toy_target.py:busy:18;toy_target.py:slow_leaf:13 143",
    ]


def test_normalizes_paths_merges_duplicates_and_preserves_async_task_frames():
    raw = (
        "# comment line should be ignored\n"
        "\n"
        "tid:909281;<task>:Task-12:0;/srv/app/target_app/async_routes.py:block:39 20\r\n"
        "tid:909281;<task>:Task-12:0;C:\\repo\\target_app\\async_routes.py:block:39 30\n"
        "tid:909281;<native> 5\n"
    )
    converted = convert_folded_text(raw)
    assert converted.splitlines() == [
        "tid:909281;<task>:Task-12:0;async_routes.py:block:39 50",
        "tid:909281;<native> 5",
    ]


def test_strip_idle_filters_epoll_selector_stacks():
    raw = (
        "tid:909281;base_events.py:_run_once:2032;selectors.py:EpollSelector.select:452 4995\n"
        "tid:909281;async_routes.py:json_block:49;json/__init__.py:loads:346 42\n"
    )
    converted = convert_folded_text(raw, strip_idle=True)
    assert converted.splitlines() == [
        "tid:909281;async_routes.py:json_block:49;__init__.py:loads:346 42"
    ]


def test_folded_to_flamegraph_tree_builds_sorted_hierarchy():
    folded = (
        "tid:1;main.py:run:10;routes.py:block:20 50\n"
        "tid:1;main.py:run:10;routes.py:slow:30 15\n"
    )
    tree = folded_to_flamegraph_tree(folded)
    assert tree["name"] == "root"
    assert tree["value"] == 65
    assert len(tree["children"]) == 1

    tid_node = tree["children"][0]
    assert tid_node["name"] == "tid:1"
    assert tid_node["value"] == 65

    run_node = tid_node["children"][0]
    assert run_node["name"] == "main.py:run:10"
    assert [c["name"] for c in run_node["children"]] == [
        "routes.py:block:20",
        "routes.py:slow:30",
    ]
    assert [c["value"] for c in run_node["children"]] == [50, 15]


def test_rejects_malformed_lines():
    with pytest.raises(ValueError, match="sample count"):
        convert_folded_text("tid:1;a.py:f:1 not_a_number\n")

    with pytest.raises(ValueError, match="positive"):
        convert_folded_text("tid:1;a.py:f:1 0\n")

    with pytest.raises(ValueError, match="empty frame"):
        convert_folded_text("tid:1;;a.py:f:1 10\n")


def test_convert_file_writes_folded_and_json(tmp_path: Path):
    src = tmp_path / "raw.folded"
    src.write_text("<module> (toy_target.py:27);busy (toy_target.py:18) 25\n", encoding="utf-8")

    out_folded = tmp_path / "out.folded"
    convert_file(src, out_folded)
    assert out_folded.read_text(encoding="utf-8") == (
        "tid:0;toy_target.py:<module>:27;toy_target.py:busy:18 25\n"
    )

    out_json = tmp_path / "out.json"
    convert_file(src, out_json, as_json=True)
    payload = json.loads(out_json.read_text(encoding="utf-8"))
    assert payload["name"] == "root"
    assert payload["value"] == 25
