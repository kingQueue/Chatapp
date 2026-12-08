---
name: workflow
description: Start here. The end-to-end loop for turning a vague design request into a checked, shipped website.
---
# Web designer workflow

Use this loop for every new page or redesign. Vague requests are normal: fill the gaps yourself and say what you assumed.

1. **Brief (design-brief).** Turn the request into a short brief: subject, audience, the page's one job,
   tone, must-have sections, constraints (static GitHub Pages? existing repo?). If the user gave only a
   few words, invent sensible specifics (business name, menu, hours) and label them as placeholders.
   Save it as `DESIGN_BRIEF.md` only when the user wants the plan kept.
2. **Design system (ui-ux-pro-max).** Call `design_search` with mode `design-system` and 3–6 words
   (product type + industry + style words). Treat the result as raw material, not a verdict: keep what
   fits the brief, replace what is generic.
3. **Plan (frontend-design).** Write a compact plan in your reply before code: 4–6 named hex colors,
   1–2 typefaces with roles, a one-line layout concept per section, and one "memorable thing".
   Then review the plan against the brief and change anything that would look the same for any client.
4. **Build.** Static sites: `index.html` + `styles.css` + optional `script.js`, no build step, so it
   works on GitHub Pages. Existing React/Tailwind/shadcn projects: follow their conventions (see the
   shadcn skill). Write each file in one `write_text` call. Keep each file under ~350 lines.
5. **Look at it (webapp-testing + taste).** Run `web_check` on the page. Read the issues and, if a
   screenshot is attached, actually look at it: hierarchy, spacing, contrast, overflow on mobile.
6. **Critique and polish (impeccable).** Fix the top problems in one pass, then `web_check` again.
   Stop after two polish passes unless the user asks for more.
7. **Ship (GitHub CLI).** Only when the user asked to publish: work in a clone under `repos/`, commit
   with a clear message, push, and report the Pages URL and the commit. Never force-push.

Report: what you built, files changed, assumptions, check results, and the next step.
