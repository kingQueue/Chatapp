---
name: shadcn
description: Working in a shadcn/ui project - read components.json, compose components with their real APIs.
source: https://ui.shadcn.com/docs (MIT)
---
# shadcn/ui (condensed)

Only applies when the project has a `components.json`. Read it first: it tells you the style,
whether `tsx` is on, the Tailwind CSS file, the base color, CSS-variable theming, and the import
aliases (for example `@/components/ui`).

- Components live as source in the aliased `ui` folder (for example `components/ui/button.tsx`).
  Read the file before using it; use the variants and props it actually defines.
- New components are added with `npx shadcn@latest add <name>`. This app cannot run npm, so if a
  component is missing, say which command the user should run, or write the component source by
  following an existing one in the same project.
- Compose from primitives: `Button`, `Card` (`CardHeader`, `CardTitle`, `CardContent`), `Dialog`,
  `Sheet`, `Tabs`, `Input` + `Label`, `NavigationMenu`. Use `cn()` from `@/lib/utils` to merge
  classes.
- Theme through the CSS variables in the global CSS (`--background`, `--foreground`, `--primary`,
  `--primary-foreground`, `--muted`, `--accent`, `--border`, `--ring`, `--radius`), not hard-coded
  colors in components.
- Keep accessibility from Radix: don't remove focus rings, keep labels tied to inputs.

GitHub Pages note: shadcn/React sites need a build. Push source and rely on the repo's GitHub
Actions workflow to build and deploy; check it with `gh_pages_status` and `gh_runs`.
