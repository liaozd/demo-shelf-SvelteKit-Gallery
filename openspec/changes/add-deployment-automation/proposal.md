# Proposal

## Why

The repository currently has CI but no deployment automation: nothing publishes a live demo, nothing builds a release image, and there is no last-mile script for deploying to a real Nginx server. For this project's purpose (a working demonstration used in freelance bids, plus a delivery base for small client jobs), a live demo URL is the strongest differentiator, and a one-command deploy script mirrors exactly how a small client updates an infrequently-changing static gallery on their own server. Additionally, the deployment work introduces secrets (server addresses, SSH keys) that must never be committed.

## What Changes

- Add a GitHub Actions workflow that automatically builds the static site and publishes it to GitHub Pages on every push to `main`, providing a permanent live demo URL.
- Add base-path (subpath) support to the frontend so the site works under a GitHub Pages project subpath (and any subpath-hosted Nginx location) without breaking root-path deployments.
- Add a release workflow that builds the multi-stage Docker image and pushes it to GHCR when a `v*` tag is pushed.
- Add `scripts/deploy.sh`: gallery generation → static build → rsync to a configured Nginx host, publishing into `releases/<timestamp>/` with an atomic `current` symlink switch, plus `--dry-run`.
- Add a gitignored `.env.deploy` file (template committed as `.env.deploy.example`) that carries the deploy target (host, user, port, remote path, SSH key path). All deployment secrets stay out of git.
- Extend `.gitignore` and `.dockerignore` so private information (deploy env files, SSH keys such as `*.pem` / `*.key`, local deploy state) can never be tracked or baked into images.

Out of scope (future polish): `npm audit --audit-level` tightening, Node version alignment across Dockerfile/CI/engines, stable `generatedAt` when nothing changed, extra Nginx hardening (`server_tokens off`, `Cache-Control: immutable`).

## Capabilities

### New Capabilities
- `deployment-automation`: Automated publishing and manual last-mile deployment behaviors — CI-driven site publishing on push, image publishing on version tags, and the one-command server deploy script, including the rule that deploy configuration and secrets resolve only from gitignored local files.
- `subpath-hosting`: The built static site serves correctly under a subpath (GitHub Pages project site, Nginx sublocation), with asset URLs resolved against the configured base path.

### Modified Capabilities
(none — the project has no existing specs)

## Impact

- **New files**: `.github/workflows/deploy-pages.yml`, `.github/workflows/release.yml`, `scripts/deploy.sh`, `.env.deploy.example`.
- **Modified files**: `.gitignore`, `.dockerignore`, frontend base-path handling (SvelteKit config and asset URL resolution in `src/lib/components/Gallery.svelte` / `src/routes/+page.svelte`), `package.json` (optional `deploy` script), README deployment section.
- **Behavior**: no change to the gallery runtime behavior at root path; new subpath capability; new CI/CD surface (Pages deployment, GHCR image); no new runtime dependencies.
- **Security posture**: deploy secrets live only in local gitignored files; workflows use only the built-in `GITHUB_TOKEN`.
