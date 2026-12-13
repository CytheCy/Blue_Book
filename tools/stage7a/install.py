"""Install pinned experimental assets outside the checkout."""
import argparse
import hashlib
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import tarfile
from concurrent.futures import ThreadPoolExecutor

HERE = Path(__file__).resolve().parent
CACHE = Path(os.environ.get("BLUE_BOOK_STAGE7A_CACHE",
                           Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "blue-book/stage7a")).resolve()
MANIFEST = json.loads((HERE / "models.json").read_text())
MODELS = MANIFEST["models"]


def download_ranges(partial, url, size, segments):
    """Fetch disjoint ranges, then append verified-size pieces in byte order."""
    offset = partial.stat().st_size if partial.exists() else 0
    width = max(8 * 1024**2, (size - offset + segments - 1) // segments)
    ranges = [(start, min(size, start + width)) for start in range(offset, size, width)]

    def fetch(bounds):
        start, end = bounds
        part = partial.with_name(f"{partial.name}.{start}-{end}.range")
        if part.exists() and part.stat().st_size == end - start:
            return part
        code = subprocess.check_output(
            ["curl", "-fL", "--silent", "--show-error", "--retry", "2", "--connect-timeout", "20",
             "--http1.1", "--speed-limit", "4096", "--speed-time", "25", "--max-time", "900",
             "--header", f"Range: bytes={start}-{end - 1}", "--max-filesize", str(end - start),
             "-o", str(part), "-w", "%{http_code}", url], text=True)
        if code != "206" or part.stat().st_size != end - start:
            raise ValueError(f"Invalid byte range for {part}")
        return part

    with ThreadPoolExecutor(max_workers=segments) as pool, partial.open("ab") as combined:
        for part in pool.map(fetch, ranges):
            with part.open("rb") as stream:
                shutil.copyfileobj(stream, combined)
            combined.flush()
            part.unlink()


def download(path, url, size, sha, segments=1):
    if not re.fullmatch(r"[0-9a-f]{64}", sha) or size <= 0:
        raise ValueError(f"Invalid SHA-256 manifest entry for {path.name}")

    def verified(candidate):
        if not candidate.is_file() or candidate.stat().st_size != size:
            return False
        with candidate.open("rb") as stream:
            return hashlib.file_digest(stream, "sha256").hexdigest() == sha

    if verified(path):
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_suffix(path.suffix + ".partial")
    # A stale or interrupted transfer may be resumed only after size and hash validation.
    complete_partial = partial.exists() and partial.stat().st_size >= size
    if complete_partial and not verified(partial):
        raise ValueError(f"Preserving a failed full-size download for inspection: {partial}")
    if not complete_partial:
        command = ["curl", "-fL", "--silent", "--show-error", "--retry", "3",
                   "--connect-timeout", "20", "--speed-limit", "4096", "--speed-time", "25",
                   "--continue-at", "-", "-o", str(partial), url]
        if segments > 1 and size >= 64 * 1024**2 and "huggingface.co" in url:
            download_ranges(partial, url, size, segments)
        else:
            subprocess.run(command, check=True)
        if not verified(partial):
            raise ValueError(f"Size or SHA-256 mismatch: {partial}")
    partial.replace(path)
    print(f"verified {path.name} ({size:,} bytes)", flush=True)


def model_dir(key):
    return CACHE / "models" / MODELS[key]["repository"] / MODELS[key]["revision"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("models", nargs="*", choices=list(MODELS))
    parser.add_argument("--jobs", type=int, default=3)
    parser.add_argument("--segments", type=int, default=1)
    args = parser.parse_args()
    if CACHE.is_relative_to(HERE.parents[1]):
        parser.error("Model cache must be outside the checkout")
    CACHE.mkdir(parents=True, exist_ok=True)
    runtime = MANIFEST["runtime"]
    archive = CACHE / Path(runtime["url"]).name
    tasks = [(archive, runtime["url"], runtime["bytes"], runtime["sha256"])]
    for key in args.models or [name for name, spec in MODELS.items() if not spec.get("optional")]:
        model = MODELS[key]
        print(f'{key}: {model["repository"]}@{model["revision"]}, {model["license"]}', flush=True)
        base = f'https://huggingface.co/{model["repository"]}/resolve/{model["revision"]}'
        tasks.extend((model_dir(key) / name, f"{base}/{name}", size, digest)
                     for name, size, digest in model["files"])
    required = sum(size for path, _, size, _ in tasks if not path.exists())
    free = shutil.disk_usage(CACHE).free
    print(f"{required:,} planned download bytes, {free:,} bytes free", flush=True)
    if free < required + 512 * 1024**2:
        parser.error("Insufficient cache space for installation")
    download(*tasks[0])
    runtime_dir = CACHE / runtime["version"]
    binary = runtime_dir / f'llama-{runtime["version"]}' / "llama-server"
    if not binary.is_file():
        from tempfile import TemporaryDirectory

        with TemporaryDirectory(prefix="runtime-", dir=CACHE) as scratch:
            staged = Path(scratch) / runtime["version"]
            staged.mkdir()
            with tarfile.open(archive) as contents:
                contents.extractall(staged, filter="data")
            staged.replace(runtime_dir)
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        list(pool.map(lambda item: download(*item, segments=args.segments), tasks[1:]))


if __name__ == "__main__":
    main()
