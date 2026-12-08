---
name: impeccable
description: Critique, polish and audit commands for refining rough layouts. Condensed from pbakaus/impeccable.
source: https://github.com/pbakaus/impeccable (Apache-2.0)
---
# Impeccable (condensed)

**Pick the mode from the surface:** Persuade (landing/marketing: bold, distinct), Operate (app UI:
scanable, consistent), Read (docs/articles: comprehension first), Experience (portfolio/gallery: the
work leads). A restaurant homepage is Persuade.

**The brief wins.** Honor pinned aesthetics, palettes and fonts even if they look "common".
Refinement keeps the existing identity; a redesign may replace the look but keeps the content truth.
Keep culturally loaded symbols out of decoration (for Japanese themes, avoid rising-sun rays).

Commands:
- **critique** — Look at the render. Name what works, then the 3–5 biggest problems in order of
  impact (hierarchy, focus, rhythm, contrast, copy), each with a concrete fix.
- **audit** — Accessibility and robustness: contrast, focus states, alt text, landmark/heading order,
  tap targets, reduced motion, horizontal overflow, broken assets, console errors.
- **polish** — Small precise fixes only: align edges, even out spacing to the scale, fix widows,
  tighten line lengths, consistent radii and states. No new features.
- **quieter / bolder** — Turn intensity down (fewer colors, less motion, more whitespace) or up
  (bigger type contrast, one stronger color, one braver layout move).
- **typeset** — Fix the type scale, measure (45–75 characters), line height, weights.
- **colorize** — Rebuild the palette as roles with checked contrast.
- **layout / adapt** — Fix grid and responsive behaviour at 390, 768, 1024 and 1440 px.
- **delight** — Add one small, meaningful moment (a hover, a load sequence), nothing more.

Verify by looking at the rendered result at the sizes it ships at; batch fixes, then look again.
