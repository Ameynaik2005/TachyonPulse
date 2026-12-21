# Sample Output Format

TachyonPulse stores raw profiling data as **collapsed (folded) stacks**—a plain-text
format where every unique call stack and its sample count occupy a single line.
This common format lets `sampler/`, `diff_engine/`, and the frontend FlameGraph
visualizations interoperate cleanly.

## Tachyon Collapsed Stack Format

Each line produced by Python 3.15's `profiling.sampling` (`--collapsed`) has the structure:

```text
tid:<thread_id>;<frame_1>;<frame_2>;...;<frame_n> <sample_count>
```

- **Thread prefix (`tid:<thread_id>`)**: OS/interpreter thread ID that executed the stack.
- **Frames (`;`-separated, outermost → innermost)**: Entry point on the left (`<module>`), active leaf frame on the right. Each Python frame is formatted as:
  ```text
  <filename>:<function>:<line_number>
  ```
- **Sample count (after the trailing space)**: Integer count of how many times that exact stack was observed during the sampling window.

### Example (captured from `toy_target.py`)

```text
tid:53790;toy_target.py:<module>:16;toy_target.py:busy:10;toy_target.py:slow_leaf:6;toy_target.py:slow_leaf.<locals>.<genexpr>:6 2372
tid:53790;toy_target.py:<module>:16;toy_target.py:busy:10;toy_target.py:slow_leaf:6 1349
```

Reading the first line:
- Thread `53790` ran `toy_target.py` line `16` (`<module>`), which called `busy` (line `10`), which called `slow_leaf` (line `6`), which was executing the generator expression (`<genexpr>`) at line `6`.
- That exact stack was sampled **2,372 times**.

## How `py-spy` (`-f raw`) Differs

During format verification we also sampled the same `toy_target.py` process with `py-spy record -f raw`:

```text
<module> (toy_target.py:16);busy (toy_target.py:10);slow_leaf (toy_target.py:6) 144
<module> (toy_target.py:16);busy (toy_target.py:10);slow_leaf (toy_target.py:6);slow_leaf.<locals>.<genexpr> (toy_target.py:6) 355
```

| Aspect | Tachyon (`profiling.sampling --collapsed`) | `py-spy` (`-f raw`) |
| --- | --- | --- |
| Thread prefix | Includes `tid:<id>;` as the first token | Omitted (frames only) |
| Frame syntax | `file.py:func:line` (e.g., `toy_target.py:busy:10`) | `func (file.py:line)` (e.g., `busy (toy_target.py:10)`) |
| Separator | Semicolon `;` between frames, space before count | Semicolon `;` between frames, space before count |

Both formats are compatible with Brendan Gregg's `flamegraph.pl` for generating SVG flamegraphs.

> **Week 2 Frozen Contract:** For the agreed CLI-to-UI specification (including `--async-aware` task boundary tokens, converter normalization, and `d3-flame-graph` JSON schema), see [folded-stack-contract.md](file:///home/shrriyash/Knowledge%20Development/Internship/TachyonPulse/docs/folded-stack-contract.md).

## Notes for Downstream Components (Week 3 Diff Engine)

- **Strip `tid:` before comparing snapshots:** Because `tid:<id>` changes on every process restart, `diff_engine/` must strip or normalize the leading `tid:<id>;` token when diffing two `.folded` files from different runs.
- **Line-number sensitivity:** Because line numbers are embedded in each frame (`file.py:func:line`), code edits that shift line numbers between commits will appear as distinct frames unless normalized.
