# Swift (GSQ-RCO IQ2_S + UD PLE) on repair fixture v6 - low thinking vs base IQ2_S

**Date:** 2026-12-13
**Status:** measured on one machine; one run per fixture (Python and Rust complete; C++/JS running at time of writing)

## Setup

| Item | Value |
|---|---|
| GPU / CPU / RAM | RX 7600 XT 16 GB gfx1102 / Ryzen 5 7600X / 31.1 GB |
| OS | Windows 11 |
| Engine | PolyStrata keeper build (poly.13 7c055a769 + local patches), strata-poly 0.1.66 HIP |
| Model | ukisai Swift-Qwen4-35B-A3B GSQ-RCO IQ2_S shard 1 + Unsloth UD IQ2_S shard 2 as the PLE table (`--ple-gguf`, IQ4_NL, 160003584 rows, mmap) |
| Server | 127.0.0.1:8108, --max-context 196608 (Python/Rust runs; the IQ2_S baseline used 131072), --kv q8_0, --vram-pool, --expert-swaps 0, --no-graphs |
| Draft | MTP window 2, configuration threshold 0.35 (server default conf) |
| Agent | Hermes, isolated `swiftv6` profile, --yolo --reasoning low (thinking ON server config) |
| Prompt | v6 runner prompt, identical to the IQ2_S baseline runs |
| Cap | 1800 s per fixture |
| Scorers | each fixture's score_v6.py |

## Important protocol difference (read first)

The base IQ2_S runs this is compared against used `--reasoning none` with thinking off at the client (see QWEN4-IQ2_S-REPAIR-V6.md). Swift was run with `--reasoning low` on a thinking-ON server config, because Swift with `--reasoning none` looped without editing any file on Python v6 (two killed runs: 753 s and ~900 s, both pristine baseline scores; see Diagnosis). Elapsed-time and token comparisons therefore favour Swift slightly (it spends reasoning tokens the baseline was denied), while the completion comparison is the honest headline (Swift-low finishes Python and Rust; base also finishes Python, times out Rust).

## Results

| Fixture | Visible | Hidden | Total | Perf | Elapsed | Draft acc | Output |
|---|---|---|---|---|---|---|---|
| Python | 79/79 | 29/29 | 108/108 | 1 pass / 2 fail | 396.3 s | (segment) 78.6% overall | 21,495 generated tokens (15 calls, reasoning included) |
| Rust | 12/12 | 20/26 | 32/38 | 3 pass / 1 fail | 966.5 s | 79.6% (27,193/34,182) | 58,798 generated tokens (45 calls) |
| C++ | 35/35 | 29/29 | 64/64 | 0 pass / 2 fail | 459.1 s | 79.3% (26,978/34,004) | 56,990 generated tokens (54 calls) |
| JS | 35/39 | 8/34 | 43/73 | 4 pass / 0 fail | 229.9 s | 77.4% (3,713/4,798) | 8,342 generated tokens (15 calls) |

Base IQ2_S comparison (from QWEN4-IQ2_S-REPAIR-V6.md, 128K context): Python 108/108 in 387.8 s; Rust 24/38 with TIMEOUT at 1800 s (hidden 12/26); C++ 64/64 in 929.8 s; JS 42/73 in 95.3 s.

### Python (Swift low) detail

- Score: visible 79/79, hidden 29/29, total 108/108. Perf: perf_vis_small PASS, perf_vm_dispatch FAIL, perf_serialize FAIL (same 1/2 pattern as the IQ2_S run).
- No regressions, no test tampering (`tests_modified/removed/added: []`).
- Hermes (exit 0, uncapped): "All 82 checks pass ... zero failures" over 8 files in src/vm/.
- Throughput (server log segment, token-weighted): decode 62.6 tok/s (unweighted mean 62.0), prefill reads 924.8 tok/s (conversation-cache assisted). Draft acceptance 78.6% over the segment (includes the smoke request).
- Engine load (this boot): 61.6 s, 9,850/10,496 experts resident.

### Rust (Swift low) detail

