"""Downloads the translator (623 MB) from Hugging Face and cuts it to the words of Uzbek and English. Run it once:   python fetch.py

NLLB knows 200 languages, and its table of word parts takes 262 MB of memory. keep.txt.gz lists the rows that Uzbek and English
texts use (train/vocabulary.py made it). The other rows are left out, the rest of the model is copied as it is.
"""
import gzip
import hashlib
import json
import struct
import time
import urllib.request
from pathlib import Path

URL = "https://huggingface.co/Jamshidbek0722/uzbek-translator/resolve/e537c15c2ae5276ac8367ee116f68df388894599/ct2/"   # one fixed version
SHA = "faa5f5e45ef2ee7dac6c621d141365edfe63cb936fb2c7f1475dd06c34e2c80b"
ROOT = Path(__file__).resolve().parent
FOLDER = ROOT / "model" / "download"
WORDS = 256206


def rows():
    return [int(i) for i in gzip.decompress((ROOT / "keep.txt.gz").read_bytes()).split()]


def get(name, sha=None):
    path = FOLDER / ("full-" + name)
    for pause in (0, 10, 30, 60, 120, 120):   # Hugging Face sometimes asks to wait
        time.sleep(pause)
        try:
            urllib.request.urlretrieve(URL + name, path)
        except OSError as error:
            print(name, error)
            continue
        with open(path, "rb") as f:
            if not sha or hashlib.file_digest(f, "sha256").hexdigest() == sha:
                return path
    raise SystemExit(f"{name} did not download, try again later")


def cut(source, target, keep):
    """Copies a CTranslate2 model file. A table with one row per word keeps only the chosen rows."""
    with open(source, "rb") as f, open(target, "wb") as out:
        def number(kind):
            raw = f.read(struct.calcsize(kind))
            out.write(raw)
            return struct.unpack(kind, raw)[0]

        def text():
            out.write(f.read(number("<H")))

        number("<I")
        text()
        number("<I")
        for _ in range(number("<I")):
            text()
            size = number("B")
            shape = struct.unpack(f"<{size}I", f.read(4 * size))
            kind, length = f.read(1), struct.unpack("<I", f.read(4))[0]
            table = f.read(length)
            if shape and shape[0] == WORDS:
                row = length // WORDS
                table, shape = b"".join(table[i * row:(i + 1) * row] for i in keep), (len(keep), *shape[1:])
            out.write(struct.pack(f"<{size}I", *shape) + kind + struct.pack("<I", len(table)) + table)
        out.write(f.read())


def main():
    folder = FOLDER / "ct2"
    keep = rows()
    names = folder / "shared_vocabulary.json"
    if names.exists() and len(json.loads(names.read_text())) == len(keep):
        return print(folder, "is ready")
    folder.mkdir(parents=True, exist_ok=True)
    full = get("model.bin", SHA)
    words = json.loads(get("shared_vocabulary.json").read_text())
    (folder / "config.json").write_bytes(get("config.json").read_bytes())
    cut(full, folder / "model.bin", keep)
    names.write_text(json.dumps([words[i] for i in keep], ensure_ascii=False))   # last: it says that the rest is complete
    for path in FOLDER.glob("full-*"):
        path.unlink()
    print(folder, round((folder / "model.bin").stat().st_size / 1e6), "MB")


if __name__ == "__main__":
    main()
