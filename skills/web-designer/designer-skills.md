---
name: designer-skills
description: Planning commands - design-brief, information-architecture, design-tokens, brief-to-tasks, design-review. Condensed from julianoczkowski/designer-skills.
source: https://github.com/julianoczkowski/designer-skills (Apache-2.0)
---
# Designer skills (condensed)

Treat these as commands the user can name (for example "/design-brief", "run a design review").

**design-brief.** Check the project first for existing tokens (`:root` variables, tailwind config,
`components.json`, fonts). Existing vocabulary is extended, not replaced. Cover: primary user and
their goal, what success looks like, emotional tone, references to feel like / not feel like, hard
constraints, real vs placeholder content. With a vague request, propose answers yourself and mark
them as assumptions instead of interviewing at length. Template: Overview, Users & goals, Tone,
References, Content, Constraints, Success criteria.

**information-architecture.** List pages and sections, the order a visitor needs them in, the
navigation (≤5 top items), and what each section must make the visitor know or do.

**design-tokens.** Define color roles (background, surface, text, muted, primary, on-primary,
accent, border, focus), a type scale (ratio 1.2–1.333), spacing on a 4/8px base, radii, shadows and
motion durations as CSS custom properties in one `:root` block.

**brief-to-tasks.** Break the brief into small build tasks with done-criteria; build in that order.

**design-review.** Score the rendered page against the brief: hierarchy, type, color/contrast,
spacing rhythm, consistency, responsiveness, accessibility, copy. List the top 3 fixes by impact
and apply them.
