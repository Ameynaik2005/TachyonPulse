## Overhead audit (3 rounds per mode, 20 users, 60s)

| Metric | Baseline | Profiled | Change |
|---|---:|---:|---:|
| Throughput (req/s) | 6.21 | 7.33 | +17.92% |
| Average latency (ms) | 2127.94 | 1599.91 | -24.81% |
| Latency p50 (ms) | 2033.33 | 1500.00 | -26.23% |
| Latency p99 (ms) | 7466.67 | 5200.00 | -30.36% |

Throughput degradation: **0.00%** (limit 2.0%) -> **PASS**

Total failed requests across all rounds: **0**
