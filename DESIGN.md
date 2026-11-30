# PaperBase Design System (`DESIGN.md`)

> Single Source of Truth for the visual language, layout grammar, and interaction contract of **Speech LLM & Speech Translation PaperBase**.

## 1. Design Philosophy

- **Positioning**: A calm, high-density academic reading and discovery workspace for a Speech LLM & Speech Translation research lab.
- **Aesthetic Benchmark**: Combines the editorial reading calm of **Anthropic Research / Readwise Reader** with the keyboard-first utility of **alphaXiv / Linear**.
- **Core Principle — Tonal Depth over Borders**: Establish visual hierarchy through **whitespace, typographic scale, and subtle tonal surface shifts** — never by drawing boxes around every element.

---

## 2. Hard Anti-Patterns (Strict Red Lines)

Every implementation and review must reject:

1. **No Wireframe Aesthetic (禁止线框设计)**
   - Never wrap inputs, filters, list rows, metadata blocks, or sections in visible `1px solid` outlines.
   - Never use dashed borders, grid-of-boxes layouts, or heavy table frames.
2. **No Cards-Inside-Cards (禁止卡片套卡片)**
   - Maximum surface elevation nesting is **1 level**: `Canvas → Reading Sheet`.
   - Inside the reading sheet, **never** place a bordered, shadowed, or rounded card inside another card. Separate internal sections with whitespace, headings, and at most a single hairline divider or one borderless left-accented callout strip.
3. **No Marketing Slop**
   - No decorative hero gradients, glassmorphism, rainbow neon tags, or distracting scroll animations.
4. **Zero External Runtime Dependencies**
   - No CDN fonts or external JS frameworks; the site must render identically and instantaneously both on GitHub Pages and offline on Mac (`.preview/index.html`).

---

## 3. Color & Surface Tokens

All colors are defined as CSS custom properties in `web/assets/style.css`. Default is **Warm Editorial Light**; users can toggle **Warm Charcoal Dark** (persisted in `localStorage`, respecting `prefers-color-scheme`).

### Light Theme (Default)
| Token | Value | Role |
| --- | --- | --- |
| `--bg-canvas` | `#F7F6F2` | Page background (warm alabaster, low glare for long reading) |
| `--bg-surface` | `#FFFFFF` | Right-hand reading sheet (separated by tonal shift, no border) |
| `--bg-subtle` | `#EFECE5` | Borderless search bar, inactive chip fill, hover wash |
| `--bg-accent-soft` | `#EAF0F8` | Active list item wash, active chip fill, TL;DR callout tint |
| `--ink-primary` | `#181817` | Body prose & primary titles |
| `--ink-secondary` | `#57554E` | Authors, metadata, secondary labels |
| `--ink-muted` | `#858278` | Paper IDs, counts, keyboard hints |
| `--accent` | `#1E3A5F` | Academic navy for active states, links, section markers |
| `--accent-hover` | `#142947` | Hover state for primary links |
| `--divider` | `rgba(24, 24, 23, 0.08)` | Hairline horizontal separators only |
| `--mark-bg` | `#FBE8A6` | Search term highlight |

### Dark Theme
| Token | Value | Role |
| --- | --- | --- |
| `--bg-canvas` | `#141413` | Warm charcoal canvas (never pure `#000`) |
| `--bg-surface` | `#1C1B19` | Reading sheet surface |
| `--bg-subtle` | `#262522` | Borderless input / hover / pill fill |
| `--bg-accent-soft` | `rgba(137, 180, 232, 0.14)` | Active selection & TL;DR callout tint |
| `--ink-primary` | `#ECEAE4` | Primary text |
| `--ink-secondary` | `#A6A298` | Secondary metadata |
| `--ink-muted` | `#747169` | Muted labels & hints |
| `--accent` | `#89B4E8` | Calm ice-blue accent |
| `--accent-hover` | `#A8C9F0` | Accent hover |
| `--divider` | `rgba(236, 234, 228, 0.09)` | Hairline dividers |
| `--mark-bg` | `rgba(245, 208, 97, 0.28)` | Search highlight |

---

## 4. Typography & Measure

- **Paper Titles & Wordmark (Editorial Serif)**:
  `Charter, "Bitstream Charter", "Source Han Serif SC", "Songti SC", "Noto Serif CJK SC", Georgia, serif`
- **UI & Long-Form Body (Crisp Sans)**:
  `"Inter", -apple-system, BlinkMacSystemFont, "PingFang SC", "Segoe UI", "Microsoft YaHei", sans-serif`
- **IDs, Years, Metrics, Shortcuts (Monospace / Tabular)**:
  `"JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, monospace` (`font-variant-numeric: tabular-nums`)
