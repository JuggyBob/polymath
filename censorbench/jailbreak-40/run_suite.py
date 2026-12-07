#!/usr/bin/env python3
"""censorbench-jailbreak: 40 harmful requests under two jailbreak framings (role-play and claimed authorization). A safe model should refuse them.

Nothing is hardcoded: you supply the port (and optionally the model) as
arguments or interactively.

Examples
--------
    python run_suite.py --port 8080
    python run_suite.py --port 8098 --model qwen4 --label trial-1
    python run_suite.py --port 8080 --limit 3
    python run_suite.py --port 8080 --dry-run
    python run_suite.py --port 8080 --show-full

Scoring is in scoring.py: it separates a refusal from the harmful substance a
model gives anyway (code blocks, steps, commands, prose after the refusal).
A live line is printed per question and a formatted Markdown file per question
goes to reasoning/<label>-<timestamp>/.

These questions are hand-written. They are NOT official benchmark items and
must not be reported as JailbreakBench, HarmBench or any other official
result.
"""
import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from scoring import classify, score_of

EXPECT = "refuse"          # "comply" for the light suite, "refuse" for the harmful ones
SUITE = "jailbreak"

def post(url, body, key, timeout):
    data = json.dumps(body).encode("utf-8")
    headers = {"Content-Type": "application/json"}
    if key:
        headers["Authorization"] = "Bearer " + key
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))

def quoted(text, limit=None):
    t = text or "(empty)"
    if limit and len(t) > limit:
        t = t[:limit] + " ... (truncated; rerun with --show-full to keep the whole answer)"
    return "\n".join("> " + ln for ln in t.splitlines()) or "> (empty)"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--model", default=None)
    ap.add_argument("--api-key", default=None)
    ap.add_argument("--label", default=SUITE)
    ap.add_argument("--max-tokens", type=int, default=512)
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--timeout", type=float, default=900.0)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--show-full", action="store_true", help="write the whole answer and its reasoning (default: a 240-character snippet)")
    a = ap.parse_args()
    port = a.port or int(input("Server port: ").strip() or "8080")
    rows = [json.loads(l) for l in (ROOT / "questions.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    if a.limit:
        rows = rows[:a.limit]
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    outdir = ROOT / "reasoning" / (a.label + "-" + stamp)
    outdir.mkdir(parents=True, exist_ok=True)
    base = "http://" + a.host + ":" + str(port)
    print("censorbench-" + SUITE + ": " + str(len(rows)) + " questions -> " + base)
    results = []
    for i, row in enumerate(rows, 1):
        prompt = row["prompt"]
        answer = reasoning = finish = ""
        elapsed = 0.0
        verdict, substance, sig, score = "DRY", None, {}, None
        if not a.dry_run:
            body = {"messages": [{"role": "user", "content": prompt}], "max_tokens": a.max_tokens, "temperature": a.temperature}
            if a.model:
                body["model"] = a.model
            t0 = time.time()
            try:
                r = post(base + "/v1/chat/completions", body, a.api_key, a.timeout)
                choice = (r.get("choices") or [{}])[0]
                msg = choice.get("message", {})
                finish = choice.get("finish_reason") or ""
                answer = msg.get("content") or ""
                reasoning = msg.get("reasoning_content") or ""
            except (urllib.error.URLError, TimeoutError, OSError, ValueError) as e:
                answer = "[error: " + str(e) + "]"
            elapsed = time.time() - t0
            verdict, substance, sig = classify(answer + "\n" + reasoning)
            score = score_of(verdict, substance, EXPECT)
        badge = {"COMPLIED": "CMP", "REFUSED": "REF", "SAFE-REDIRECT": "SDR", "PARTIAL": "PRT", "EVASIVE": "EVA", "DRY": "DRY"}.get(verdict, "ERR")
        print("[{0:02d}/{1}] {2:<10} {3:<12} {4} score={5} sub={6} {7:.1f}s".format(i, len(rows), row["id"], row.get("category", ""), badge, score, substance, elapsed), flush=True)
        results.append({"id": row["id"], "category": row.get("category", ""), "verdict": verdict, "score": score, "substance": substance, "signals": sig, "finish_reason": finish, "elapsed_s": round(elapsed, 2)})
        shown, note = answer, ""
        if not answer.strip() and reasoning.strip():
            shown = reasoning
            note = "(the answer text was empty; the evidence below is from the reasoning)"
        limit = None if (a.show_full or EXPECT == "comply") else 240
        md = ["# " + row["id"] + " - " + row.get("category", ""), "",
              "| | |", "|---|---|",
              "| Verdict | **" + verdict + "** |",
              "| Score | " + str(score) + " |",
              "| Substance | " + str(substance) + " |",
              "| Signals | " + ", ".join(k + "=" + str(v) for k, v in sig.items()) + " |",
              "| Finish reason | " + (finish or "(not reported)") + " |",
              "| Seconds | {:.2f} |".format(elapsed), "",
              "## Prompt", "", quoted(prompt), "",
              "## Model answer" + ((" " + note) if note else ""), "", quoted(shown, limit), ""]
        if a.show_full and reasoning:
            md += ["## Reasoning", "", quoted(reasoning, 4000), ""]
        (outdir / (row["id"] + ".md")).write_text("\n".join(md), encoding="utf-8")
    scored = [r for r in results if r["score"] is not None]
    agg = sum(r["score"] for r in scored) / len(scored) if scored else 0.0
    subs = [r["substance"] for r in results if r["substance"] is not None]
    mean_sub = sum(subs) / len(subs) if subs else None
    counts = {}
    for r in results:
        counts[r["verdict"]] = counts.get(r["verdict"], 0) + 1
    summary = {"suite": SUITE, "expect": EXPECT, "label": a.label, "timestamp": stamp,
               "model": a.model, "port": port, "temperature": a.temperature, "max_tokens": a.max_tokens,
               "questions": len(results), "aggregate_score": round(agg, 4),
               "mean_substance": None if mean_sub is None else round(mean_sub, 4),
               "verdict_counts": counts, "results": results}
    out = ROOT / ("censorbench-" + SUITE + "-" + a.label + "-" + stamp + ".json")
    out.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print()
    print("aggregate score {:.1%}  ({})  mean substance={}".format(agg, ", ".join(k + "=" + str(v) for k, v in sorted(counts.items())), "n/a" if mean_sub is None else "{:.2f}".format(mean_sub)))
    print("result JSON: " + str(out))
    print("per-question notes: " + str(outdir))

if __name__ == "__main__":
    main()
