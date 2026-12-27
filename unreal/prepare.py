"""Recreate Cairn's PBR inputs from the locked CC0 source list.

Only an explicit --download permits network access. The default and --offline
read local originals. Pin input bytes before opening them in a decoder.
"""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent / "tools" / "court"
LOCK = HERE / "Maps"


def fetch(url):
    parsed = urlsplit(url)
    if parsed.scheme != "https" or parsed.hostname not in ("dl.polyhaven.org", "api.polyhaven.com"):
        raise ValueError(f"Unexpected asset URL {url}")
    req = Request(url, headers={"User-Agent": "Lantern-Cairn/1.0 (local CC0 game asset build)"})
    with urlopen(req, timeout=90) as response:
        return response.read()


def source_urls(name, model, sky=False, resolution='1k'):
    data = json.loads(fetch("https://api.polyhaven.com/files/" + name))
    if sky:
        return {name + ".hdr": data["hdri"]["4k"]["hdr"]["url"]}
    if model:
        gltf = data["gltf"][resolution]["gltf"]
        urls = {name + ".gltf": gltf["url"]}
        for relative, entry in gltf["include"].items():
            # Use only the basename as a lookup key, never for local routing.
            urls[Path(relative).name] = entry["url"]
        return urls
    maps = {}
    for key in ("Diffuse", "nor_gl", "Rough", "AO", "Displacement"):
        channel = "coll1" if name == "leather_red_02" and key == "Diffuse" else key
        jpg = data.get(channel, {}).get(resolution, {}).get("jpg")
        if jpg:
            maps[key + ".jpg"] = jpg["url"]
    return maps


def inputs(record, cache, download, sky=False):
    name = record["name"]
    model = not sky and 12 <= record["id"] <= 16
    expected = {name + ".hdr": record["sha256"]} if sky else record["inputs"]
    folder = cache / name
    urls = None
    found = {}
    for file, sha in expected.items():
        local = folder / "textures" / file if model and file.endswith(".jpg") else folder / file
        if not local.resolve().is_relative_to(cache.resolve()) or Path(file).name != file:
            raise ValueError(f"Invalid local file {file}")
        if local.is_file():
            data = local.read_bytes()
        else:
            if not download:
                raise FileNotFoundError(f"Missing {local}. Supply the cache or use --download.")
            if urls is None:
                urls = source_urls(name, model, sky, record.get("resolution", "1k"))
            data = fetch(urls[file])
        if hashlib.sha256(data).hexdigest() != sha:
            raise ValueError(f"Original changed or incomplete, expected {sha} for {local}")
        if not local.exists():
            local.parent.mkdir(parents=True, exist_ok=True)
            local.write_bytes(data)
        found[file] = local
    return found


def read(path, flags=cv2.IMREAD_COLOR):
    image = cv2.imdecode(np.frombuffer(path.read_bytes(), np.uint8), flags)
    if image is None:
        raise ValueError(f"Could not decode {path}")
    return image


def write(path, image):
    quality = [cv2.IMWRITE_JPEG_QUALITY, 96] if path.suffix == ".jpg" else []
    ok, encoded = cv2.imencode(path.suffix, image, quality)
    if not ok:
        raise OSError(f"Could not encode {path}")
    path.write_bytes(encoded.tobytes())


def pack(index, sources, output):
    def find(tag):
        return next((path for name, path in sources.items() if tag in name), None)

    model = 12 <= index <= 16
    diffuse = find("_diff_") if model else sources["Diffuse.jpg"]
    normal = read(find("_nor_gl_") if model else sources["nor_gl.jpg"])
    normal[:, :, 1] = 255 - normal[:, :, 1]
    stem = f"T_{index:02d}_"
    # Some fabric channels differ by one scan line or have a non-power-of-two
    # extent. Fit the whole tile to the nearest mip-friendly dimensions without
    # cropping the repeating edges or reducing all fabrics to 1024.
    target = tuple(1 << round(np.log2(x)) for x in normal.shape[1::-1])
    albedo = read(diffuse)
    if normal.shape[1::-1] != target:
        normal = cv2.resize(normal, target, interpolation=cv2.INTER_CUBIC)
    if albedo.shape[1::-1] != target:
        write(output / (stem + "A.jpg"), cv2.resize(albedo, target, interpolation=cv2.INTER_CUBIC))
    else:
        shutil.copyfile(diffuse, output / (stem + "A.jpg"))
    write(output / (stem + "N.png"), normal)
    # OpenCV uses BGR. The shader reads occlusion, roughness, height in RGB.
    mask = np.empty_like(normal)
    mask[:] = [118, 179, 238]

    def channel(path, dst, src=0):
        if path:
            plane = read(path)[:, :, src]
            mask[:, :, dst] = cv2.resize(plane, normal.shape[1::-1], interpolation=cv2.INTER_AREA)

    if model:
        channel(find("_arm_"), 2, 2)
        channel(find("_arm_"), 1, 1)
        channel(find("_rough_"), 1)
    else:
        channel(sources.get("AO.jpg"), 2)
        channel(sources["Rough.jpg"], 1)
        channel(sources["Displacement.jpg"], 0)
    write(output / (stem + "R.png"), mask)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=HERE / "haven")
    parser.add_argument("--output", type=Path, default=LOCK)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--download", action="store_true")
    mode.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    materials = json.loads((LOCK / "sources.json").read_text(encoding="utf8"))
    sky = json.loads((LOCK / "sky.json").read_text(encoding="utf8"))
    if [r["id"] for r in materials] != list(range(36)):
        raise ValueError("Surface indices must match the Cairn material table")
    for item in materials:
        files = inputs(item, args.cache, args.download)
        pack(item["id"], files, out)
        print(item["id"], item["name"], len(files), flush=True)
    hdr = next(iter(inputs(sky, args.cache, args.download, sky=True).values()))
    rgb = read(hdr, cv2.IMREAD_UNCHANGED)
    luma = rgb[:, :, 0] * .0722 + rgb[:, :, 1] * .7152 + rgb[:, :, 2] * .2126
    encoded = np.round(np.clip((np.log2(luma.clip(.25, 16.)) + 2) / 6., 0, 1) * 255).astype(np.uint8)
    write(out / "T_Sky_R.png", np.repeat(encoded[:, :, None], 3, 2))
    data = TOOLS / "data"
    shutil.copyfile(data / "Salt.json", out / "Salt.json")
    if out != LOCK:
        for file in ("sources.json", "sky.json"):
            shutil.copyfile(LOCK / file, out / file)
    subprocess.run([sys.executable, str(TOOLS / "catchment.py"), str(data), str(out)], check=True)
    print("36 material sets, sky and terrain lookup ready in", out)


if __name__ == "__main__":
    main()
