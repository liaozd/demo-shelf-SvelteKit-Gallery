from __future__ import annotations

import argparse
import hashlib
import json
import re
import tempfile
import unicodedata
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
SUPPORTED_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp"}
DISPLAY_SIZE = 1600
THUMBNAIL_SIZE = 480
WEBP_QUALITY = 82
JPG_QUALITY = 88


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def slugify(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", normalized.lower()).strip("-")


def humanize(value: str) -> str:
    words = re.sub(r"[_-]+", " ", value).strip()
    return words.title() if words else "Untitled"


def filename_parts(filename: str) -> tuple[int, str, str]:
    stem = Path(filename).stem
    match = re.match(r"^(\d+)[-_ ]+(.+)$", stem)
    if match:
        return int(match.group(1)), match.group(2), slugify(match.group(2)) or "photo"
    return 1_000_000, stem, slugify(stem) or "photo"


def load_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def write_json_atomic(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
        temporary_path = Path(handle.name)
    temporary_path.replace(path)


def scan_sources(source: Path) -> tuple[list[dict[str, Any]], dict[str, str]]:
    if not source.is_dir():
        raise FileNotFoundError(f"Source directory does not exist: {source}")

    entries: list[dict[str, Any]] = []
    category_names: dict[str, str] = {}
    for category_dir in sorted(path for path in source.iterdir() if path.is_dir() and not path.name.startswith(".")):
        category_id = slugify(category_dir.name)
        if not category_id:
            continue
        if category_id in category_names:
            raise ValueError(f"Category slug collision: {category_dir.name} -> {category_id}")
        category_names[category_id] = humanize(category_dir.name)

        for image_path in sorted(category_dir.iterdir()):
            if not image_path.is_file() or image_path.name.startswith("."):
                continue
            if image_path.suffix.lower() not in SUPPORTED_SUFFIXES:
                continue
            relative_path = image_path.relative_to(source).as_posix()
            order, title, slug = filename_parts(image_path.name)
            entries.append(
                {
                    "path": image_path,
                    "relative_path": relative_path,
                    "category": category_id,
                    "order": order,
                    "title": humanize(title),
                    "slug": slug,
                }
            )
    return entries, category_names


def output_paths(category: str, base: str) -> dict[str, str]:
    folder = Path(category)
    return {
        "display_webp": (folder / f"{base}-{DISPLAY_SIZE}.webp").as_posix(),
        "display_jpg": (folder / f"{base}-{DISPLAY_SIZE}.jpg").as_posix(),
        "thumbnail_webp": (folder / f"{base}-{THUMBNAIL_SIZE}.webp").as_posix(),
        "thumbnail_jpg": (folder / f"{base}-{THUMBNAIL_SIZE}.jpg").as_posix(),
    }


def save_derivatives(image_path: Path, destination: Path, paths: dict[str, str]) -> tuple[int, int]:
    with Image.open(image_path) as source_image:
        image = ImageOps.exif_transpose(source_image).convert("RGB")
        display = image.copy()
        display.thumbnail((DISPLAY_SIZE, DISPLAY_SIZE), Image.Resampling.LANCZOS)
        thumbnail = ImageOps.fit(
            image,
            (THUMBNAIL_SIZE, THUMBNAIL_SIZE),
            method=Image.Resampling.LANCZOS,
            centering=(0.5, 0.5),
        )

        display_webp = destination / paths["display_webp"]
        display_jpg = destination / paths["display_jpg"]
        thumbnail_webp = destination / paths["thumbnail_webp"]
        thumbnail_jpg = destination / paths["thumbnail_jpg"]
        for path in (display_webp, display_jpg, thumbnail_webp, thumbnail_jpg):
            path.parent.mkdir(parents=True, exist_ok=True)

        display.save(display_webp, "WEBP", quality=WEBP_QUALITY, method=6)
        display.save(display_jpg, "JPEG", quality=JPG_QUALITY, optimize=True, progressive=True)
        thumbnail.save(thumbnail_webp, "WEBP", quality=WEBP_QUALITY, method=6)
        thumbnail.save(thumbnail_jpg, "JPEG", quality=JPG_QUALITY, optimize=True, progressive=True)
        return display.width, display.height


def public_url(path: str, version: str) -> str:
    return f"/gallery/{path}?v={version}"


def generate(source: Path, destination: Path, manifest_path: Path, state_path: Path) -> tuple[int, int, int]:
    entries, category_names = scan_sources(source)
    previous_state = load_json(state_path, {"version": 1, "files": {}})
    previous_files = previous_state.get("files", {})
    next_files: dict[str, Any] = {}
    items: list[dict[str, Any]] = []
    processed = 0
    skipped = 0

    for entry in entries:
        image_path: Path = entry["path"]
        relative_path: str = entry["relative_path"]
        size = image_path.stat().st_size
        checksum = sha256_file(image_path)
        version = checksum[:12]
        base = f"{entry['slug']}-{version}"
        paths = output_paths(entry["category"], base)
        previous = previous_files.get(relative_path)
        outputs_exist = all((destination / path).is_file() for path in paths.values())
        unchanged = (
            previous
            and previous.get("size") == size
            and previous.get("sha256") == checksum
            and previous.get("outputs") == paths
            and outputs_exist
        )

        if unchanged:
            width = previous["width"]
            height = previous["height"]
            skipped += 1
        else:
            width, height = save_derivatives(image_path, destination, paths)
            processed += 1

        next_files[relative_path] = {
            "size": size,
            "sha256": checksum,
            "outputs": paths,
            "width": width,
            "height": height,
        }
        category_name = category_names[entry["category"]]
        items.append(
            {
                "id": f"{entry['category']}-{base}",
                "category": entry["category"],
                "title": entry["title"],
                "alt": f"{entry['title']} in {category_name}",
                "order": entry["order"],
                "width": width,
                "height": height,
                "version": version,
                "thumbnail": {
                    "webp": public_url(paths["thumbnail_webp"], version),
                    "jpg": public_url(paths["thumbnail_jpg"], version),
                },
                "image": {
                    "webp": public_url(paths["display_webp"], version),
                    "jpg": public_url(paths["display_jpg"], version),
                },
            }
        )

    counts = Counter(item["category"] for item in items)
    categories = [
        {"id": category_id, "name": category_names[category_id], "count": counts[category_id]}
        for category_id in sorted(category_names, key=lambda value: category_names[value].casefold())
        if counts[category_id]
    ]
    category_order = {category["id"]: index for index, category in enumerate(categories)}
    items.sort(key=lambda item: (category_order[item["category"]], item["order"], item["title"].casefold()))

    manifest = {
        "version": 1,
        "generatedAt": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "categories": categories,
        "items": items,
    }
    write_json_atomic(manifest_path, manifest)
    write_json_atomic(state_path, {"version": 1, "files": next_files})
    return processed, skipped, len(items)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate static gallery images and manifest.")
    parser.add_argument("--source", type=Path, default=ROOT / "photos" / "source")
    parser.add_argument("--output", type=Path, default=ROOT / "static" / "gallery")
    parser.add_argument("--manifest", type=Path, default=ROOT / "src" / "lib" / "data" / "gallery.json")
    parser.add_argument("--state", type=Path, default=ROOT / ".gallery-state.json")
    args = parser.parse_args()

    processed, skipped, total = generate(args.source, args.output, args.manifest, args.state)
    print(f"Gallery updated: {total} items ({processed} processed, {skipped} unchanged).")


if __name__ == "__main__":
    main()
