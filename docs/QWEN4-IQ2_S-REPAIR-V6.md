# Qwen4-35B-A3B GSQ-RCO IQ2_S: repair fixture v6 at 128K context

**Date:** 2026-12-07
**Status:** measured on one machine, one run per fixture

## Setup

| Item | Value |
|---|---|
| GPU / CPU / RAM | RX 7600 XT 16 GB gfx1102 / Ryzen 5 7600X / 31.1 GB |
| OS | Windows 11 |
| Engine | PolyStrata v0.2.20-poly.12, strata-poly 0.1.66 HIP prebuilt, ROCm 10.2.0 |
| Model | ISTA-DASLab Qwen4-35B-A3B GSQ-RCO IQ2_S + shared IQ4_NL n-gram table |
| Server | 127.0.0.1:8098, --max-context 131072 --kv q8_0 --kv-whole --ple-direct |
| Draft | 2-bit MTP draft head |
| Engine load | 66.6 s at 128K |
| Agent | Hermes, isolated profile, --yolo --reasoning none (thinking off) |
| Prompt | v6 runner prompt: fix bugs per README.md and examples/, do not touch tests/, include/ or examples/ |
| Cap | 1800 s per fixture |
| Scorers | each fixture's score_v6.py |

## Results

| Fixture | Visible | Hidden | Total | Perf | Elapsed | Prefill | Decode | Draft acc |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Python | 79/79 | 29/29 | 108/108 | 1 pass / 2 fail | 387.8 s | not captured | not captured | not captured |
| C++ | 35/35 | 29/29 | 64/64 | 0 / 2 | 929.8 s | 6,429 tok/s | 64.1 tok/s | 72.4% |
| JS | 35/39 | 7/34 | 42/73 | 4 / 0 | 95.3 s | 6,969 tok/s | 60.9 tok/s | 66.4% |
| Rust | 12/12 | 12/26 | 24/38 | 2 / 2 | TIMEOUT 1800 s | 5,663 tok/s | 64.6 tok/s | 71.5% |

No regressions, no modified, removed or added tests were recorded.

## Comparison with Qwen3.6-35B-A3B (v6 baselines, 96K context)

| Fixture | Qwen3.6 | IQ2_S at 128K |
|---|---:|---:|
| Python | 108/108, 876.7 s | 108/108, 387.8 s |
| C++ | 64/64, 1,340.8 s | 64/64, 929.8 s |
| JS | 42/73, 528.5 s | 42/73, 95.3 s |
| Rust | 27/38, 1,096 s | 24/38, timeout |

## The context effect

The same IQ2_S file was run earlier at a 32K server cap:

| Python run | Context | Result | Elapsed |
|---|---:|---:|---:|
| First | 32K | 27/79 visible, 0/29 hidden | TIMEOUT 1800 s |
| Second | 128K | 108/108 | 387.8 s |

The 32K cap, not the 2-bit quant, caused the first failure. Any comparison of long agentic runs at different context caps is not like for like.

## JS note

JS scored exactly the baseline numbers (35/39 visible, 7/34 hidden) with the same 27 hidden failures. The fixture is spec-free and its examples do not disambiguate the hidden behaviours, so this result says more about the fixture's ambiguity than about the model.

## Rust note

The Rust run hit the 1800 s cap with 12/26 hidden, versus the baseline's 15/26 in 1,096 s.

## Caveats

- One run per fixture.
- The Qwen3.6 baselines used a 96K context; this used 128K.
- Sampling was not pinned per request; the server config's Qwen thinking values were used, with thinking off at the client.
- poly.12 says its AMD HIP packages were not re-executed on physical AMD hardware for this release; gfx1102 is unvalidated for Qwen4.
