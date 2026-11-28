# Design

## Context

The repo builds a static SPA via `adapter-static` with `fallback: 'index.html'`; kit config currently lives inline in `vite.config.ts`. CI (`ci.yml`) checks and builds but publishes nothing. Manifest URLs are root-absolute (`/gallery/...`, produced by `generate_gallery.py`'s `public_url`). GitHub Actions provides a built-in `GITHUB_TOKEN` with Pages and GHCR support, so the demo host and image registry need no external accounts. See proposal.md for motivation.

## Goals / Non-Goals

**Goals:**
- A permanent public demo URL updated automatically on push to `main`.
- A versioned Docker image on GHCR driven by tags.
- A one-command deploy to a self-hosted Nginx box that a semi-technical client can run safely.
- Zero private information in git or Docker build context.

**Non-Goals:**
- Changing gallery runtime behavior, the manifest schema, or the generator's URL format.
- Replacing the existing CI checks or hardening them (audit level, Node alignment — deferred polish).
- Multi-environment deploy orchestration, rollbar/monitoring, or a hosted deploy service.

## Decisions

**1. Demo host: GitHub Pages via Actions deployment (not Cloudflare/Netlify).**
Self-contained: only the built-in token is needed, no account binding, and the workflow itself becomes part of the "deployment automation" story told in bids. Pages deployment uses `actions/upload-pages-artifact` + `actions/deploy-pages` rather than deploying from a `gh-pages` branch — no build artifacts committed to git. Cloudflare Pages would give a root domain with zero code change, but requires account binding and the base-path work has independent value (client sites sometimes live under sublocations).

**2. Base path: env-driven kit config + render-time prefix; generator output untouched.**
`vite.config.ts` reads `BASE_PATH` from the environment (default empty → root-absolute, exactly as today). The frontend resolves manifest URLs through SvelteKit's `base` (`$app/paths`) instead of rewriting the JSON: the generator keeps emitting root-absolute paths, so the client's manifest contract, the Python script, and Nginx configs stay unchanged, and subpath support is a pure frontend concern. Relative URLs inside the JSON were rejected — they resolve against the page URL and break under SPA fallback deep links.

**3. Release workflow: tag `v*` → build → push GHCR with version + `latest` tags.**
Uses `docker/build-push-action` with `GITHUB_TOKEN`, `packages: write` permission, build cache via GHA cache. Alternatives rejected: pushing `main` builds as `edge` (noise for an $80-class project), or publishing to Docker Hub (needs a stored secret — violates the no-repo-secrets stance).

**4. Deploy script: timestamped releases + atomic symlink switch.**
`scripts/deploy.sh` runs `gallery:generate` → `npm run build` → rsync `build/` into `<remote-path>/releases/<timestamp>/`, then `ln -sfn` the `current` symlink. Why not plain `rsync --delete` into the webroot: a mid-transfer visitor sees a half-published site, and rollback means re-uploading. With releases, publishing is a single rename, rollback is `ln -sfn` to the previous release, and `--delete` is confined to the new release directory — the webroot and previous releases are never destroyed, which matters when the client's box also hosts other things. Keeps the last N (default 5) releases, prunes older ones. `--dry-run` maps to `rsync --dry-run` and skips the symlink switch.

**5. Secrets: sourced `.env.deploy` file, example committed, keys ignored.**
The script sources `.env.deploy` (gitignored) for host/user/port/remote path/key path and aborts with a clear error when it is missing or incomplete — before any generate/build/transfer. `.env.deploy.example` documents the shape. `.gitignore`/`.dockerignore` gain `.env.deploy*` (negating the example), `*.pem`, `*.key`. CLI flags were rejected: secrets in shell history are worse than a 600-permission local file. Workflows never read this file — Pages and GHCR need only the built-in token, so no repository secrets are created at all.

**6. Pages workflow self-checks the base path.**
After building with `BASE_PATH=<repo-name>/`, the workflow greps the built `index.html` for base-prefixed bundle URLs before publishing. Cheap insurance against the classic silent failure mode of subpath deploys (site loads, assets 404).

## Risks / Trade-offs

- [GitHub Pages not yet enabled in repo settings] → one-time toggle (Settings → Pages → Source: GitHub Actions); the task list calls it out and it can also be set via `gh api` with the user's consent.
- [Subpath assets silently 404] → base-path grep check inside the deploy workflow (Decision 6) plus the root-absolute regression scenario in the spec.
- [Misconfigured rsync deletes remote data] → `--delete` only ever targets the freshly created release directory, never the webroot; `--dry-run` previews everything first.
- [SSH details leaking into CI/script logs] → the script never echoes variable values; workflows carry no host/key data.
- [First publish has no previous release] → symlink switch handles the missing `current` gracefully; pruning skips when fewer than N releases exist.
- [Local build must precede deploy] → the script chains generate → build and fails fast on either, so a broken build never reaches rsync.

## Migration Plan

1. Add workflows, script, example env file, ignore rules; wire base path in config and components.
2. One-time: enable GitHub Pages with "GitHub Actions" source.
3. Push to `main` → demo URL goes live; push `v1.0.0` → image lands on GHCR.
4. Rollback: redeploy a previous commit to Pages (re-run workflow) or `docker run` a previous image tag; on a server, point `current` back to the previous release.

## Open Questions

None. Deploy script targets a generic template server (configurable via `.env.deploy`), and the demo host is GitHub Pages.
