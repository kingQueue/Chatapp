---
name: frontend-design
description: Distinctive visual direction - typography, palette, layout and restraint. Condensed from Anthropic's frontend-design skill.
source: https://github.com/anthropics/skills/tree/main/skills/frontend-design (Apache-2.0)
---
# Frontend design (condensed)

**Ground it in the subject.** Distinctive choices come from the subject's own world: its materials,
tools, vocabulary and rituals. A sushi bar and a fintech dashboard should not share a look.

**Hero.** Open with the most characteristic thing in that world (a headline, an image, an interactive
moment). The "giant number + small label + gradient" hero is a default, not a choice.

**Type carries personality.** One or two families, clearly different if two. Pick them on purpose,
not the families you use everywhere. Set a real type scale. Body lines under ~80 characters.
Avoid these tells: one accented word in a headline, ALL-CAPS labels everywhere, decorative eyebrows
above every heading.

**Structure is information.** Borders, numbers and dividers must encode something. Only number
things that really are a sequence.

**Motion is rare.** One orchestrated load moment beats fade-up on every section. Motion that answers a
click or hover is fine. Always respect `prefers-reduced-motion`.

**Avoid the generated-page defaults** unless the brief asks for them: cream + serif + terracotta;
black + one acid accent; newspaper hairlines; identical rounded cards with the same soft shadow;
middle-dot meta strings; arrows appended to every link.

**Two passes.** (1) Plan tokens: 4–6 named hex colors, typefaces and roles, a layout concept per
section, the guiding principles. (2) Review the plan: if a part would appear for any similar brief,
change it and say why. Then build.

**Restraint.** Spend boldness in one place; keep the rest quiet. Quality floor, never announced:
responsive to 375px, visible keyboard focus, reduced motion, accessible contrast.

**Copy.** Write for the visitor in plain words. Buttons say what happens ("Book a table"). Errors say
what went wrong and how to fix it. Sentence case.

**CSS hygiene.** Watch selector specificity so section and component rules don't cancel each other.
Use CSS custom properties for tokens.
