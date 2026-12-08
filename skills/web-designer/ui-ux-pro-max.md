---
name: ui-ux-pro-max
description: Searchable local database of styles, palettes, font pairings and UX rules. Use design_search before writing code.
source: https://github.com/nextlevelbuilder/ui-ux-pro-max-skill (MIT)
---
# UI UX Pro Max (how to use it here)

The installer downloads the skill's data (styles, product palettes, font pairings, 140+ UX
guidelines, stack notes). Query it with the `design_search` tool:

- New page or site: `{"query": "japanese restaurant playful nature", "mode": "design-system"}`.
  Returns a pattern, style, color roles as CSS variables, a font pairing with its Google Fonts URL,
  key effects and a pre-delivery checklist.
- One concern: `{"query": "focus visible keyboard", "mode": "domain", "domain": "ux"}`.
  Domains: style, color, typography, landing, product, ux, icons, chart, google-fonts, web.
- Stack specifics: `{"query": "responsive nav", "mode": "stack", "stack": "html-tailwind"}`
  (also shadcn, react, nextjs, astro, vue, svelte).

Use 2–5 meaningful words with one dominant intent. If results are off-topic, retry once with a
narrower query. Results are suggestions: the user's brief wins.

Priority checklist (highest first): accessibility (4.5:1 text contrast, alt text, keyboard, labels) →
touch targets ≥44px → performance (lazy images, reserved space) → style fits the product →
responsive with no horizontal scroll → 16px body, 1.5 line-height, semantic color tokens →
meaningful motion with reduced-motion support → visible form labels and inline errors →
predictable navigation.

Use SVG icons, not emoji, for interface icons.
