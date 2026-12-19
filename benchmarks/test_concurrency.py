
import time
import urllib.request

from concurrent.futures import ThreadPoolExecutor

BASE_URL = "http://127.0.0.1:8000"


def send_request(endpoint):
    with urllib.request.urlopen(
        BASE_URL + endpoint
    ) as response:
        return response.read()


def benchmark(endpoint, requests=20):
    start = time.perf_counter()

    with ThreadPoolExecutor(max_workers=requests) as executor:
        list(executor.map(
            send_request,
            [endpoint] * requests
        ))

    elapsed = time.perf_counter() - start

    print(f"Endpoint: {endpoint}")
    print(f"Requests: {requests}")
    print(f"Total time: {elapsed:.3f} seconds")
    print()


if __name__ == "__main__":
    benchmark("/slow-io")
    benchmark("/block")
    benchmark("/json-block")
    benchmark("/nested-io")
    benchmark("/nested-block")