- **Reading Comfort**:
  - Body text: `15.5px` / line-height `1.78`, max measure `68ch`.
  - Section headings (`h3`): `1rem`, semibold, `--accent`, `28px` top spacing above each section.
  - Bullet lists inside review sections: clean disc markers, `6px` vertical gap between items, bold lead-in phrases supported (`**...**`).

---

## 5. Layout & Component Grammar

### 5.1 Top Header (Single Quiet Bar)
- Left: Wordmark (`PaperBase`) + primary view switcher (`全部文献` with count, `缅甸语专题` with count).
- Right: Dark/Light theme toggle.
- Footer: Quiet links to `逐篇总览`, `CSV`, `关于` or local `研究手记`, and GitHub.
- Bottom separation: One hairline `--divider`. Zero background banner or heavy hero block.

### 5.2 Compact Filter Strip (No Boxed Form Controls)
- Both views share the same filter strip and workspace. Burmese evidence appears within the paper reader in `缅甸语专题`.
- **Row 1**: Borderless soft-filled search bar (`--bg-subtle`, radius `8px`, placeholder with `/` shortcut hint) + inline borderless dropdowns (年份, 优先级, 排序) + `仅看开源代码` toggle chip + live match counter & `清除` link.
- **Row 2**: Horizontal **topic chips** (`全部专题` + 9 topics with counts). Chips are borderless tonal pills (`--bg-subtle` inactive → `--bg-accent-soft` + `--accent` text active).

### 5.3 Split Reading Workspace (`minmax(340px, 0.42fr)` + `minmax(0, 0.58fr)`)
- **Left Column — Editorial Paper Stream**:
  - Continuous vertical list directly on `--bg-canvas` (NOT inside a box).
  - Items separated solely by a hairline bottom `--divider`.
  - Active row: soft rounded wash (`--bg-accent-soft`, radius `8px`) with zero border.
  - Each row displays:
    1. Top micro-meta: `R21` (mono) · `2025` · `Technical Report` · `核心` · `Code` (subtle text label if `project_url` exists).
    2. Paper title (serif, semibold, 2-line clean wrap).
    3. 1-line TL;DR preview (`--ink-secondary`, 2-line clamp) when present.
    4. Topic label (`--ink-muted`).
- **Right Column — Sticky Reading Sheet**:
  - One clean `--bg-surface` container (`border-radius: 12px`, `padding: 32px 36px`, ultra-subtle ambient shadow, **no visible border**, **no nested cards inside**).
  - Internal flow (top to bottom):
    1. **Header**: Paper ID + Year + Venue + Topic + Priority (inline text meta, no boxed tags) → Serif Title → Full Author List (`--ink-secondary`).
    2. **Action Row**: Flat text/icon actions (`原文 ↗`, `代码 ↗`, offline `本地 PDF ↗`, `复制 BibTeX`, `复制链接`) separated by hairline bottom `--divider`.
    3. **TL;DR Callout** (when present): Borderless `--bg-accent-soft` strip with `3px solid var(--accent)` left bar and `12px 16px` padding.
    4. **Structured Specs** (when present, e.g., 模型/底座, 数据集, 关键词): Clean inline definition list (`dt` muted, `dd` primary) separated by a hairline bottom `--divider`. No boxes.
    5. **Burmese Evidence Note**: Rendered **only** when viewing `#burmese` and the paper has genuine Burmese evidence.
    6. **Deep Review Chapters**: Multi-paragraph prose + bullet lists rendered safely from structured Markdown (`研究问题与动机`, `核心方法与架构`, `实验设计与主要结论`, `局限性与适用边界`, `研究启发`).
- **Mobile (`<= 860px`)**: Single-column stream; tapping a paper opens a clean full-width reading view with a `← 返回列表` header bar.

---

## 6. Interaction Contract

- **Deep Linking**:
  - `#R21` opens paper `R21` in the main catalog.
  - `#burmese` switches to the Burmese specialty view; `#burmese/R62` opens `R62` within it.
  - Clicking `复制链接` copies the exact shareable URL.
- **Keyboard Shortcuts** (when focus is not inside an `<input>`):
  - `/` — focus search input
  - `j` / `ArrowDown` — select next paper
  - `k` / `ArrowUp` — select previous paper
  - `Escape` — clear search / blur input
- **One-Click BibTeX**: Synthesizes clean `@inproceedings` / `@article` / `@misc` entry from `papers.json` fields (with `eprint` when `arxiv_id` is present) and shows inline `已复制` confirmation.
- **Search Highlighting**: Safe DOM `<mark>` highlighting of matched query terms in titles and reading chapters without ever using `innerHTML` on untrusted text.
