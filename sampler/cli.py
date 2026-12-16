
"""Command-line interface for TachyonPulse."""

import argparse
import subprocess
import sys
from pathlib import Path

from sampler.attach import attach_to_process, dump_to_file
from sampler.pid_utils import validate_pid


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
        "--format",
        choices=["html", "folded"],
        default="html",
        help="Output format: HTML flame graph or collapsed stack samples.",
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Output file path.",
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
        if args.format == "html":
            attach_to_process(args.pid, output)
        else:
            dump_to_file(args.pid, output)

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
