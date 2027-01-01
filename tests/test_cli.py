
import pytest

from sampler.cli import build_parser, main


def test_parser_accepts_cpu_mode():
    parser = build_parser()

    args = parser.parse_args([
        "--pid", "1234",
        "--mode", "cpu",
    ])

    assert args.mode == "cpu"


def test_cli_rejects_cpu_with_async_aware(monkeypatch):
    monkeypatch.setattr(
        "sys.argv",
        [
            "tachyonpulse",
            "--pid", "1234",
            "--mode", "cpu",
            "--async-aware",
        ],
    )

    with pytest.raises(SystemExit) as exc:
        main()

    assert exc.value.code == 2


def test_cli_forwards_cpu_mode(monkeypatch, tmp_path):
    captured = {}

    def fake_dump(pid, output, duration, mode):
        captured["pid"] = pid
        captured["mode"] = mode

    monkeypatch.setattr("sys.argv", [
        "tachyonpulse",
        "--pid", "1234",
        "--output", str(tmp_path / "cpu.folded"),
        "--format", "folded",
        "--mode", "cpu",
    ])

    monkeypatch.setattr("sampler.cli.dump_to_file", fake_dump)
    monkeypatch.setattr("sampler.cli.validate_pid", lambda pid: None)

    assert main() == 0
    assert captured["pid"] == 1234
    assert captured["mode"] == "cpu"
