---
name: taste
description: Art direction and anti-template rules, checked in a real browser. Condensed from leonxlnx/taste-skill, including the industrial-brutalist-ui sub-style.
source: https://github.com/leonxlnx/taste-skill (MIT)
---
# Taste (condensed)

**The kind of business decides everything.** Name it first (restaurant, studio, SaaS...). Local
businesses (cafes, restaurants, shops) get photography-led, warm, practical pages: what is served,
where, when, how to book. Shader effects and 3D scenes belong to tech subjects only.

House rules worth keeping:
- Every visual renders at 1440, 1024, 768 and 390 px wide; no empty boxes.
- Hero alone on the first screen; each later section one or two screens tall.
- Equal left and right content edges.
- Quiet micro-interactions: linked cards lift ~2px, photos zoom 1.02 inside their frame, buttons
  step on hover. No carousels, tilt effects or auto-rotating tabs.
- One hero entrance on load and one memorable "moment" per page.
- No captions under images. Credits go in one footer line.
- Real-looking content: no lorem ipsum. Placeholder addresses use the district only and `.example`
  emails; never invent real-format phone numbers.

**Reference matching.** When the user gives a reference image or site, list its palette, type,
spacing rhythm and layout skeleton, then match those, not its content.

**Verify by looking.** Code alone can't tell you if it looks right. Run `web_check` and look at the
screenshot. Fix what one look reveals before looking again.

## Sub-style: industrial brutalist UI
Rigid visible grid, heavy grotesque type at large sizes, hard 1–2px rules, square corners, raw
monochrome with one signal color, no shadows or gradients, dense labels that carry real data.
Use only when asked or when the subject is genuinely industrial.
