# Qwen4-35B-A3B GSQ-RCO IQ2_S: long-context scaling on a 16 GB RDNA3 card

**Date:** 2026-12-07
**Status:** measured on one machine, single runs per point

## Setup

| Item | Value |
|---|---|
| GPU | AMD Radeon RX 7600 XT, 16 GB, gfx1102 / RDNA3 |
| CPU / RAM | AMD Ryzen 5 7600X (6C/12T) / 31.1 GB |
| OS | Windows 11 |
| Engine | PolyStrata v0.2.20-poly.12, strata-poly 0.1.66, Windows RDNA3 HIP prebuilt, ROCm 10.2.0 |
| Model | ISTA-DASLab Qwen4-35B-A3B GSQ-RCO IQ2_S (12.47 GB) + shared IQ4_NL n-gram table as shard 2 |
| Engine flags | --kv q8_0 --kv-whole --ple-direct --conversation-cache-mib auto |
| Draft | 2-bit MTP draft head (STRATA_QWEN4_DRAFT_HEAD2=1) |
| Sampling | temperature 1.0, top_p 0.95, top_k 20, thinking high |
| Server | 127.0.0.1:8098 |

The n-gram table is read from disk (--ple-direct); it is not held in RAM.

## Results

Each row is one request with a single long prompt and 16 generated tokens.

| Server context | Engine startup | Prompt total | New tokens read | Prefill (new) | Decode | Draft acc | Engine private RAM |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 131,072 | 66.6 s | 133,024 | 133,024 | 805.3 tok/s | 49.2 tok/s | 70% | ~4.8 GB |
| 262,144 | 60.5 s | 237,524 | 131,028 | 531.9 tok/s | 41.0 tok/s | 71% | 6.78 GB |
| 524,288 | 38.4 s | 464,689 | 464,689 | 411.6 tok/s | 31.5 tok/s | 45.5% | 6.38 GB |

Notes:

- The API's timings report prompt_n for the tokens read in that request, not the whole prompt when the conversation cache reuses a prefix. The engine log line for the 256K point says: prompt 237524 tokens = 106496 reused + 131028 read in 246361 ms (531.9 tok/s), 16 generated in 390 ms (41.0 tok/s).
- The 512K point had no reuse: prompt 464689 tokens = 0 reused + 464689 read in 1128903 ms (411.6 tok/s), 16 generated in 508 ms (31.5 tok/s).
- At 512K context the engine log shows VRAM pressure: dxgi=14194/14782 MiB, cuda_free=117 MiB, arena=4231 MiB. Most experts are handed off from RAM at that point, which explains part of the decode drop.

## Observations

1. A 464K-token prompt runs on a 16 GB card with 31 GB of RAM. Prefill falls from ~805 tok/s at 128K to ~412 tok/s at 464K, roughly halving.
2. Decode falls from 49.2 to 31.5 tok/s over the same range.
3. Draft acceptance stays around 70% up to 256K and falls to 45% at 464K.
4. RAM stays modest (4.8 to 6.8 GB private) because the experts are in VRAM and the n-gram table stays on disk.

## Caveats

- One run per point, no medians.
- Prompts are synthetic repeated text, not real documents.
- Sampling was not pinned at the request level in every run.
- The 512K point was at the edge of VRAM; a different reserve or context would shift it.
- gfx1102 is listed by PolyStrata as unvalidated for Qwen4.
