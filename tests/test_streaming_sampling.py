from streaming.sampling import collect_snapshot


def test_collect_snapshot(monkeypatch):

    def fake_dump(pid, output, duration, rate_hz):
        output.write_text(
            "tid:1;main.py:worker:10 1500\n"
            "tid:1;main.py:idle:20 500\n",
            encoding="utf-8"
        )

        return output

    monkeypatch.setattr(
        "streaming.sampling.dump_samples",
        fake_dump
    )

    snapshot = collect_snapshot(1234, 2.0)

    assert snapshot["window_s"] == 2.0
    assert snapshot["samples"] == 2000
    assert "worker" in snapshot["stacks"]