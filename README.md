# vyshnavi
# Chaos endpoints (target app)

Endpoints used to give the profiler something to measure:

- `/leak?mb=1` adds memory that is never freed (memory leak)
- `/cpu?seconds=2` burns CPU for a few seconds
- `/threads?n=4&seconds=2` runs CPU work in several threads (GIL demo)

## Run

```bash
pip install -r requirements.txt
uvicorn test_app:app --port 8000
```

## Load

In a second terminal:

```bash
locust -f locustfile.py --headless -u 5 -r 1 -t 5m
```
