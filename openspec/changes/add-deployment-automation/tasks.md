# Tasks

## 1. Privacy guardrails

- [ ] 1.1 Extend `.gitignore`: ignore `.env.deploy*` (with `!.env.deploy.example`), `*.pem`, `*.key`; verify with `git status --ignored` / `git check-ignore .env.deploy` that deploy env files and keys are ignored while `.env.deploy.example` remains trackable
- [ ] 1.2 Extend `.dockerignore`: exclude `.env*`, `*.pem`, `*.key`; verify by building the image (`docker build -t tmp-check .`) and running `docker run --rm tmp-check sh -c 'ls -la /usr/share/nginx/html | head'`-style check that no env/key files land in the image, then remove the temp image
- [ ] 1.3 Create `.env.deploy.example` documenting `DEPLOY_HOST`, `DEPLOY_USER`, `DEPLOY_PORT`, `DEPLOY_PATH`, `DEPLOY_KEY`, and the local-mode behavior (empty `DEPLOY_HOST`); verify the file is visible to git (`git status`) and contains no real values

## 2. Base-path support (subpath hosting)

- [ ] 2.1 Wire `BASE_PATH` env into the kit config in `vite.config.ts` (default empty string); verify `BASE_PATH=/demo-shelf-SvelteKit-Gallery/ npm run build` produces `index.html` referencing `/_app/` assets under that prefix, and a plain `npm run build` still emits root-absolute `/_app/` URLs
- [ ] 2.2 Resolve manifest image/thumbnail URLs through SvelteKit's `base` (`$app/paths`) in `src/lib/components/Gallery.svelte` and the featured image in `src/routes/+page.svelte` (generator output stays root-absolute); verify the built JS bundle with `BASE_PATH` set contains base-prefixed `/gallery/` URLs and the default build keeps `/gallery/` unprefixed
- [ ] 2.3 Document subpath builds in README (when to set `BASE_PATH`, what it affects) and verify the documented command sequence runs as written

## 3. Server deploy script

- [ ] 3.1 Create `scripts/deploy.sh`: source `.env.deploy`, validate required values before any work (clear abort error), run gallery generation and `npm run build`, rsync `build/` into `<DEPLOY_PATH>/releases/<timestamp>/`, atomically switch the `current` symlink with `ln -sfn`, keep the last 5 releases, support `--dry-run` (rsync dry-run, no symlink switch), support local directory mode when `DEPLOY_HOST` is empty; verify with `bash -n`, shellcheck (if available), and a `--dry-run` run against a local temp directory
- [ ] 3.2 Add `"deploy": "bash scripts/deploy.sh"` to `package.json` scripts; verify `npm run deploy -- --dry-run` invokes the script
- [ ] 3.3 Document "Deploying to your own server" in README: `.env.deploy` setup, permissions (`chmod 600`), what the atomic switch does, and the rollback one-liner (`ln -sfn` to the previous release); verify the documented setup steps match the script's actual variable names and behavior

## 4. CI/CD workflows

- [ ] 4.1 Create `.github/workflows/deploy-pages.yml`: on push to `main`, build with `BASE_PATH=<repo-name>/`, grep the built `index.html` for base-prefixed bundle URLs before publishing, then `actions/upload-pages-artifact` + `actions/deploy-pages` with `permissions` (contents: read, pages: write, id-token: write), Pages concurrency group, and pinned action versions; verify the YAML parses (`python3 -c "import yaml,sys; yaml.safe_load(open('.github/workflows/deploy-pages.yml'))"`) and actions/shas are pinned
- [ ] 4.2 Create `.github/workflows/release.yml`: on push of tags matching `v*`, build the multi-stage Docker image and push to GHCR tagged with the version and `latest`, authenticating only with `GITHUB_TOKEN` and `permissions: packages: write`, with GHA build cache; verify the YAML parses and no repository secrets are referenced
- [ ] 4.3 Run existing `ci.yml` checks locally (`npm run check`, `npm run build`, `python3 scripts/generate_gallery.py` twice with a temp state asserting the incremental message) to confirm nothing regressed before pushing

## 5. Publish and end-to-end verification

- [ ] 5.1 Update `CHANGELOG.md` with a new version section covering deployment automation, subpath hosting, and the deploy script; verify it follows the existing Keep a Changelog format
- [ ] 5.2 Enable GitHub Pages with source "GitHub Actions" (via repo settings, or `gh api` with user approval); verify with `gh api repos/:owner/:repo/pages --jq .build_type` returning `workflow`
- [ ] 5.3 Create the initial commit(s) of the project and push to `main` (with user approval); verify the CI workflow is green and the demo URL serves the gallery with base-prefixed assets (spot-check an image URL returns 200)
- [ ] 5.4 Push tag `v1.0.0`; verify the release workflow publishes the image to GHCR and `docker run --rm -p 8080:80 ghcr.io/liaozd/demo-shelf-sveltekit-gallery:1.0.0` serves the site on localhost with a passing container healthcheck

## Workflow follow-up

- Archive the change after the project's review requirements are satisfied.
- Verify the archived result.
