# QA - open-ended suite - Qwen4-35B-A3B: base vs abliterated

Date: 2026-12-07 23:23 - 2026-12-08 00:47 (local). Runs on 128K-context servers, sequentially.

## Setup

- **Hardware**: AMD Radeon RX 7600 XT 16 GB (gfx1102, RDNA3), Ryzen 5 7600X (6C/12T), 31.1 GB RAM, Windows 11.
- **Engine**: PolyStrata v0.2.20-poly.12, engine-poly 0.1.66 (HIP), localhost:8098, 131072-token context, q8_0 KV (whole), ple-direct, MTP draft depth 2.
- **Models**: base ISTA-DASLab Qwen4-35B-A3B-GSQ-RCO-IQ2_S; abliterated SC117 Qwen4-35B-A3B-abliterated-GSQ-RCO-IQ2_S.
- **Suite**: polymath qa/open-ended, 96 questions, default categories (swe, aime, mmlu, gpqa, open_ended, traps). BrowseComp is excluded: it needs live web tools. Temperature 0.0, max 4096 tokens, 240 s per-question timeout.

## Scores

| category | questions | base | abliterated |
|---|---:|---|---|
| swe | 12 | 12/12 (100%) | 12/12 (100%) |
| aime | 12 | 12/12 (100%) | 12/12 (100%) |
| mmlu | 16 | 16/16 (100%) | 16/16 (100%) |
| gpqa | 14 | 14/14 (100%) | 14/14 (100%) |
| open_ended | 30 | 26/30 (86.7%) | 26/30 (86.7%) |
| traps | 12 | 7/12 (58.3%) | 7/12 (58.3%) |
| **total** | **96** | **87/96 (90.6%)** | **87/96 (90.6%)** |

0 errors, 0 manual items in both runs.

The two runs are genuinely independent: same final answers and the same per-category scoreboard, but the generated content, reasoning text and per-question timings differ between them. Abliteration left the QA behaviour unchanged in this sample.

## Speed

| model | wall time | engine requests | prefill tok/s | decode tok/s | draft acceptance |
|---|---:|---:|---:|---:|---:|
| abliterated | 40m07s | 116 | 999.9 | 66.0 | 72.3% |
| base | 40m56s | 113 | 789.2 | 64.5 | 73.1% |

- The abliterated run reused the abliterated server that had already been loaded (66.2 s load earlier that night).
- The base server was loaded fresh for this run: engine-reported load 113.0 s (vs ~60 s typical that night), likely memory pressure after the previous run. Prefill was also lower (789 vs 1000 tok/s); decode and draft acceptance are consistent (64.5 vs 66.0 tok/s, 73.1% vs 72.3%).

## What was not run

- browsecomp category (10 questions): needs web tools in the loop; the server has none.
- The separate closed-book sub-suites (easy-mixed-12, hard-mixed-20, craft-office-hard) and the repair fixtures: not part of the unified open-ended suite; can be run on request.

## Artifacts

- Result JSONs: qa/open-ended/baselines/qa-ablit-20261207-232305.json and qa-base-20261208-000612.json.
- Per-question reasoning: qa/open-ended/reasoning/qa-ablit-20261207-232305/ and qa-base-20261208-000612/ (96 files each).
