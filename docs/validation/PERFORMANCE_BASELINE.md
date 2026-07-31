# PERFORMANCE_BASELINE.md

**Mission:** EC-VALIDATION-01  
**Sources:** `certification_raw.json`, `group_b_live.json`, `docs/ec001a5/PROVIDER_BENCHMARKS.md`

## Mock control-plane baseline (this cert)

| Metric | Value |
|--------|------:|
| Group A avg Job latency | ~0.031 s |
| Group E avg Job latency (n=20) | ~0.034 s |
| Group E min / max | ~0.027 / ~0.042 s |
| Group E wall (20 Jobs) | ~0.93 s |
| Success rate (A+C+D+E executed) | 100% |
| Cleanup success (E) | 20/20 |
| tracemalloc top-20 positive diff | ~176 KiB (**estimate**, not RSS) |

## Live provider baseline (this cert)

| Metric | Value |
|--------|------:|
| Crew A end-to-end Job | **32.49 s** |
| Provider-bound vs runtime | Runtime mock overhead ≪ provider time |
| Validation | passed (Boss Check included in wall) |

## Historical OpenCode role latency (EC-001A.5, estimate reference)

| Crew | Role trials | Avg latency (s) |
|------|------------:|----------------:|
| opencode | 8 | ~9.5 |
| opencode-alt | 8 | ~9.2 |

Full Job ≈ sequential Foreman + 3 Meks → tens of seconds (matches live ~32 s).

## Metrics unavailable / labeled estimates

| Metric | Status |
|--------|--------|
| Exact token accounting | **Estimate** via UTF-8 byte proxy meters |
| Process RSS | Not measured (no extra deps); tracemalloc only |
| Validation-only latency split | Not separately timed; included in Job wall |
| Provider vs runtime overhead split (live) | **Estimate:** runtime ≪ 1 s; remainder provider |

## Timeout count (this cert)

| Source | Count |
|--------|------:|
| Live Crew A | 0 |
| Injected time-budget case | 1 (expected fail-closed) |