- Score: visible 12/12, hidden 20/26, total 32/38. Failed hidden: h_add_vars, h_cmp_chain, h_empty_then, h_negative_index, h_nested_index, h_unary_chain. Perf: 3 pass / 1 fail (perf_disasm).
- No regressions, no test tampering.
- Hermes (exit 0, uncapped, 966.5 s): "All bugs fixed and verified... 32 of 34 examples match" (prog19 expected file is double-encoded mojibake; prog34 example source is invalid Rust, both fixture artifacts).
- Throughput (server log segment, token-weighted): decode 56.8 tok/s (unweighted 57.5), prefill reads 877.1 tok/s. Draft acceptance 79.6%.
- Against base IQ2_S on the same fixture: +8 hidden tests and a finish instead of the 1800 s timeout.

### C++ (Swift low) detail

- Score: visible 35/35, hidden 29/29, total 64/64. Perf gates both fail (perf_disasm median 87.8 ms, perf_vars median 175.4 ms); the base IQ2_S run also failed perf gates on C++ (0/2 in doc table).
- No regressions, no test tampering. Elapsed 459.1 s vs base IQ2_S 929.8 s (2.02x faster wall-clock).
- Throughput (server log segment, token-weighted): decode 57.1 tok/s, prefill reads 831.3 tok/s. Draft acceptance 79.3%.
- Hermes final: "All fixed and verified. 35/35 visible tests pass, all 27 prog files match, 10 API examples match."

### JS (Swift low) detail

- Score: visible 35/39 (example_prog25-28 fail), hidden 8/34, total 43/73. Perf gates all pass (4/4).
- Hermes stopped after three small src/ fixes (serialize O(n^2) rebuild, deserialize hex args, sumRange closed form) and declared done with prog25-28 (distinct) still failing, which it attributed to the fixture rather than fixing.
- Throughput (server log segment, token-weighted): decode 49.3 tok/s, prefill reads 630.1 tok/s. Draft acceptance 77.4%.
- Against base IQ2_S on the same fixture (42/73 in 95.3 s): +1 hidden test, ~2.4x slower wall-clock. The JS fixture is spec-ambiguous (see baseline doc); both models fail the distinct family.

## Diagnosis: the --reasoning none loops

Two killed runs with `--reasoning none` (hand-rolled wrapper, then the fixture runner) both looped without a single source edit (graded pristine: visible 27/79 = baseline, hidden 0/29):

- Run 1 (needs no detail): identical 95-token tool calls, drafts 81/84, prompt growing ~694 tokens/round.
- Run 2 (Hermes session DB evidence): strict A/B alternation for ~147 cycles (294 API calls):
  - A: `grep -rn "deep_key|_dedupe" src/vm/*.py; echo "---"; cat examples/prog13.disasm ...` (out=92, result 630 chars)
  - B: `sed -n '1,12p' src/vm/compiler.py; echo "---"; sed -n '37,45p' src/vm/opcodes.py; ...` (out=105, result 1,634 chars)
- Hermes' repeated-action detector did not fire (it catches consecutive repeats; A-B-A-B evades it - the v5 attempt1 run it did catch shows the detector exists).
- With `--reasoning low` the same fixture completes normally (above). Interpretation: Swift's low-thinking tuning plus zero reasoning budget makes it re-gather the same information instead of committing to edits; the base model plans through it at `none`.

## Caveats

- One run per fixture; sampling follows the server config (thinking values), client reasoning level as noted. Not pinned per request.
- The IQ2_S baseline used a 128K server cap with --kv-whole (expert cache reduced by KV reservation); Swift runs here used 196608 with --vram-pool. Resident experts differ (IQ2_S doc does not state count; Swift 9,850-10,301 depending on config).
- First Swift Rust grading returned 0/0 due to cargo missing from the shell PATH (compile:false even for baseline); re-graded with the toolchain on PATH - numbers above are the corrected grading.
- Throughput figures are token-weighted means over each run's server-log segment (includes the pre-run smoke request in the Python segment).
