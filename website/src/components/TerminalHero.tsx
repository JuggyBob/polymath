// Static typed panel: all lines render immediately (SSR-friendly, no timers),
// so the README command sequence is readable without animation and with
// prefers-reduced-motion. The blinking cursor is CSS-only and is disabled
// under reduced motion in global.css.
const LINES: { text: string; kind: 'cmd' | 'ok' | 'meta' }[] = [
  { text: 'llama-server -m model.gguf -c 32768 --port 8080', kind: 'cmd' },
  { text: 'OpenAI-compatible endpoint listening on :8080', kind: 'meta' },
  { text: 'cd qa/open-ended', kind: 'cmd' },
  { text: 'python run_suite.py --port 8080 --label trial-1', kind: 'cmd' },
  { text: 'progress · running score · final score table', kind: 'ok' },
  { text: 'writes result JSON + one Markdown file per question', kind: 'meta' },
  { text: 'cd qa/closed-book/easy-mixed-12', kind: 'cmd' },
  { text: 'python run_closed_book.py --port 8080', kind: 'cmd' },
  { text: 'NOT RUN means not attempted — it is not a zero', kind: 'meta' },
];

export default function TerminalHero() {
  return (
    <div className="glass rounded-2xl overflow-hidden shadow-[0_40px_120px_-30px_rgba(245,158,11,0.35)]">
      <div className="flex items-center gap-2 px-4 py-3 border-b border-white/5 bg-white/[0.03]" role="img" aria-label="Terminal window showing the Polymath quick-start commands">
        <span className="h-3 w-3 shrink-0 rounded-full bg-[#ff5f57]" />
        <span className="h-3 w-3 shrink-0 rounded-full bg-[#febc2e]" />
        <span className="h-3 w-3 shrink-0 rounded-full bg-[#28c840]" />
        <span className="ml-3 font-mono text-xs text-fog truncate">polymath — local harness · terminal</span>
      </div>
      <div className="p-4 sm:p-6 font-mono text-[12px] sm:text-[13px] leading-6 sm:leading-7 overflow-x-auto" aria-hidden="true">
        {LINES.map((l, i) => (
          <div key={i} className={(l.kind === 'cmd' ? 'text-cream' : l.kind === 'ok' ? 'text-app-ink' : 'text-fog') + ' whitespace-nowrap'}>
            {l.kind === 'cmd' ? <span className="text-app">$ </span> : <span className="opacity-60">→ </span>}
            {l.text}
          </div>
        ))}
        <div className="text-cream whitespace-nowrap"><span className="text-app">$ </span><span className="cursor-blink text-app">▍</span></div>
      </div>
      <p className="sr-only">Commands from the README quick start: start a local OpenAI-compatible server with llama-server on port 8080, run a QA suite with python run_suite.py --port 8080 --label trial-1, or a closed-book suite with python run_closed_book.py --port 8080. Each run prints progress and a final score table and writes a result JSON plus one Markdown file per question.</p>
    </div>
  );
}
