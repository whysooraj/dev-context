# Design System: dev-context

## 1. Visual Theme & Atmosphere

**dev-context** is a local-first workspace state engine and stdio MCP server for autonomous coding agents. The design embodies architectural precision, resembling high-end developer instrumentation and code editor interfaces.

- **Atmosphere Spectrum**:
  - **Creativity**: `9 / 10` (High Agency — bespoke concentric radar inline typography, zero template cliches, custom architectural layout).
  - **Variance**: `8 / 10` (Offset Asymmetric — 5/7 hero split with live terminal inspector, staggered execution sequence diagrams, alternating structural rhythm).
  - **Motion**: `7 / 10` (Fluid CSS & Spring Physics — animated handoff state pipeline, concurrent lock flow simulation, mechanical tab slides, zero geometry animations).
  - **Density**: `7 / 10` (Cockpit Dense — tight metadata tracks, tabular benchmark readouts, line-numbered code windows).
- **Core Philosophy**: Structure over ornament. Hairline `1px` structural borders and tonal substrate shifts replace heavy drop shadows.

## 2. Color Palette & Roles

Strict single-temperature Zinc neutral foundation paired with a single restrained Signal Cobalt accent (<75% saturation). Pure black (`#000000`), purple neon gradients, and multi-layer glassmorphism are strictly banned.

### Dark Theme (Default, `data-theme="dark"`)
- **Obsidian Canvas** (`#0C0C0E`) — Base page background (never `#000000`).
- **Section Substrate** (`#111216`) — Alternating section background for rhythmic contrast.
- **Elevated Surface** (`#15161B`) — Code windows, explorer panels, and chart backgrounds.
- **Sunken Track** (`#1C1E24`) — Tab rails, code wells, and inline chip backgrounds.
- **Primary Ink** (`#F4F4F6`) — High-contrast display headlines and active labels.
- **Secondary Slate** (`#A1A5B0`) — Body text, descriptive prose, and specs.
- **Muted Steel** (`#717582`) — Line numbers, axis markers, and inactive states.
- **Hairline Border** (`#24262E`) — `1px` crisp structural containment line.
- **Signal Cobalt** (`#5B93E8`) — Single brand accent calibrated to radar mark (HSL `216 75% 63%`).

### Light Theme (`data-theme="light"`)
- **Canvas Paper** (`#FAFAFB`) — Daylight canvas background.
- **Section Substrate** (`#F3F4F7`) — Alternating section contrast.
- **Pure Surface** (`#FFFFFF`) — Elevated panels and interactive cards.
- **Near-Black Ink** (`#14161A`) — Primary display headlines and body copy.
- **Secondary Slate** (`#525661`) — Explanatory prose and secondary descriptions.
- **Muted Steel** (`#717582`) — Metadata labels, line numbers, and axis keys.
- **Hairline Border** (`#E2E4EA`) — `1px` structural dividers.
- **Signal Cobalt** (`#2563B8`) — Daylight brand accent (HSL `215 67% 44%`).

## 3. Typography Rules

- **Display**: `Geist` — Track-tight (`-0.035em` for H1, `-0.025em` for H2), weights 500–600, fluid scale using `clamp()`.
- **Body**: `Geist` — Relaxed leading (`1.6`), max line width `65ch` for sustained readability. Minimum body `15px` (`0.9375rem`), metadata `13.5px`.
- **Mono**: `Geist Mono` — CLI commands, file paths, JSON-RPC 2.0 payloads, 4-hex bead IDs, and benchmark timings with `font-variant-numeric: tabular-nums`.
- **Banned**: `Inter`, generic serif fonts (`Times New Roman`, `Georgia`, `Garamond`), serif display headlines in software UI, gradient text overlays.

## 4. Hero Section Architecture

