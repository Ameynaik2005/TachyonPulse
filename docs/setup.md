# Development Environment Setup

This guide describes the initial TachyonPulse development environment.

## Requirements

- Python 3.15, as specified in the Week 1 plan
- Git
- A terminal (PowerShell on Windows or a Linux shell)
- Linux/WSL2 Ubuntu for the later `ptrace` attachment work

Check the installed Python version:

### Windows

```powershell
py -3.15 --version
```

### Linux / WSL2

```bash
python3.15 --version
```

If Python 3.15 is not installed, install it using the official Python distribution
for your operating system. Do not continue using a different interpreter while
claiming that the Python 3.15 environment has been verified.

## Clone the repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd TachyonPulse
```

Replace `<YOUR_REPOSITORY_URL>` with your actual GitHub repository URL.

## Create a virtual environment

### Windows PowerShell

```powershell
py -3.15 -m venv .venv
.venv\Scripts\Activate.ps1
```

### Linux / WSL2

```bash
python3.15 -m venv .venv
source .venv/bin/activate
```

## Verify the environment

```bash
python --version
python -m pip --version
```

The Python version should report 3.15.x.

## Install development dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Run the CLI

Check the command-line options:

```bash
python -m sampler.cli --help
```

Validate the current Python process:

```bash
python -m sampler.cli --pid <PID> --validate-only
```

Replace `<PID>` with a real process ID. For a quick test, use the current
Python process ID from a Python shell:

```bash
python -c "import os; print(os.getpid())"
```

## Run tests

```bash
python -m pytest -q
```

## Linux process attachment permissions

The planned attachment implementation uses Linux process-inspection mechanisms.
Linux `ptrace` restrictions may prevent one process from inspecting another.

Before enabling attachment, the team must document and test the required
permissions in its agreed Linux environment. Do not disable system security
controls globally just to make the profiler work.

The current Day 2 CLI validates process IDs. It does not yet perform Tachyon
sampling or attach to another process.
