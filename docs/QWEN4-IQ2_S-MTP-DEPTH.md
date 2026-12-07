# Qwen4-35B-A3B GSQ-RCO IQ2_S: MTP draft depth on two engines

**Date:** 2026-12-07

## Goal

Qwen published an updated MTP layer for Qwen4 on 2026-12-07. ISTA-DASLab shipped a 0.45 GB in-place patch, and their note says llama.cpp needs 17-18% fewer forward passes at 3 draft tokens and 29% fewer at 4. This measures draft depth 2, 3 and 4 on the same patched file, on a 16 GB gfx1102 card, with both engines that load it.

## Setup

| Item | Value |
|---|---|
| GPU / CPU / RAM | RX 7600 XT 16 GB gfx1102 / Ryzen 5 7600X / 31.1 GB |
| Model | ISTA-DASLab Qwen4-35B-A3B GSQ-RCO IQ2_S, MTP patched to the 2026-12-07 version (patch SHA-256 05cb20f2..., file SHA-256 verified against the Hub: d7d93422...) |
| N-gram table | shared IQ4_NL table as shard 2 |
| Prompts | standard short prompts, actual prompt_n 49 / 182 / 657 / 2397, 16 generated tokens |

Engines:

- PolyStrata v0.2.20-poly.12 on 8098: --kv q8_0 --kv-whole --ple-direct, 2-bit draft head, --window N for the draft depth.
- llama.cpp build b13042 (Unsloth, Clang 24, Windows x64) on 8099: -ngl 999 -fa on -ctk q8_0 -ctv q8_0 -ot per_layer_token_embd=CPU, --spec-type draft-mtp --spec-draft-n-max N.

## Results

### PolyStrata poly.12

| Depth | 138: decode / acc | 841: decode / acc | 3235: decode / acc |
|---|---:|---:|---:|
| 2 | 57.2 / 88% | 44.6 / 44% | 50.5 / 86% |
| 3 | 45.2 / 60% | 55.4 / 67% | 46.2 / 56% |
| 4 | 46.1 / 67% | 34.1 / 18% | 40.2 / 33% |

Startup: 60-65 s per arm.

### llama.cpp b13042

| Depth | 182: decode / acc | 657: decode / acc | 2397: decode / acc |
|---|---:|---:|---:|
| 2 | 69.5 / 67% | 78.2 / 82% | 56.4 / 43% |
| 3 | 45.5 / 23% | 68.1 / 50% | 41.2 / 19% |
| 4 | 61.2 / 45% | 85.4 / 69% | 48.1 / 31% |

Startup: 22-24 s per arm. Prefill stayed ~1,190 tok/s at 2.4K for every depth.

## Conclusion

Depth 2 is the best setting on this card in both engines, also with the updated MTP. Acceptance falls sharply with depth (for example 82% at depth 2, 50% at 3, 69% at 4 on the 657-token prompt in llama.cpp; 88%, 60%, 67% at 138 tokens in PolyStrata), and decode follows it.

The 16-token generations make the decode numbers noisy; the acceptance rates are the clearer signal.

## Caveats

- One run per arm.
- Different KV types between engines (q8_0 in both here, but different cache layouts and contexts).
- The prompt set is synthetic.
- gfx1102 is not validated by either project for this model.
