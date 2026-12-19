from sampler.combined_collector import CombinedCollapsedStackCollector


def test_collect_combines_thread_and_async_stacks(monkeypatch):
    collector = CombinedCollapsedStackCollector(sample_interval_usec=1000)

    collected = []

    monkeypatch.setattr(
        collector,
        "_iter_all_frames",
        lambda stacks: iter([(["thread_frame"], 101)]),
    )

    monkeypatch.setattr(
        "sampler.combined_collector.iter_async_frames",
        lambda stacks: iter([(["async_frame"], 202, "task-1")]),
    )

    monkeypatch.setattr(
        collector,
        "process_frames",
        lambda frames, thread_id, weight=1:
            collected.append((frames, thread_id, weight)),
    )

    collector.collect((["thread_snapshot"], ["async_snapshot"]))

    assert collected == [
        (["thread_frame"], 101, 1),
        (["async_frame"], 202, 1),
    ]


def test_collect_uses_snapshot_count_as_weight(monkeypatch):
    collector = CombinedCollapsedStackCollector(sample_interval_usec=1000)

    collected = []

    monkeypatch.setattr(
        collector,
        "_iter_all_frames",
        lambda stacks: iter([(["thread_frame"], 101)]),
    )

    monkeypatch.setattr(
        "sampler.combined_collector.iter_async_frames",
        lambda stacks: iter([]),
    )

    monkeypatch.setattr(
        collector,
        "process_frames",
        lambda frames, thread_id, weight=1:
            collected.append((frames, thread_id, weight)),
    )

    collector.collect(([], []), timestamps_us=[100, 200, 300])

    assert collected == [
        (["thread_frame"], 101, 3),
    ]
