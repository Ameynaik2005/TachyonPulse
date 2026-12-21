
import subprocess
import sys
import time
import json
import urllib.request
import urllib.error
import pytest
import socket
import inspect
from target_app.async_routes import block, json_block
from target_app.nested_routes import (
    nested_block,
    blocking_service,
    blocking_worker,
    nested_io,
    non_blocking_service,
    non_blocking_worker
)
from threading import Event
from concurrent.futures import ThreadPoolExecutor

def start_server(port):
    process = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "target_app.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(port)
        ]
    )

    return process

def stop_process(process):
    if process.poll() is None:

        if sys.platform == "win32":
            subprocess.run(
                [
                    "taskkill",
                    "/PID",
                    str(process.pid),
                    "/T",
                    "/F"
                ],
                capture_output=True
            )

        else:
            process.terminate()

        try:
            process.wait(timeout=5)

        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()

def wait_for_server(process, port, timeout=20):
    deadline = time.monotonic() + timeout

    while time.monotonic() < deadline:

        if process.poll() is not None:
            raise RuntimeError(
                f"Server exited with code "
                f"{process.returncode}"
            )

        try:
            with urllib.request.urlopen(
                f"http://127.0.0.1:{port}/health",
                timeout=1
            ) as response:

                data = json.loads(response.read())

                if (
                    response.status == 200
                    and data["status"] == "ok"
                ):
                    return data["pid"]

        except (urllib.error.URLError, TimeoutError):
            pass

        time.sleep(0.2)

    raise TimeoutError("Target server failed to start")

@pytest.fixture
def target_server():
    port = get_free_port()
    process = start_server(port)

    try:
        actual_pid = wait_for_server(process, port)

        yield {
            "process": process,
            "pid": actual_pid,
            "port": port,
            "url": f"http://127.0.0.1:{port}"
        }

    finally:
        stop_process(process)


def test_target_server(target_server):
    assert target_server["process"].poll() is None

    with urllib.request.urlopen(
        target_server["url"] + "/health",
        timeout=2
    ) as response:

        data = json.loads(response.read())

        assert response.status == 200
        assert data["status"] == "ok"
        assert data["pid"] == target_server["pid"]



def get_free_port():
    with socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    ) as sock:

        sock.bind(("127.0.0.1", 0))

        return sock.getsockname()[1]


def capture_profile(
    pid,
    output,
    async_aware=False,
    async_mode="running"
):
    command = [
        sys.executable,
        "-m",
        "sampler.cli",
        "--pid",
        str(pid),
        "--format",
        "folded",
        "--output",
        str(output)
    ]

    if async_aware:
        command.extend([
            "--async-aware",
            "--async-mode",
            async_mode
        ])

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        timeout=60
    )

    assert result.returncode == 0, (
        result.stdout + result.stderr
    )

    assert output.exists()
    assert output.stat().st_size > 0

    return output




def test_detect_sleep_blocker(target_server, tmp_path):
    samples = profile_endpoint(
        target_server,
        "block",
        tmp_path / "block.folded"
    )

    line = find_source_line(
        block,
        "time.sleep(0.05)"
    )

    frame = f"async_routes.py:block:{line}"

    matching = count_matching_samples(
        samples,
        frame
    )

    print(f"\nDetected frame: {frame}")

    report_detection(samples, matching)

    assert matching > 0


def parse_folded_stacks(output):
    samples = []

    for line in output.read_text(
        encoding="utf-8"
    ).splitlines():

        if not line.strip():
            continue

        stack, count = line.rsplit(" ", 1)

        frames = stack.split(";")

        samples.append((frames, int(count)))

    return samples

def count_matching_samples(samples, *required_frames):
    total = 0

    for frames, count in samples:
        if all(
            required in frames
            for required in required_frames
        ):
            total += count

    return total

def find_source_line(function, statement):
    lines, start_line = inspect.getsourcelines(function)

    matches = [
        start_line + offset
        for offset, line in enumerate(lines)
        if statement in line.strip()
    ]

    if len(matches) != 1:
        raise ValueError(
            f"Expected one match for {statement}, "
            f"found {len(matches)}"
        )

    return matches[0]

def test_parse_folded_stacks(tmp_path):
    output = tmp_path / "sample.folded"

    output.write_text(
        "tid:100;async_routes.py:block:42 100\n"
        "tid:100;base_events.py:_run_once:20 50\n",
        encoding="utf-8"
    )

    samples = parse_folded_stacks(output)

    assert len(samples) == 2

    assert count_matching_samples(
        samples,
        "async_routes.py:block:42"
    ) == 100

    assert count_matching_samples(
        samples,
        "missing_function"
    ) == 0



