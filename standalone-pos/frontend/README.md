# Standalone POS Frontend

Client-only React SPA with TanStack Router (file-based routing), TanStack Query, Vite, and Tailwind CSS.

# Getting Started

```bash
pnpm install
pnpm dev
```

# Building For Production

```bash
pnpm build
```

## Styling

This project uses [Tailwind CSS](https://tailwindcss.com/) for styling.

### Removing Tailwind CSS

1. Replace the Tailwind import in `src/styles.css` with your own styles
2. Remove `tailwindcss()` from the plugins array in `vite.config.ts`
3. Remove `@tailwindcss/vite` and `tailwindcss` from `package.json`

## Linting & Formatting

This project uses [eslint](https://eslint.org/) and [prettier](https://prettier.io/) for linting and formatting. Eslint is configured using [tanstack/eslint-config](https://tanstack.com/config/latest/docs/eslint). The following scripts are available:

```bash
pnpm lint
pnpm format
pnpm check
```

## Shadcn

Add components using the latest version of [Shadcn](https://ui.shadcn.com/).

```bash
pnpm dlx shadcn@latest add button
```

## Routing

This project uses [TanStack Router](https://tanstack.com/router) with file-based routing. Routes live in `src/routes`.

Add a new route by creating a file in that directory. The Vite router plugin regenerates `src/routeTree.gen.ts` automatically.

```tsx
import { Link } from '@tanstack/react-router'

function Demo() {
  return (
    <div>
      <Link to="/">Home</Link>
    </div>
  )
}
```

## Data Fetching

Use TanStack Query via the `QueryClient` on router context, or call `useQuery` / `useMutation` in components. Route `loader`s can also prefetch data with the shared `queryClient`.

## Learn More

- [TanStack Router](https://tanstack.com/router)
- [TanStack Query](https://tanstack.com/query)
