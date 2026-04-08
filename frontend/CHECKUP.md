# Frontend Checkup — ResearchSynth AI

> Last updated: 2026-04-08 | React 19 + Vite + Tailwind CSS 4

---

## Build Status

```
Build tool:  Vite
Framework:   React 19
Styling:     Tailwind CSS 4 (CSS-first config)
Last build:  Clean — 784 modules transformed, 0 errors
```

---

## Component Map

```
src/
├── App.jsx               # Root — stage machine, SSE stream, theme toggle
├── index.css             # Design tokens (CSS vars), animations, prose styles
└── components/
    ├── Sidebar.jsx         # Session history, new research button
    ├── TopicInput.jsx      # Landing page — hero, input, suggestions, features
    ├── AgentStatus.jsx     # Live pipeline progress during "running" stage
    ├── ResultsDashboard.jsx # 7-tab results view
    └── ExplainPanel.jsx    # Right-panel explain mode (toggleable)
```

### App Stage Machine

```
"input"   → TopicInput
"running" → AgentStatus
"results" → ResultsDashboard
```

---

## Design System

### Fonts (Google Fonts, loaded in index.css)
- **Plus Jakarta Sans** — headings, labels, buttons (weights 300–800)
- **Inter** — body text, descriptions (weights 300–700)
- **JetBrains Mono** — code blocks, agent logs (weights 400–500)

### CSS Variables (Design Tokens)

Defined in `:root` (dark, default) and overridden in `[data-theme="light"]`.

| Token | Dark | Light |
|-------|------|-------|
| `--bg-base` | `#05090F` | `#F4F6FB` |
| `--bg-surface` | `#090F1A` | `#FFFFFF` |
| `--bg-raised` | `#0D1624` | `#F0F3FA` |
| `--accent` | `#5B8DF6` | `#3D6FE0` |
| `--text-primary` | `#EEF2FF` | `#0F172A` |
| `--text-secondary` | `#8899B5` | `#4A5568` |
| `--success` | `#10D9A0` | `#059669` |
| `--error` | `#FF5470` | `#DC2626` |

Full token list in [src/index.css](src/index.css).

### Animations
| Class | Effect |
|-------|--------|
| `animate-fade-up` | Slide + fade in on mount |
| `animate-pulse-slow` | Gentle opacity pulse |
| `animate-spin-slow` | Slow continuous rotation (loading spinners) |
| `animate-glow` | Glow pulse on header icon |
| `surface-transition` | `transition: background 0.2s, border-color 0.2s, color 0.2s` |

---

## Theme Toggle

- Location: top-right header
- Persistence: `localStorage` key `rsai-theme`
- Default: OS preference via `window.matchMedia("(prefers-color-scheme: dark)")`
- Implementation: iOS pill-style toggle in `App.jsx` `<ThemeToggle>` component
- Switching: sets `data-theme` attribute on `document.documentElement`

---

## ResultsDashboard Tabs

| Tab | ID | Data Key | Component |
|-----|----|----------|-----------|
| Papers | `papers` | `results.papers` | `PapersTab` |
| Literature | `summary` | `results.literature_review` | `MarkdownTab` |
| Gaps & Findings | `gaps` | `results.gaps / key_findings / contradictions` | `GapsTab` |
| Experiment | `experiment` | `results.experiment_plan` | `MarkdownTab` |
| Code | `code` | `results.generated_code` | `CodeTab` |
| Draft Paper | `draft` | `results.draft_paper` | `MarkdownTab` |
| Review | `review` | `results.review / review_score` | `ReviewTab` |

### Tab Component Details

**PapersTab** — Paper cards with title, authors, year, category, truncated abstract, PDF link button.

**MarkdownTab** — Renders markdown via `react-markdown` with `.prose-dark` styling from index.css.

**GapsTab** — Three color-coded sections: Gaps (red), Key Findings (green), Contradictions (yellow). Numbered items.

**CodeTab** — `react-syntax-highlighter` (Prism, oneDark theme), JetBrains Mono, line numbers, copy-to-clipboard button.

**ReviewTab** — Large score number, accept/revise pill badge, animated score bar, raw critic feedback in `<pre>`.

---

## Known Bugs Fixed

| Bug | Where | Fix |
|-----|-------|-----|
| Duplicate `style` prop on tab buttons | `ResultsDashboard.jsx:104` | Merged into single conditional style object |
| Duplicate `style` prop on suggestion chips | `TopicInput.jsx:225` | Merged into single style object |
| `@import url()` after `@import "tailwindcss"` | `index.css:1` | Moved Google Fonts import to top |
| Header hardcoded dark background | `App.jsx` | Replaced with `var(--header-bg)` token |

---

## SSE Streaming (App.jsx)

The frontend connects to `POST /api/research/stream` and processes SSE events:

| Event type | Action |
|------------|--------|
| `status` | Sets `activeAgent`, appends to `agentUpdates` with status `"running"` |
| `agent_done` | Updates that agent's status to `"done"` |
| `complete` | Sets `results`, transitions to `"results"` stage |
| `error` | Appends error message to `agentUpdates` |

Vite proxy in `vite.config.js` forwards `/api` → `http://127.0.0.1:8000`.

---

## Session History (Sidebar)

- Stored in React state (`useState`) — resets on page refresh (no localStorage persistence)
- Shows topic, timestamp, status indicator (running / complete / error)
- Click a completed session → loads results back into view
- Trash icon → removes from history list

---

## How to Run

```bash
cd frontend
npm install
npm run dev        # http://localhost:5173
npm run build      # Production build → dist/
npm run preview    # Preview production build
```

Backend must be running at port 8000 for API calls to work.
