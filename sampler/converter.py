"""Convert Week 1 raw profiling samples into TachyonPulse's frozen folded format."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import re
from typing import Literal

SourceFormat = Literal["auto", "tachyon", "pyspy"]

_PYSPY_FRAME_RE = re.compile(r"^(?P<func>.+?)\s+\((?P<location>[^()]+)\)$")
_TID_TOKEN_RE = re.compile(r"^tid:(\d+)$")
_SPECIAL_EXACT_FRAMES = frozenset({"<native>", "<GC>"})


def _basename(filepath: str) -> str:
    """Return the file basename for both POSIX and Windows paths."""
    return filepath.replace("\\", "/").rsplit("/", 1)[-1]


def _normalize_tachyon_frame(token: str) -> str:
    """Normalize a single Tachyon/folded frame token to frozen contract form."""
    if token in _SPECIAL_EXACT_FRAMES or token.startswith(("task:", "<task>:")):
        return token

    parts = token.rsplit(":", 2)
    if len(parts) == 3 and parts[2].isdigit():
        file_part, func_part, line_part = parts
        if file_part.startswith("<frozen ") and file_part.endswith(">"):
            return f"{file_part}:{func_part}:{line_part}"
        return f"{_basename(file_part)}:{func_part}:{line_part}"

    return token


def _convert_pyspy_frame(token: str) -> str:
    """Convert a ``py-spy -f raw`` frame (`func (file:line)`) to `file:func:line`."""
    match = _PYSPY_FRAME_RE.match(token)
    if not match:
        return _normalize_tachyon_frame(token)

    func = match.group("func").strip()
    location = match.group("location").strip()
    loc_file, sep, loc_line = location.rpartition(":")
    if sep and loc_line.isdigit():
        return f"{_basename(loc_file)}:{func}:{loc_line}"
    return f"{_basename(location)}:{func}:0"


def _detect_line_format(tokens: list[str], source_format: SourceFormat) -> Literal["tachyon", "pyspy"]:
    """Determine whether a tokenized stack line uses Tachyon or py-spy syntax."""
    if source_format != "auto":
        return source_format
    if tokens and _TID_TOKEN_RE.match(tokens[0]):
        return "tachyon"
    if any(_PYSPY_FRAME_RE.match(token) for token in tokens):
        return "pyspy"
    return "tachyon"


def _parse_stack_line(raw_line: str, line_number: int) -> tuple[list[str], int]:
    """Parse one non-empty folded line into ``(tokens, count)``."""
    stack_part, sep, count_part = raw_line.rpartition(" ")
    if not sep or not stack_part.strip():
        raise ValueError(f"Line {line_number}: expected '<stack> <count>', got {raw_line!r}")

    try:
        count = int(count_part)
    except ValueError as exc:
        raise ValueError(
            f"Line {line_number}: invalid sample count {count_part!r}"
        ) from exc

    if count <= 0:
        raise ValueError(f"Line {line_number}: sample count must be positive, got {count}")

    tokens = [token.strip() for token in stack_part.split(";")]
    if any(not token for token in tokens):
        raise ValueError(f"Line {line_number}: empty frame token in {raw_line!r}")

    return tokens, count


def convert_folded_text(
    raw_text: str,
    *,
    source_format: SourceFormat = "auto",
    default_tid: int = 0,
    strip_idle: bool = False,
) -> str:
    """Transform Week 1 raw collapsed samples into the frozen v1.0 folded format.

    Args:
        raw_text: Input text in Tachyon ``--collapsed`` or ``py-spy -f raw`` format.
        source_format: Input format hint (``"auto"``, ``"tachyon"``, or ``"pyspy"``).
        default_tid: Thread ID used when input stacks omit a ``tid:<id>`` prefix.
        strip_idle: If ``True``, drop idle selector poll stacks (``EpollSelector.select``).

    Returns:
        Canonical frozen `.folded` text sorted descending by sample count.
    """
    if source_format not in ("auto", "tachyon", "pyspy"):
        raise ValueError(f"Unsupported source_format: {source_format!r}")
    if isinstance(default_tid, bool) or not isinstance(default_tid, int) or default_tid < 0:
        raise ValueError("default_tid must be a non-negative integer.")

    aggregated: Counter[str] = Counter()

    for line_number, raw_line in enumerate(raw_text.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue

        tokens, count = _parse_stack_line(line, line_number)
        detected = _detect_line_format(tokens, source_format)

        if detected == "pyspy":
            normalized_frames = [_convert_pyspy_frame(tok) for tok in tokens]
            tid_token = f"tid:{default_tid}"
        else:
            if _TID_TOKEN_RE.match(tokens[0]):
                tid_token = tokens[0]
                frame_tokens = tokens[1:]
            else:
                tid_token = f"tid:{default_tid}"
                frame_tokens = tokens
            normalized_frames = [_normalize_tachyon_frame(tok) for tok in frame_tokens]

        if not normalized_frames:
            raise ValueError(f"Line {line_number}: stack contains no frames after tid prefix.")

        if strip_idle and any("EpollSelector.select" in frame for frame in normalized_frames):
            continue

        canonical_stack = ";".join([tid_token, *normalized_frames])
        aggregated[canonical_stack] += count

    sorted_items = sorted(aggregated.items(), key=lambda item: (-item[1], item[0]))
    if not sorted_items:
        return ""
    return "\n".join(f"{stack} {count}" for stack, count in sorted_items) + "\n"


def folded_to_flamegraph_tree(folded_text: str, root_name: str = "root") -> dict:
    """Convert frozen `.folded` text into a `d3-flame-graph` hierarchy dictionary."""
    root: dict = {"name": root_name, "value": 0, "_children": {}}

    for line_number, raw_line in enumerate(folded_text.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue

        tokens, count = _parse_stack_line(line, line_number)
        root["value"] += count

        node = root
        for token in tokens:
            children_map = node["_children"]
            if token not in children_map:
                children_map[token] = {"name": token, "value": 0, "_children": {}}
            node = children_map[token]
            node["value"] += count

    def _finalize(node: dict) -> dict:
        children = [_finalize(child) for child in node["_children"].values()]
        children.sort(key=lambda child: (-child["value"], child["name"]))
        return {"name": node["name"], "value": node["value"], "children": children}

    return _finalize(root)


def convert_file(
    input_path: Path | str,
    output_path: Path | str,
    *,
    source_format: SourceFormat = "auto",
    default_tid: int = 0,
    strip_idle: bool = False,
    as_json: bool = False,
) -> Path:
    """Read a Week 1 raw sample file and write frozen `.folded` or flamegraph `.json`."""
    src = Path(input_path)
    dst = Path(output_path)
    dst.parent.mkdir(parents=True, exist_ok=True)

    raw_text = src.read_text(encoding="utf-8", errors="surrogatepass")
    frozen_text = convert_folded_text(
        raw_text,
        source_format=source_format,
        default_tid=default_tid,
        strip_idle=strip_idle,
    )

    if as_json or dst.suffix.lower() == ".json":
        tree = folded_to_flamegraph_tree(frozen_text)
        dst.write_text(json.dumps(tree, indent=2) + "\n", encoding="utf-8")
    else:
        dst.write_text(frozen_text, encoding="utf-8")

    return dst


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tachyonpulse-converter",
        description="Convert Week 1 raw samples into the frozen folded-stack format.",
    )
    parser.add_argument("input", type=Path, help="Input raw sample file (.folded).")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        required=True,
        help="Destination file (.folded or .json).",
    )
    parser.add_argument(
        "--format",
        dest="source_format",
        choices=["auto", "tachyon", "pyspy"],
        default="auto",
        help="Input raw sample format (default: auto).",
    )
    parser.add_argument(
        "--default-tid",
        type=int,
        default=0,
        help="Fallback thread ID when missing from raw input (default: 0).",
    )
    parser.add_argument(
        "--strip-idle",
        action="store_true",
        help="Exclude idle EpollSelector.select stacks from converted output.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Export d3-flame-graph JSON hierarchy instead of folded text.",
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()
    out_path = convert_file(
        args.input,
        args.output,
        source_format=args.source_format,
        default_tid=args.default_tid,
        strip_idle=args.strip_idle,
        as_json=args.json,
    )
    print(f"Converted sample written to: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
