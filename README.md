# Frame — Static Photo Gallery

A polished, manifest-driven photo gallery built with **SvelteKit**, **TypeScript**, **Python**, **Pillow**, **Docker**, and **Nginx**. It pairs a responsive static frontend with an incremental image-processing pipeline, so new photographs can be added without manually resizing or rewriting the site.

[![CI](https://github.com/liaozd/demo-shelf-SvelteKit-Gallery/actions/workflows/ci.yml/badge.svg)](https://github.com/liaozd/demo-shelf-SvelteKit-Gallery/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-2f6f4e.svg)](LICENSE)
[![SvelteKit](https://img.shields.io/badge/SvelteKit-3.x-ff3e00)](https://svelte.dev/docs/kit)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776ab)](https://www.python.org/)
[![Docker](https://img.shields.io/badge/Docker-ready-2496ed)](Dockerfile)

![Frame gallery preview](docs/images/gallery-preview.png)

## Highlights

- Static SvelteKit site that runs on any basic web server
- One-level categories with manifest-defined image ordering
- Responsive gallery grid and accessible native lightbox
- WebP delivery with JPG fallback through `<picture>`
- 1600px display derivatives and 480px square thumbnails
- SHA256-based incremental processing for new or modified source files
- Content-versioned image URLs for safe long-lived caching
- Multi-stage Docker build with an Nginx-only runtime image
- Six bundled sample photographs across three collections

## Quick start with Docker

The fastest way to view the complete demo:

```bash
docker build -t demo-shelf-sveltekit-gallery:1.0.0 .
docker run --rm -p 8080:80 demo-shelf-sveltekit-gallery:1.0.0
```

Open <http://localhost:8080>.

The runtime container only serves static files. Python is used locally when preparing or updating gallery content.

## Local development

Requirements:

- Node.js 22.17 or newer
- npm
- Python 3.10 or newer, only when generating gallery content

Install the frontend dependencies and start Vite:

```bash
npm ci
npm run dev
```

Open the URL printed by Vite, usually <http://localhost:5173>.

Production checks:

```bash
npm run check
npm run build
npm run preview
```

The production site is written to `build/`.

## Adding or updating photographs

### 1. Install the Python dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows, activate the environment with `.venv\Scripts\Activate.ps1`.

### 2. Add source files

Place original photographs in one-level category folders:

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

Rules:

- Each immediate subfolder becomes one category.
- A numeric filename prefix controls ordering inside that category.
- Files without a numeric prefix are placed after numbered files.
- Supported inputs are `.jpg`, `.jpeg`, `.png`, and `.webp`.
- Hidden files and unsupported formats are ignored.

The generator derives titles and slugs from filenames. For example, `010-coastal-town.png` becomes the title `Coastal Town` and a URL slug beginning with `coastal-town`.

### 3. Generate the gallery

```bash
npm run gallery:generate
```

Equivalent direct command:

```bash
python3 scripts/generate_gallery.py
```

The generator:

1. Scans `photos/source/<category>/`.
2. Reads each image's path, size, and SHA256 checksum.
3. Skips files whose path, size, checksum, and outputs are unchanged.
4. Applies EXIF orientation and converts input pixels to RGB.
5. Creates display and square thumbnail derivatives in WebP and JPG.
6. Writes `src/lib/data/gallery.json`.
7. Records incremental state in `.gallery-state.json`.

A typical run looks like:

```text
Gallery updated: 6 items (2 processed, 4 unchanged).
```

If a source image is deleted, it is removed from the active manifest and state. Previously generated files are intentionally retained so cached URLs do not break.

### 4. Rebuild the frontend

The manifest is imported at build time, so rebuild after changing gallery content:

```bash
npm run build
```

When running the Vite development server, the updated manifest is picked up automatically.

## Custom paths

All default paths can be overridden:

```bash
python3 scripts/generate_gallery.py \
  --source photos/source \
  --output static/gallery \
  --manifest src/lib/data/gallery.json \
  --state .gallery-state.json
```

Image output sizes and quality are constants near the top of [`scripts/generate_gallery.py`](scripts/generate_gallery.py):

| Setting | Default |
| --- | --- |
| Display image longest edge | 1600px |
| Thumbnail size | 480 × 480px |
| WebP quality | 82 |
| JPG quality | 88 |

## How it works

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
gallery.json manifest ---> SvelteKit static build
                                  |
                                  v
                            Nginx / static host
```

The JSON manifest is the contract between the image pipeline and the frontend. Each item includes its category, title, alternative text, display dimensions, content version, thumbnail URLs, and full-size image URLs.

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

The frontend preserves manifest order and filters items by their category. Generated filenames include a checksum-derived version, which allows Nginx to cache gallery assets for one year without serving stale content after an image changes.

## Project structure

```text
.
├── .github/                  Issue, pull request, and CI configuration
├── docs/images/              README and release imagery
├── docker/nginx.conf         Static hosting, caching, and security headers
├── photos/source/            Original sample photographs by category
├── scripts/
│   └── generate_gallery.py   Incremental Pillow image pipeline
├── src/
│   ├── lib/components/        Gallery grid, filters, and lightbox
│   ├── lib/data/              Generated JSON manifest
│   ├── lib/types/             Shared TypeScript models
│   └── routes/                SvelteKit pages
├── static/gallery/            Generated WebP and JPG derivatives
├── .dockerignore
├── .gitignore
├── Dockerfile
├── LICENSE
├── package.json
├── requirements.txt
├── tsconfig.json
└── vite.config.ts
```

## Deployment

### Docker

The included multi-stage Dockerfile installs the frontend dependencies, builds the static site, and copies only the result into an Nginx runtime image.

```bash
docker build -t demo-shelf-sveltekit-gallery:1.0.0 .
docker run -d --name frame-gallery -p 8080:80 demo-shelf-sveltekit-gallery:1.0.0
```

The container exposes port `80` and includes a health check.

### Any static host

Run:

```bash
npm run build
```

Publish the contents of `build/` to Netlify, Vercel, Cloudflare Pages, GitHub Pages, S3, or another static host. No server-side runtime is required.

The included Nginx configuration provides:

- SPA fallback to `index.html`
- One-year caching for content-versioned assets
- Gzip compression for text assets
- `X-Content-Type-Options` and `Referrer-Policy` headers

## Accessibility and browser support

The gallery includes semantic landmarks, keyboard-operable filters, a native modal lightbox, visible focus states, alternative text, and reduced-motion support. It targets current versions of Chrome, Firefox, Safari, and Edge.

## Troubleshooting

**The gallery does not change after adding a photo.**

Run `npm run gallery:generate`, then restart or rebuild the frontend. The manifest is bundled at build time.

**The Python command cannot find Pillow.**

Activate the virtual environment and run `pip install -r requirements.txt` again.

**A changed photo keeps the old image in the browser.**

Generated URLs include the checksum-derived content version, so a rebuilt page should request the new URL. Hard-refresh once if the HTML itself is cached.

**Docker cannot connect to the daemon.**

Start Docker Desktop and wait until `docker info` succeeds before building.

## Contributing and security

Contributions, bug reports, and documentation improvements are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

For vulnerability reports, follow [SECURITY.md](SECURITY.md). Please do not open a public issue for sensitive security reports.

## License and sample content

The source code is licensed under the [MIT License](LICENSE).

The bundled photographs are original AI-generated demo assets included only to showcase the gallery. They are provided under CC0 1.0 as described in [`photos/README.md`](photos/README.md). Replace them with imagery you have the right to use before launching a real portfolio or commercial gallery.
