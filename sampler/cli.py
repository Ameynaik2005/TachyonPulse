

"""Command-line interface for TachyonPulse."""

import argparse
import subprocess
import sys
from pathlib import Path

from sampler.attach import attach_to_process
from sampler.pid_utils import validate_pid


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tachyonpulse",
        description="Attach TachyonPulse to a running Python process.",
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
        default=Path("profile.html"),
        help="File where profiling output will be saved.",
    )

    parser.add_argument(
        "--format",
        choices=["html", "folded"],
        default="html",
        help="Output format: HTML flame graph or folded stacks.",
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
        "--validate-only",
        action="store_true",
        help="Validate the PID without attaching.",
    )

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.async_mode != "running" and not args.async_aware:
        parser.error("--async-mode requires --async-aware.")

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

    try:
        attach_to_process(
            args.pid,
            args.output,
            output_format=args.format,
            async_aware=args.async_aware,
            async_mode=args.async_mode,
        )

    except PermissionError:
        print(
            "Error: insufficient permission to attach to this process.",
            file=sys.stderr,
        )
        return 2

    except subprocess.CalledProcessError as exc:
        print(
            f"Error: Tachyon profiling failed (exit code {exc.returncode}).",
            file=sys.stderr,
        )
        return 3

    except OSError as exc:
        print(f"Error: could not start Tachyon: {exc}", file=sys.stderr)
        return 3

    print(f"Profiling output saved to: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
