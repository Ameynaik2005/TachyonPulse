import argparse
import asyncio
import hashlib
import json
import time

from pathlib import Path
from statistics import mean

import websockets

from streaming.protocol import ProfilingSnapshot


URL = "ws://127.0.0.1:8001/ws"

MAX_WAIT = 5.0

async def monitor_client(client_id, duration):

    records = {}
    intervals = []

    start = None
    previous_time = None
    previous_seq = None

    missed = 0
    elapsed = 0
    error = None
    first_delay = None

    try:
        async with websockets.connect(
            URL,
            open_timeout=10,
            max_size=16 * 1024 * 1024
        ) as websocket:

            start = time.monotonic()
            deadline = start + duration

            while True:

                remaining = deadline - time.monotonic()

                if remaining <= 0:
                    break

                try:
                    raw = await asyncio.wait_for(
                        websocket.recv(),
                        timeout=min(MAX_WAIT, remaining)
                    )

                except TimeoutError:

                    if remaining <= MAX_WAIT:
                        break

                    raise RuntimeError(
                        "No snapshot received within 5 seconds"
                    )

                now = time.monotonic()

                snapshot = ProfilingSnapshot.model_validate_json(raw)

                if previous_time is None:
                    first_delay = now - start

                else:
                    intervals.append(now - previous_time)

                if previous_seq is not None:

                    if snapshot.seq <= previous_seq:
                        raise ValueError(
                            "Out-of-order snapshot"
                        )

                    missed += snapshot.seq - previous_seq - 1

                fingerprint = hashlib.sha256(
                    snapshot.model_dump_json().encode()
                ).hexdigest()

                records[snapshot.seq] = {
                    "samples": snapshot.samples,
                    "fingerprint": fingerprint
                }

                previous_time = now
                previous_seq = snapshot.seq

                print(
                    f"Client {client_id} | "
                    f"Sequence: {snapshot.seq} | "
                    f"Samples: {snapshot.samples}"
                )

            elapsed = time.monotonic() - start

    except Exception as exc:

        error = f"{type(exc).__name__}: {exc}"

        if start is not None:
            elapsed = time.monotonic() - start

    average_interval = mean(intervals) if intervals else None

    tail = (
        start + elapsed - previous_time
        if previous_time is not None
        else elapsed
    )

    max_wait = max(
        intervals + [first_delay or 0, tail, 0]
    )

    passed = (
        error is None
        and elapsed >= duration
        and len(records) >= 2
        and missed == 0
        and average_interval is not None
        and 1.5 <= average_interval <= 2.5
        and max_wait <= MAX_WAIT
        and any(r["samples"] > 0 for r in records.values())
    )

    return {
        "client_id": client_id,
        "duration_s": round(elapsed, 2),
        "snapshots": len(records),
        "missed": missed,
        "average_interval_s": average_interval,
        "max_wait_s": max_wait,
        "total_samples": sum(
            r["samples"] for r in records.values()
        ),
        "error": error,
        "passed": passed,
        "records": records
    }

async def main(duration, clients, output):

    results = await asyncio.gather(
        *[
            monitor_client(i + 1, duration)
            for i in range(clients)
        ]
    )

    common_sequences = set.intersection(
        *[set(r["records"]) for r in results]
    )

    mismatches = 0

    for seq in common_sequences:

        fingerprints = {
            r["records"][seq]["fingerprint"]
            for r in results
        }

        if len(fingerprints) != 1:
            mismatches += 1

    passed = (
        all(r["passed"] for r in results)
        and bool(common_sequences)
        and mismatches == 0
    )

    for result in results:
        result.pop("records")

    report = {
        "requested_duration_s": duration,
        "clients": results,
        "common_snapshots": len(common_sequences),
        "mismatched_snapshots": mismatches,
        "passed": passed
    }

    print("\n--- STABILITY REPORT ---")

    print(json.dumps(report, indent=4))

    output.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    output.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8"
    )

    return passed


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--duration", type=int, default=300
    )

    parser.add_argument(
        "--clients", type=int, default=2
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=Path("results/streaming_stability.json")
    )

    args = parser.parse_args()

    if args.duration <= 0 or args.clients <= 0:
        parser.error("Duration and clients must be positive")

    passed = asyncio.run(
        main(
            args.duration,
            args.clients,
            args.output
        )
    )

    raise SystemExit(0 if passed else 1)