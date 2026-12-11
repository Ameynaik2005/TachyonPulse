# Development Environment Setup

This guide describes how to set up and run TachyonPulse on **Windows**, **macOS**,
and **Linux / WSL2**.

## Requirements

- **Python 3.15** (as specified in the Week 1 plan)
- **Git**
- **A terminal**: PowerShell or Command Prompt (Windows), Terminal/zsh (macOS), or Bash/zsh (Linux / WSL2)
- *(Optional, for FlameGraph SVGs)* **Perl** + [brendangregg/FlameGraph](https://github.com/brendangregg/FlameGraph)

Check the installed Python version:

### Windows (PowerShell or CMD)

```powershell
py -3.15 --version
```

### Linux / WSL2 / macOS

```bash
python3.15 --version
```

If Python 3.15 is not installed, install it from the official Python distribution
for your operating system. Do not use an older Python version because `profiling.sampling`
(Tachyon, PEP 799) was introduced in Python 3.15.

## Clone the repository

```bash
git clone https://github.com/Shriyasshh/TachyonPulse.git
cd TachyonPulse
git switch <your-branch>   # e.g., main or intern-shriyash
```

## Create and activate a virtual environment

### Windows PowerShell

```powershell
py -3.15 -m venv .venv
.venv\Scripts\Activate.ps1
```

*(If PowerShell blocks script execution, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, or use Command Prompt below.)*

### Windows Command Prompt (CMD)

```cmd
py -3.15 -m venv .venv
.venv\Scripts\activate.bat
```

### Linux / WSL2 / macOS

```bash
python3.15 -m venv .venv
source .venv/bin/activate
```

## Verify the environment

```bash
python --version
python -m pip --version
```

The Python version should report `3.15.x`.

## Install development dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

This installs `pytest` (for running the test suite) and `py-spy` (used as a
comparison profiler during format verification).

## Run the CLI

Check the command-line options:

```bash
python -m sampler.cli --help
```

Validate a running Python process:

```bash
python -m sampler.cli --pid <PID> --validate-only
```

Replace `<PID>` with a real process ID. For a quick cross-platform test, print a
Python process ID:

```bash
python -c "import os; print(os.getpid())"
```

## Run tests

```bash
python -m pytest -q
```

## Manual profiling & FlameGraph verification

Before `sampler/dump.py` is integrated into `sampler.cli`, you can verify raw
stack capture on any OS using `toy_target.py`:

1. **Start the target process** in Terminal 1 (it prints its PID and stays busy for 120 seconds):

   ```bash
   python toy_target.py
   ```

2. **Capture collapsed stacks from Terminal 2** (with `.venv` activated):

   **Linux / WSL2 / macOS:**

   ```bash
   sudo "$(which python)" -m profiling.sampling attach -a -d 5 --collapsed -o tachyon.folded <PID>
   sudo "$(which py-spy)" record -p <PID> -d 5 -f raw -o pyspy.folded
   ```

   > **Why `sudo "$(which ...)"` on Linux and macOS?**
   > `ptrace` (Linux) and `task_for_pid` / SIP protections (macOS) restrict reading another process's memory as a normal user. `sudo` provides the required permission without weakening system-wide security, and `"$(which python)"` / `"$(which py-spy)"` preserves your active `.venv` executable path after `sudo` resets `$PATH`.

   **Windows (PowerShell or CMD):**

   Run the terminal **as Administrator** if inspecting a process outside your user session, ensure `.venv` is activated, and run without `sudo`:

   ```powershell
   python -m profiling.sampling attach -a -d 5 --collapsed -o tachyon.folded <PID>
   py-spy record -p <PID> -d 5 -f raw -o pyspy.folded
   ```

   *(`.folded` files are listed in `.gitignore` so sample dumps are never committed accidentally.)*

3. **Render a FlameGraph SVG** (with [brendangregg/FlameGraph](https://github.com/brendangregg/FlameGraph) cloned next to `TachyonPulse`):

   **Linux / WSL2 / macOS:**

   ```bash
   ../FlameGraph/flamegraph.pl tachyon.folded > flame.svg
   ```

   - **Fedora / RHEL note:** If `flamegraph.pl` fails with `Can't locate open.pm in @INC`, install the missing Perl module:
     ```bash
     sudo dnf install perl-open
     ```
   - **Ubuntu / Debian & macOS:** Perl includes `open.pm` by default.

   **Windows:**

   Install Strawberry Perl (or run via Git Bash / WSL) and run:

   ```powershell
   perl ..\FlameGraph\flamegraph.pl tachyon.folded > flame.svg
   ```

   *(Alternatively, on any OS, `py-spy record -p <PID> -d 5 -o flame.svg` generates an SVG directly without needing Perl.)*

   Open `flame.svg` in any web browser to inspect the call stacks interactively.

## Process attachment permissions across OSes

- **Linux / WSL2:** `ptrace` restrictions (`kernel.yama.ptrace_scope`) prevent unprivileged processes from attaching to other processes. Use `sudo` for local development or configure targeted capabilities rather than disabling `ptrace` protections globally.
- **macOS:** System Integrity Protection (SIP) and `task_for_pid` restrictions typically require running the profiler with `sudo` when attaching to another process.
- **Windows:** Attaching to a process owned by the same user usually works directly; inspecting elevated/service processes requires an Administrator terminal.

The current CLI validates process IDs (`--validate-only`). Integration of
`profiling.sampling` into `sampler/attach.py` is scheduled for Week 1 Days 3–4.