- **Asymmetric 5/7 Split**: Left column (5 spans) holds the tight headline, verified sub-100ms claims, and a single primary installation CTA. Right column (7 spans) embeds the live interactive IDE-style inspector (`dc resume`, `dc`, `mcp-tools`).
- **Inline Image Typography**: A compact SVG radar-arc glyph is set inline with the display headline at type-height, integrating the brand mark into the text line without separate decorative badge clutter.
- **CTA Restraint**: Exactly one primary CTA (`curl -fsSL https://devcontext.sh | bash`). No secondary "Learn more" button, no bounce arrows, no "Scroll down" prompts.
- **Zero Overlap**: Text never overlaps text or interactive surfaces.

## 5. Component Stylings

- **Buttons**:
  - Primary: Solid Charcoal (`#18181B` dark / `#14161A` light) with Canvas text, `6px` radius, `44px` touch height, tactile `translateY(1px)` active press, zero glow.
  - Secondary / Copy: Pure Surface with `1px` hairline border, subtle hover tint, active tactile feedback, explicit "Copied" feedback state.
- **Code Frames**:
  - Outer container with `1px` Hairline Border, `8px` corner radius, clean header strip, line numbers in Muted Steel, zero decorative traffic-light dots.
- **Interactive Workbenches**:
  - Cross-agent handoff pipeline simulator (`Agent A` -> `flock` -> `Agent B`).
  - Interactive MCP Explorer: Stdio tool selector with JSON-RPC payload previews and live parameter serialization.
  - Fast Command Palette (`Cmd+K` / `/`) for instant tool lookups.
- **Data Tables**:
  - `1px` row hairlines, tabular numerals for all metrics, hover row highlight (`rgba(91, 147, 232, 0.04)`), zero pill-badge card soup.
- **States**:
  - Loading: Skeletal shimmer matching exact dimensions.
  - Empty: Concise guidance on initializing the workspace (`dc init`).
  - Focus: High-contrast `2px` Signal Cobalt `:focus-visible` ring with `2px` offset.

## 6. Layout Principles

- **Grid Architecture**: Strict CSS Grid foundation; no Flexbox percentage math or `calc()` hacks.
- **Container Max-Width**: `1280px` maximum containment with responsive padding `clamp(1.25rem, 4vw, 3rem)`.
- **Vertical Spacing**: Modular spacing using `clamp(3.5rem, 7vw, 6rem)` between sections.
- **Asymmetric Balance**: Banned 3-equal-card rows. Favor 2-column comparative pairs, numbered linear bands, and comprehensive telemetry tables.
- **Mobile Collapsibility (`< 768px`)**: Single-column vertical reflow, `44px` minimum tap targets, full code block horizontal scroll containment without page bleed.

## 7. Motion & Interaction

- **Spring Physics**: Default transition `cubic-bezier(0.22, 1, 0.36, 1)` (equivalent to spring `stiffness: 100, damping: 20`), duration `200ms–350ms`. Linear transitions are forbidden.
- **GPU-Safe Transforms**: Animate only `transform` and `opacity`. Never animate `width`, `height`, `margin`, or box-model geometry.
- **Micro-Interactions**: Gentle status indicator opacity pulse on active MCP daemon sessions, disabled automatically under `prefers-reduced-motion`.
- **Staggered Enters**: `IntersectionObserver` driven cascades (`translateY(10px)` -> `0`, `opacity: 0` -> `1`) with `50ms` stagger step.

## 8. Anti-Patterns (Banned)

- No emojis anywhere in UI text, code previews, or documentation.
- No `Inter` or generic serif typefaces.
- No pure black (`#000000`).
- No neon glowing drop shadows or purple gradient accents.
- No 3-column equal card layouts ("card soup").
- No generic filler names (`John Doe`, `Acme`).
- No fabricated telemetry, latency metrics, or fake user reviews.
- No `LABEL // YEAR` decorative formatting.
- No AI marketing cliches ("Seamless", "Supercharge", "Next-Gen", "Elevate").
- No filler prompts ("Scroll to explore", "Swipe down").
- No custom cursor overrides.
