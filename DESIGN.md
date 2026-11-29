# Design System: dev-context

## 1. Visual Theme & Atmosphere

**dev-context** is a local-first development context layer and stdio MCP server for coding agents. Its visual identity combines architectural dark-first developer infrastructure (inspired by precision code-editor editorial layouts) with its concentric radar mark (`assets/logo.svg`). Thin `1px` hairline borders and subtle alternating section surfaces replace heavy shadows.

- **Mood**: Architectural precision, crisp near-black ink, thin structural lines, zero decorative noise.
- **Density**: 6 / 10 ("Daily App Balanced" with consistent monospace for technical elements, line-numbered code frames, and SVG data visualizations).
- **Variance**: 7 / 10 ("Offset Asymmetric" — 5/7 hero split with vertical selector rail + framed line-numbered code window, visual sequence diagrams, interactive IDE-style MCP explorer, and SVG benchmark charts).
- **Motion**: 6 / 10 ("Fluid CSS & spring physics" — animated SVG handoff sequences, concurrent lock flow simulation, chart scale transitions, and `prefers-reduced-motion` safety).

## 2. Color Palette & Roles

Strict single-temperature Zinc neutral base with subtle alternating section backgrounds and one restrained blue accent calibrated to `assets/logo.svg` below 80% saturation. Pure black (`#000000`), excessive drop shadows, and neon/purple gradients are forbidden.

### Dark Theme (Default, `data-theme="dark"`)

- **Near-Black Canvas** (`#0C0C0E`) — Primary page canvas (never `#000000`).
- **Subtle Section Surface** (`#111216`) — Alternating section background for quiet rhythm without heavy borders.
- **Elevated Panel** (`#15161B`) — Code windows, explorer panes, and chart surfaces.
- **Subtle Well** (`#1C1E24`) — Tab tracks, inline chips, and header strips.
- **Primary Ink** (`#F4F4F6`) — High-contrast headings and active labels.
- **Secondary Slate** (`#A1A5B0`) — Supporting copy and descriptions.
- **Muted Steel** (`#717582`) — Line numbers, axis ticks, and inactive rail items.
- **Hairline Border** (`#24262E`) — Thin `1px` structural borders replacing shadows.
- **Signal Blue** (`#5B93E8`, HSL `216 75% 63%`) — Calibrated radar-logo blue accent (<80% saturation) with wash `rgba(91, 147, 232, 0.12)`.

### Light Theme (`data-theme="light"`)

- **Canvas Paper** (`#FAFAFB`) — Primary daylight canvas.
- **Subtle Section Surface** (`#F3F4F7`) — Alternating section background tint.
- **Pure Surface** (`#FFFFFF`) — Elevated interactive panes and chart frames.
- **Near-Black Ink** (`#14161A`) — Primary display and body text (never `#000000`).
- **Secondary Slate** (`#525661`) — Supporting prose.
- **Muted Steel** (`#717582`) — Metadata, line numbers, and axis labels.
- **Hairline Border** (`#E2E4EA`) — Thin `1px` structural dividers.
- **Signal Blue** (`#2563B8`, HSL `215 67% 44%`) — Single restrained brand accent matching `assets/logo.svg`.

## 3. Typography Rules

- **Display**: `Geist` (`'Geist', -apple-system, BlinkMacSystemFont, sans-serif`) — Tight tracking (`-0.035em` on H1, `-0.025em` on H2), weights 500–600, fluid scale via `clamp()`.
- **Body**: `Geist` — Relaxed line-height (`1.6`), constrained to `65ch` max-width for all prose blocks, minimum `16px` (`1rem`) body and `14px` UI metadata.
- **Mono**: `Geist Mono` (`'Geist Mono', ui-monospace, SFMono-Regular, Menlo, monospace`) — CLI invocations, file paths, JSON-RPC payloads, 4-hex task IDs, and all benchmark metrics with `font-variant-numeric: tabular-nums`.
- **Banned**: `Inter`, generic serif fonts (`Times New Roman`, `Georgia`, `Garamond`, `Palatino`), serif display headings in software UI, gradient text on large headlines.

## 4. Hero Section Architecture

- **Asymmetric 12-Column Split**: 5 columns left for product headline, concise supporting copy, single primary CTA, and verified technical facts; 7 columns right for a live, interactive product preview switching between `dc resume`, `dc` dashboard, and `MCP tools/call`.
- **Inline Image Typography**: Embed a compact, type-height radar-arc SVG pill inline within the primary headline so the brand symbol integrates directly into the typographic rhythm. Stack cleanly on mobile `< 768px`.
- **CTA Restraint**: Maximum one primary CTA (`Install in one command`) in the hero. No secondary "Learn more" button, no "Scroll to explore" cue, no bouncing chevrons.
- **Zero Overlap**: Text never overlaps text, diagrams, or code frames.

## 5. Component Stylings

