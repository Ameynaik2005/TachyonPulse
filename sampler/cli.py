
"""Command-line interface for TachyonPulse."""

import argparse
import subprocess
import sys
from pathlib import Path

from sampler.attach import attach_to_process, dump_to_file
from sampler.diff import compare_snapshots, print_diff_table, save_diff_json
from sampler.pid_utils import validate_pid


def run_diff(args):
    """Compare two folded snapshots and export JSON."""
    try:
        results = compare_snapshots(args.baseline, args.current)

        print_diff_table(results)

        output = save_diff_json(results, args.output)
        print(f"\nDifferential report saved to: {output}")
        return 0

    except (ValueError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


def build_diff_parser():
    parser = argparse.ArgumentParser(
        prog="tachyonpulse diff",
        description="Compare baseline and candidate folded snapshots.",
    )

    parser.add_argument("baseline", type=Path, help="Baseline .folded file.")
    parser.add_argument("current", type=Path, help="Candidate .folded file.")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("diff.json"),
        help="JSON report path (default: diff.json).",
    )

    return parser


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tachyonpulse",
        description="Profile a running Python process.",
    )

    parser.add_argument(
        "--pid",
        type=int,
        required=True,
        help="Process ID of the application to inspect.",
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Output file path.",
    )

    parser.add_argument(
        "--format",
        choices=["html", "folded"],
        default="html",
        help="Output format: HTML flame graph or folded stacks.",
    )

    parser.add_argument(
        "--mode",
        choices=["wall", "cpu", "gil", "exception"],
        default="wall",
        help="Profiling mode (default: wall).",
    )

    parser.add_argument(
        "--async-aware",
        action="store_true",
        help="Enable async-aware profiling.",
    )

    parser.add_argument(
        "--async-mode",
        choices=["running", "all"],
        default="running",
        help="Select running tasks or all tasks.",
    )

    parser.add_argument(
        "--duration",
        type=int,
        default=10,
        help="Profiling duration in seconds (default: 10).",
    )

    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="Validate the PID without attaching.",
    )

    return parser


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] == "diff":
        parser = build_diff_parser()
        args = parser.parse_args(sys.argv[2:])
        return run_diff(args)

    parser = build_parser()
    args = parser.parse_args()

    if args.async_mode != "running" and not args.async_aware:
        parser.error("--async-mode requires --async-aware.")

    if args.async_aware and args.mode != "wall":
        parser.error(
            "Profiling modes other than wall cannot be combined "
            "with --async-aware."
        )

    if args.duration <= 0:
        parser.error("--duration must be greater than zero.")

    try:
        validate_pid(args.pid)

    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    except ProcessLookupError:
        print(
            f"Error: process with PID {args.pid} was not found.",
            file=sys.stderr,
        )
        return 2

    except PermissionError:
        print(
            f"Error: permission denied while checking PID {args.pid}.",
            file=sys.stderr,
        )
        return 2

    print(f"PID {args.pid} is valid and the process is accessible.")

    if args.validate_only:
        print("Validation completed. No attachment was attempted.")
        return 0

    output = args.output or (
        Path("profile.html")
        if args.format == "html"
        else Path("samples.folded")
    )

    try:
        if args.async_aware or args.format == "html":
            attach_to_process(
                args.pid,
                output,
                output_format=args.format,
                async_aware=args.async_aware,
                async_mode=args.async_mode,
                duration=args.duration,
                mode=args.mode,
            )
        else:
            dump_to_file(
                args.pid,
                output,
                duration=args.duration,
                mode=args.mode,
            )

    except PermissionError:
        print(
            "Error: insufficient permission to attach to this process.",
            file=sys.stderr,
        )
        return 2

    except RuntimeError as exc:
        print(f"Sampling failed: {exc}", file=sys.stderr)
        return 3

    except subprocess.CalledProcessError as exc:
        print(
            f"Error: Tachyon profiling failed (exit code {exc.returncode}).",
            file=sys.stderr,
        )
        return 3

    except OSError as exc:
        print(f"Error: could not start Tachyon: {exc}", file=sys.stderr)
        return 3

    print(f"Profiling output saved to: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
