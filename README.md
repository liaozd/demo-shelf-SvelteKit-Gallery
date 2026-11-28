# Frame — Photo Pipeline & Static Gallery

The core of this project is an incremental **Python/Pillow photo-processing script**: point it at a folder of photographs and run it, and it detects new or modified images, produces optimized WebP and JPG derivatives with thumbnails, and writes the JSON manifest that drives the gallery. The **SvelteKit + TypeScript** frontend is a thin static viewer over that manifest — rebuild it and deploy plain files to Nginx, EdgeOne Pages, or any static host.

[![CI](https://github.com/liaozd/demo-shelf-SvelteKit-Gallery/actions/workflows/ci.yml/badge.svg)](https://github.com/liaozd/demo-shelf-SvelteKit-Gallery/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-2f6f4e.svg)](LICENSE)
[![SvelteKit](https://img.shields.io/badge/SvelteKit-3.x-ff3e00)](https://svelte.dev/docs/kit)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776ab)](https://www.python.org/)
[![Docker](https://img.shields.io/badge/Docker-ready-2496ed)](Dockerfile)

**Live demo:** https://demo-sveltekit-gallery.lumiq.top/

![Frame gallery preview](docs/images/gallery-preview.png)

## Highlights

### Photo processing script — the primary deliverable

- **Reliable change detection** — files are tracked by path, file size, and SHA256 checksum, so renames, edits, and replacements are caught reliably, not just filename changes
- **Incremental and idempotent** — unchanged photos are skipped; re-running on an unchanged folder reports `0 processed` and finishes in seconds
- **Manual, on-demand runs** — designed to be executed whenever photos or categories change; no daemon, no watcher
- **Web-ready derivatives** — 1600px display images and 480px square center-cropped thumbnails, each in WebP and JPG (four files per photo)
- **EXIF-aware input** — orientation is applied automatically and pixels are converted to RGB
- **Cache-safe output** — checksum-derived filenames let hosts cache gallery assets for a year without serving stale content
- **Atomic JSON writes** — the manifest and incremental state are replaced via temp-file rename, never partially written

### Static gallery viewer — thin rendering layer

- One-level categories and image ordering driven entirely by the manifest
- Responsive grid with an accessible native-dialog lightbox
- WebP delivery with JPG fallback through `<picture>`
- Single-page static build; no server-side runtime required

## The photo processing script

### Setup

Python 3.10 or newer with Pillow:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows, activate the environment with `.venv\Scripts\Activate.ps1`.

### Run

```bash
python3 scripts/generate_gallery.py
```

or, from the Node side:

```bash
npm run gallery:generate
```

Each run:

1. Scans `photos/source/<category>/` (each immediate subfolder is one category).
2. Reads each image's path, size, and SHA256 checksum.
3. Skips files whose path, size, checksum, and output filenames all match the previous run and whose outputs still exist.
4. Applies EXIF orientation and converts input pixels to RGB.
5. Writes display and thumbnail derivatives in WebP and JPG.
6. Writes `src/lib/data/gallery.json`.
7. Records per-file state in `.gallery-state.json`.

Typical output:

```text
Gallery updated: 6 items (2 processed, 4 unchanged).
```

Run it again immediately and it reports `0 processed` — the pipeline is idempotent.

### Source folder conventions

```text
photos/source/
  architecture/
    010-coastal-town.png
    020-modern-museum.jpg
  landscapes/
    010-alpine-lake.webp
  nature/
    010-forest-path.jpeg
```

- Each immediate subfolder of the source directory becomes one category (slugified).
- A numeric filename prefix (`010-`, `020-`, …) controls ordering inside the category; unprefixed files sort after numbered ones.
- Supported inputs are `.jpg`, `.jpeg`, `.png`, and `.webp`. Hidden files and unsupported formats are ignored.
- Titles and slugs derive from filenames: `010-coastal-town.png` becomes the title `Coastal Town` and slug `coastal-town`.
- Deleting a source photo removes it from the manifest and state; previously generated files are retained so cached URLs do not break.
- The repository ships six CC0 sample photographs across three categories so the pipeline and viewer work out of the box.

### Output and manifest contract

For each photo the script writes four files:

```text
static/gallery/<category>/<slug>-<version>-1600.webp
static/gallery/<category>/<slug>-<version>-1600.jpg
static/gallery/<category>/<slug>-<version>-480.webp
static/gallery/<category>/<slug>-<version>-480.jpg
```

`<version>` is the first 12 hex characters of the file's SHA256 — every content change produces new filenames, which is what makes year-long caching safe.

The manifest (`src/lib/data/gallery.json`) is the contract between the script and any frontend:

```json
{
  "category": "architecture",
  "title": "Coastal Town",
  "alt": "Coastal Town in Architecture",
  "order": 10,
  "version": "6755ddf36669",
  "thumbnail": {
    "webp": "/gallery/architecture/coastal-town-6755ddf36669-480.webp?v=6755ddf36669",
    "jpg": "/gallery/architecture/coastal-town-6755ddf36669-480.jpg?v=6755ddf36669"
  }
}
```

Each item also carries `id`, the display derivative's `width`/`height`, and full-size `image` URLs. The manifest top level carries `version`, `generatedAt`, and the `categories` list with per-category counts.

### Configuration

All paths can be overridden:

```bash
python3 scripts/generate_gallery.py \
  --source photos/source \
  --output static/gallery \
  --manifest src/lib/data/gallery.json \
  --state .gallery-state.json
```

Output sizes and quality are constants near the top of [`scripts/generate_gallery.py`](scripts/generate_gallery.py):

| Setting | Default |
| --- | --- |
| Display image longest edge | 1600px |
| Thumbnail size | 480 × 480px |
| WebP quality | 82 |
| JPG quality | 88 |

### How it works

```text
Source photographs
        |
        v
Python scanner ---> SHA256 change detection
        |
        v
Pillow derivatives ---> static/gallery/<category>/
        |
        v
gallery.json manifest ---> static gallery build
                                  |
                                  v
                    Nginx / EdgeOne / any static host
```

## The gallery viewer (SvelteKit + TypeScript)

The frontend is intentionally small: `Gallery.svelte` receives the manifest as a prop and renders category filters, an ordered grid, and a lightbox. To integrate into an existing SvelteKit codebase, copy `src/lib/components/Gallery.svelte`, `src/lib/types/gallery.ts`, and the generated `src/lib/data/gallery.json`, then render `<Gallery {manifest} />` on a route.

Requires Node.js 22.17 or newer.

```bash
npm ci          # install dependencies
npm run dev     # dev server; manifest changes are picked up automatically
npm run build   # static production build into build/
npm run check   # svelte-check
```

The manifest is imported at **build time**, so after regenerating gallery data, rebuild the frontend before deploying.

## Deployment

### EdgeOne Pages (how the live demo runs)

Connect the GitHub repository in the EdgeOne Pages console; every push to `main` is built (`npm ci`, then `npm run build`, output `build/`) and published automatically.

### Docker

```bash
docker build -t demo-shelf-sveltekit-gallery:1.0.0 .
docker run --rm -p 8080:80 demo-shelf-sveltekit-gallery:1.0.0
```

The runtime container is Nginx-only; Python is only used locally when preparing gallery content.

### Any static host

Run `npm run build` and publish `build/`. The included [`docker/nginx.conf`](docker/nginx.conf) doubles as a reference Nginx configuration: SPA fallback, one-year caching for content-versioned assets, gzip, and security headers.

## Project structure

```text
.
├── scripts/
│   └── generate_gallery.py   Incremental Pillow photo pipeline (core)
├── photos/source/            Source photographs by category
├── src/
│   ├── lib/components/       Gallery grid, filters, lightbox
│   ├── lib/data/             Generated JSON manifest
│   ├── lib/types/            Shared TypeScript models
│   └── routes/               SvelteKit pages
├── static/gallery/           Generated WebP and JPG derivatives
├── docker/nginx.conf         Static hosting reference configuration
├── .github/                  CI, issue, and pull request templates
├── docs/images/              README imagery
├── Dockerfile
└── package.json
```

## Troubleshooting

**The gallery does not change after adding a photo.**
Run `npm run gallery:generate`, then rebuild the frontend — the manifest is bundled at build time.

**The Python command cannot find Pillow.**
Activate the virtual environment and run `pip install -r requirements.txt` again.

**A changed photo keeps the old image in the browser.**
Generated URLs include the checksum-derived version, so a rebuilt page requests new URLs. Hard-refresh once if the HTML itself is cached.

**Docker cannot connect to the daemon.**
Start Docker Desktop and wait until `docker info` succeeds before building.

## Contributing, security, and license

Contributions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md). For vulnerability reports, follow [SECURITY.md](SECURITY.md); please do not open public issues for sensitive reports.

The source code is licensed under the [MIT License](LICENSE). The bundled photographs are original AI-generated demo assets under CC0 1.0 (see [`photos/README.md`](photos/README.md)) — replace them with imagery you have the right to use before launching a real gallery.
