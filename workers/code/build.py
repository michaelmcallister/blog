"""Build the code.sknk.ws static site with verified Go release assets."""

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
# Keep these release binaries paired with their compatible Go runtime.
DEMOS = {
    "conway": ("v0.1", "5ea456b182bd22bfc693689883f55c9a4b7c002a35b08e7f671dd19dd98c9c5c"),
    "demo": ("v0.1", "9a8680b3dc84e33b23cd9cfa78147600ac46f8fa09cd0e0289842444731e48f4"),
    "doomfire": ("v0.1", "ee2fe84dd7d047bad7c86547e29ab45b84a0243086ef95f1d4647753ffb0b73c"),
}
GO = "https://raw.githubusercontent.com/golang/go/go1.21.6"
RUNTIME = {
    "wasm_exec.js": (f"{GO}/misc/wasm/wasm_exec.js", "45ce9dfe7211247544ab6f4268eb8cb5b6f3d5ae602dc3b51447b7eada99c229"),
    "LICENSE-Go.txt": (f"{GO}/LICENSE", "2d36597f7117c38b006835ae7f537487207d8ec407aa9d9980794b2030cbc067"),
}


def download(destination, url, digest):
    subprocess.run([
        "curl", "-fsSL", "--proto", "=https", "--retry", "3", "--max-time", "90",
        "--output", str(destination), url,
    ], check=True)
    if sha256(destination.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected SHA-256 for {destination.name}")


def build():
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        site = Path(tmp)
        template = (ROOT / "demo.html").read_text()
        files = RUNTIME.copy()
        links = []
        redirects = []
        for name, (version, digest) in DEMOS.items():
            url = f"https://github.com/michaelmcallister/{name}/releases/download/{version}/main.wasm"
            files[f"{name}.wasm"] = (url, digest)
            (site / f"{name}.html").write_text(template.replace("{{demo}}", name))
            redirects.append(f"/{name}/wasm /{name}.wasm 200")
            links.append(f'<li><a href="/{name}">{name}</a></li>')

        with ThreadPoolExecutor(max_workers=5) as pool:
            jobs = [pool.submit(download, site / filename, *spec) for filename, spec in files.items()]
            for job in jobs:
                job.result()

        (site / "_redirects").write_text("\n".join(redirects) + "\n")
        (site / "index.html").write_text(
            '<!doctype html><meta charset="utf-8"><title>Code demos</title>'
            '<h1>Code demos</h1><ul>' + "".join(links) + "</ul>\n"
        )
        dist = ROOT / "dist"
        if dist.exists():
            shutil.rmtree(dist)
        site.rename(dist)


if __name__ == "__main__":
    build()
