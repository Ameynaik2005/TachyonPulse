
# Amey Naik

## Completed Tasks

- Set up Python 3.15.3 environment.
- Created the CLI skeleton.
- Implemented PID validation.
- Verified valid and invalid PID handling.
- Successfully executed all 4 unit tests.

## Pending Tasks

- Implement actual Tachyon sampling and process attachment.
- Configure Linux `ptrace` permissions.
- Coordinate with Shriyash on the sample output format.

## Test Results

- Python Version: 3.15.3
- Pytest Version: 9.2.0
- Total Tests: 4
- Passed: 4
- Failed: 0
- Execution Time: 0.08 seconds

---


# Shriyash Dharkar

## Completed Tasks

- Set up Python 3.15.2 environment, `.gitignore` (`*.folded`), and cross-OS `docs/setup.md`.
- Verified collapsed stack sampling with Tachyon (`profiling.sampling`) and `py-spy` on `toy_target.py`.
- Generated and verified flamegraph visualization (`flame.svg`).
- Documented the sample output format in `docs/sample-format.md`.
- Implemented `dump_samples` in `sampler/dump.py` using Python 3.15's `profiling.sampling` (`CollapsedStackCollector`).
- Added 3 unit tests in `tests/test_dump.py` and verified `dump_samples` against `toy_target.py` (`samples.folded`).
- Successfully executed all 7 unit tests (4 existing + 3 new).

## Pending Tasks

- Integrate `dump_samples` into the CLI and test against the target app.
- Update `README.md` and open a PR to `main`.

## Test Results

- Python Version: 3.15.2
- Pytest Version: 9.2.0
- Total Tests: 7
- Passed: 7
- Failed: 0
- Execution Time: 0.55 seconds

---