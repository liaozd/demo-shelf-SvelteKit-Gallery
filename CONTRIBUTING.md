# Contributing

Thanks for helping improve Frame. Bug reports, documentation fixes, sample content, and focused enhancements are welcome.

## Development setup

Requirements:

- Node.js 22.17 or newer
- npm
- Python 3.10 or newer
- Docker, optional

```bash
git clone https://github.com/liaozd/demo-shelf-SvelteKit-Gallery.git
cd demo-shelf-SvelteKit-Gallery
npm ci
npm run dev
```

For image-pipeline work:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
npm run gallery:generate
```

## Before opening a pull request

Run the relevant checks:

```bash
npm run check
npm run build
npm audit --omit=dev
python3 -m compileall -q scripts
```

If you changed the image pipeline, run the generator twice and confirm that the second run reports every item as unchanged:

```bash
npm run gallery:generate
npm run gallery:generate
```

For container changes:

```bash
docker build -t demo-shelf-sveltekit-gallery:test .
docker run --rm -p 8080:80 demo-shelf-sveltekit-gallery:test
```

Open <http://localhost:8080> and verify category filters, image loading, lightbox navigation, and keyboard dismissal.

## Project conventions

- Keep the frontend static; do not add a server-side runtime.
- Keep the JSON manifest as the boundary between Python and SvelteKit.
- Preserve manifest order in the UI.
- Use content-derived versions for generated assets so cached URLs remain safe.
- Keep generated state and local tooling out of Git.
- Prefer small, focused changes over unrelated refactors.
- Add or update documentation when behavior changes.

## Pull request checklist

- [ ] The change is focused and explained in the pull request.
- [ ] `npm run check` passes.
- [ ] `npm run build` passes.
- [ ] The gallery was checked in a browser when the UI changed.
- [ ] The image generator was run when gallery content or processing changed.
- [ ] Documentation was updated when needed.
- [ ] No secrets, local state, or unnecessary generated files are included.

## Reporting issues

Use the issue templates and include:

- A clear description of the problem
- Steps to reproduce it
- Expected and actual behavior
- Browser, operating system, Node.js, Python, or Docker versions when relevant
- Screenshots for visual issues

Do not include private photographs, credentials, or other sensitive data in public issues.

## Code of conduct

By participating, you agree to follow the [Code of Conduct](CODE_OF_CONDUCT.md).
