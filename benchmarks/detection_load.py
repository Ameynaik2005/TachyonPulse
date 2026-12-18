
import argparse
import time
import urllib.request

from concurrent.futures import ThreadPoolExecutor

BASE_URL = "http://127.0.0.1:8000"


def send_requests(endpoint, duration):
    deadline = time.monotonic() + duration
    count = 0

    while time.monotonic() < deadline:
        with urllib.request.urlopen(
            BASE_URL + endpoint,
            timeout=10
        ) as response:
            response.read()

        count += 1

    return count


def generate_load(endpoint, duration=30, workers=4):
    endpoint = "/" + endpoint.lstrip("/")
    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = [
            executor.submit(
                send_requests,
                endpoint,
                duration
            )
            for _ in range(workers)
        ]

        total = sum(f.result() for f in futures)

    print(f"Endpoint: {endpoint}")
    print(f"Completed requests: {total}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--endpoint",
        default="/block"
    )

    parser.add_argument(
        "--duration",
        type=int,
        default=30
    )

    parser.add_argument(
        "--workers",
        type=int,
        default=4
    )

    args = parser.parse_args()

    generate_load(
        args.endpoint,
        args.duration,
        args.workers
    )