- **Primary Button**: Solid Deep Zinc Ink (`#18181B`) with Canvas Paper (`#FAFAFA`) text, `6px` border-radius, `44px` minimum height, crisp `1px` border, tactile `translateY(1px)` active press, zero outer glow.
- **Secondary / Copy Controls**: Pure Surface (`#FFFFFF`) fill, `1px solid #E4E4E7` hairline border, hover border `#A1A1AA`, tactile active press, clear copied confirmation state.
- **Interactive Preview Frame**: Pure Surface (`#FFFFFF`) outer chrome with hairline `1px solid #E4E4E7`, subtle zinc-tinted shadow (`0 1px 2px rgba(24, 24, 27, 0.04), 0 8px 24px rgba(24, 24, 27, 0.04)`), clean tab header, and `#18181B` code well.
- **Editorial Feature Rows**: Replace boxed card grids with `1px solid #E4E4E7` border-top dividers, asymmetric 2-column layouts, and compact inline code/spec readouts.
- **Data Tables (MCP Tools & Benchmarks)**: Full-width responsive tables with `#F4F4F5` header row, `1px solid #E4E4E7` row hairlines, hover row tint `rgba(37, 99, 184, 0.04)`, and `tabular-nums` alignment for all numeric columns.
- **Loading / Empty / Error States**: Skeletal shimmer placeholders matching real block dimensions when async states apply; inline, plain-language status messages for clipboard fallback or filter empty states.

## 6. Layout Principles

- **Grid-First Structure**: CSS Grid for all structural layouts; no Flexbox percentage math or `calc()` hacks.
- **Container Containment**: Max-width `1280px` centered container with responsive horizontal padding (`clamp(1.25rem, 4vw, 3rem)`).
- **Vertical Rhythm**: Generous proportional section spacing using `clamp(3.5rem, 7vw, 6rem)` separated by crisp hairline borders.
- **Asymmetry Over Symmetry**: Zero 3-column equal card rows. Use 5/7 hero split, 2-column before/after contrast, numbered editorial list bands, and tabular tool/benchmark matrices.
- **Viewport Height**: Use `min-height: 100dvh` only where needed; never lock sections with rigid `h-screen`.
- **Responsive Mobile (`< 768px`)**: All multi-column grids collapse to single column, zero horizontal overflow, horizontal scroll strictly confined inside code blocks/tables, `44px` minimum touch targets, collapsible mobile navigation menu.

## 7. Motion & Interaction

- **Spring Curve**: `cubic-bezier(0.22, 1, 0.36, 1)` (approximating spring `stiffness: 100, damping: 20`) with `220ms–420ms` durations. Linear easing is forbidden for UI transitions.
- **GPU-Safe Properties Only**: Animate strictly `transform` and `opacity`; never animate `width`, `height`, `top`, `left`, or layout geometry.
- **Scroll Progress Hairline**: 2px Signal Cobalt progress rule pinned to sticky navigation using `transform: scaleX()`.
- **Sliding Tab Indicator**: Active tab pill translates smoothly across options via `transform: translateX()`.
- **Staggered Reveals**: Upward cascade (`translateY(12px)` -> `0`, `opacity: 0` -> `1`) with index-based `transition-delay` via `IntersectionObserver`, plus benchmark bar `scaleX` entry animations.
- **Interactive Workbenches**:
  - **Cross-Agent Handoff Simulator**: Animated 3-stage pipeline (`Agent A` -> `flock + os.replace` -> `Agent B`) with scenario presets updating live output.
  - **Focus Queue Sandbox**: Live 4-hex ID task state toggles (`start`, `block`, `done`, `add`) synced in real time with raw `ROADMAP.md` output.
  - **MCP Request Runner**: Skeletal shimmer loading transition followed by live JSON-RPC 2.0 response payload inspection.
  - **Command Palette (`Cmd+K` / `/`)**: Fast keyboard search across CLI subcommands and all 12 MCP tools with 1-click copy.
- **Perpetual Micro-Interaction**: Gentle opacity/scale pulse on the live radar node dot inside the preview header, disabled automatically under `@media (prefers-reduced-motion: reduce)`.

## 8. Anti-Patterns (Banned)

- **No emojis** anywhere in UI copy, terminal previews, headings, or documentation.
- **No `Inter`** font and no generic serif fonts.
- **No pure black** (`#000000`) backgrounds or text.
- **No purple/indigo gradients**, glowing drop shadows, or ungrounded glassmorphism.
- **No 3-column equal card layouts** ("card soup").
- **No `LABEL // YEAR`** decorative formatting conventions.
- **No AI copywriting cliches** ("Elevate", "Seamless", "Unleash", "Next-Gen", "Supercharge", "Revolutionize").
- **No filler navigation prompts** ("Scroll to explore", "Swipe down", animated bounce arrows).
- **No fabricated metrics, testimonials, or unverified claims** — every command, tool name, and benchmark figure must come directly from the `whysooraj/dev-context` repository.
- **No custom mouse cursors** and no overlapping text/image elements.
