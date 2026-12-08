---
name: webapp-testing
description: Render pages in a real headless browser with Playwright to check layout, errors and interactions. Condensed from Anthropic's webapp-testing skill.
source: https://github.com/anthropics/skills/tree/main/skills/webapp-testing (Apache-2.0)
---
# Webapp testing (how to use web_check)

`web_check` opens a project HTML file in headless Chromium (Playwright) at mobile (390px) and desktop
(1440px) widths and returns:
- console errors and failed requests (broken CSS/JS/image paths),
- horizontal overflow (elements wider than the viewport),
- images without `alt`, links/buttons without an accessible name, tap targets under 44px,
- low-contrast text samples (ratio below 4.5:1),
- the heading outline and the fonts that actually loaded,
- screenshot files under `.webcheck/` (and, for vision models, the image itself).

Arguments: `{"path": "index.html"}`; optional `"widths": [390, 1440]`, `"click": ["#menu-toggle"]`
to click selectors before capturing, and `"full_page": true`.

Reconnaissance first: read the HTML to know your selectors, check the page, then act on what the
render shows. Fix all issues from one check before checking again. Report remaining issues honestly
instead of claiming the page is perfect.
