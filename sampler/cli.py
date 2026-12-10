"""Command-line interface for TachyonPulse."""

import argparse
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
        default=Path("samples.folded"),
        help="File where profiling samples will be written "
             "(default: samples.folded).",
    )
    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="Validate that the PID exists without attempting attachment.",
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
        print(f"Error: process with PID {args.pid} was not found.", file=sys.stderr)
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
        attach_to_process(args.pid, args.output)
    except NotImplementedError as exc:
        print(f"Attachment pending: {exc}", file=sys.stderr)
        return 3
    except PermissionError:
        print(
            "Error: insufficient permission to attach to this process.",
            file=sys.stderr,
        )
        return 2

    print(f"Samples written to: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
