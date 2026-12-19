"""Reproducible archives, using the Python standard library."""
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

root = Path(__file__).resolve().parent
out = Path.cwd() / "outputs"
out.mkdir(exist_ok=True)
files = ["__init__.py","config.json","config.md","manifest.json","theme.css","decks.css",
         "decks.js","toolbar.js","dashboard.js","dashboard.css","tools.py","LICENSE", *(f"art/{i}.svg" for i in range(20))]

def pack(name, base, paths):
    with ZipFile(out / name, "w") as archive:
        for path in paths:
            data = (base / path).read_bytes()
            archive.writestr(ZipInfo(path), data, compress_type=ZIP_DEFLATED)
    with ZipFile(out / name) as archive:
        assert archive.testzip() is None

title = json.loads((root / "addon/manifest.json").read_text())["name"]
stem = title.replace(" ", "-") + "-1.3.0"
pack(stem + ".ankiaddon", root / "addon", files)
pack(stem + "-source.zip", root,
     ["addon/"+name for name in files]+["build.py","README.md","smoke.py","features.py","benchmark.py","interactions.py"])