def profile_endpoint(
    target_server,
    endpoint,
    output,
    async_aware=False,
    async_mode="running"
):
    url = target_server["url"] + "/" + endpoint.lstrip("/")

    stop_event = Event()
    ready_event = Event()

    with ThreadPoolExecutor(max_workers=4) as executor:

        futures = [
            executor.submit(
                load_worker,
                url,
                stop_event,
                ready_event
            )
            for _ in range(4)
        ]

        try:
            assert ready_event.wait(timeout=10), (
                "Load generation failed to start"
            )

            capture_profile(
                target_server["pid"],
                output,
                async_aware=async_aware,
                async_mode=async_mode
            )

        finally:
            stop_event.set()

        total = sum(f.result() for f in futures)

        print(f"\nCompleted requests: {total}")

    return parse_folded_stacks(output)



def report_detection(samples, matching):
    total = sum(count for _, count in samples)

    assert total > 0

    percentage = matching / total * 100

    print(f"\nMatching samples: {matching}")
    print(f"Total stack samples: {total}")
    print(f"Sample proportion: {percentage:.2f}%")

def test_detect_json_blocker(target_server, tmp_path):
    samples = profile_endpoint(
        target_server,
        "json-block",
        tmp_path / "json_block.folded"
    )

    line = find_source_line(
        json_block,
        "data = json.loads(BIG_JSON)"
    )

    frame = f"async_routes.py:json_block:{line}"

    matching = count_matching_samples(
        samples,
        frame
    )

    print(f"\nDetected JSON frame: {frame}")

    report_detection(samples, matching)

    decoder_samples = sum(
        count
        for frames, count in samples
        if frame in frames
        and any(
            f.startswith("decoder.py:JSONDecoder.")
            for f in frames
        )
    )
    print(f"JSON decoder samples: {decoder_samples}")

    assert decoder_samples > 0

    assert matching > 0


def test_detect_nested_blocker(target_server, tmp_path):
    samples = profile_endpoint(
        target_server,
        "nested-block",
        tmp_path / "nested_block.folded"
    )

    route_line = find_source_line(
        nested_block,
        "result = await blocking_service()"
    )

    service_line = find_source_line(
        blocking_service,
        "await blocking_worker()"
    )

    worker_line = find_source_line(
        blocking_worker,
        "time.sleep(0.05)"
    )

    route_frame = (
        f"nested_routes.py:nested_block:{route_line}"
    )

    service_frame = (
        f"nested_routes.py:blocking_service:{service_line}"
    )

    worker_frame = (
        f"nested_routes.py:blocking_worker:{worker_line}"
    )

    matching = sum(
        count
        for frames, count in samples
        if all(
            f in frames
            for f in (
                route_frame,
                service_frame,
                worker_frame
            )
        )
        and frames.index(route_frame)
        < frames.index(service_frame)
        < frames.index(worker_frame)
    )

    print("\nDetected nested blocking chain:")
    print(route_frame)
    print(service_frame)
    print(worker_frame)

    report_detection(samples, matching)

    assert matching > 0

def load_worker(url, stop_event, ready_event):
    count = 0

    while not stop_event.is_set():
        with urllib.request.urlopen(
            url, timeout=10
        ) as response:
            response.read()

        count += 1
        ready_event.set()

    return count


def test_detect_suspended_chain(target_server, tmp_path):

    samples = profile_endpoint(
        target_server,
        "nested-io",
        tmp_path / "nested_io_async.folded",
        async_aware=True,
        async_mode="all"
    )

    route_line = find_source_line(
        nested_io,
        "await non_blocking_service()"
    )

    service_line = find_source_line(
        non_blocking_service,
        "await non_blocking_worker()"
    )

    worker_line = find_source_line(
        non_blocking_worker,
        "await asyncio.sleep(0.2)"
    )

    route_frame = f"nested_routes.py:nested_io:{route_line}"

    service_frame = (
        f"nested_routes.py:non_blocking_service:{service_line}"
    )

    worker_frame = (
        f"nested_routes.py:non_blocking_worker:{worker_line}"
    )

    matching = sum(
        count
        for frames, count in samples
        if all(
            f in frames
            for f in (
                route_frame,
                service_frame,
                worker_frame
            )
        )
        and frames.index(route_frame)
        < frames.index(service_frame)
        < frames.index(worker_frame)
    )

    print("\nExpected suspended coroutine chain:")
    print(route_frame)
    print(service_frame)
    print(worker_frame)

    report_detection(samples, matching)

    assert matching > 0, (
        "Expected coroutine chain not found"
    )
