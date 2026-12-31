"""Which of the 256,206 word parts of NLLB do Uzbek and English need? Writes keep.txt.gz and the small model/tokenizer.json.

    python train/vocabulary.py     # about 600 MB of texts, ten minutes on a CPU

A part stays if it appears at least once in 240,000 texts: Uzbek Wikipedia and simple English Wikipedia (CC BY-SA), Uzbek news
(MLDataScientist, CC BY 4.0), AG News. A word with a part that is gone is still read, cut into smaller parts.
"""
import gzip
import json
import string
import sys
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq
from huggingface_hub import hf_hub_download
from tokenizers import Tokenizer

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from backend.words import clean  # noqa: E402

TEXTS = [("wikimedia/wikipedia", "20231101.uz/train-00000-of-00001.parquet", 80000, 3000),
         ("wikimedia/wikipedia", "20231101.simple/train-00000-of-00001.parquet", 60000, 3000),
         ("fancyzhx/ag_news", "data/train-00000-of-00001.parquet", 60000, 1000),
         ("MLDataScientist/Uzbek_news_dataset", "data/train-00000-of-00003.parquet", 40000, 2000)]
WORDS = 256206


def count(tokenizer):
    seen = np.zeros(WORDS, np.int64)
    for repo, name, texts, letters in TEXTS:
        done = 0
        for part in pq.ParquetFile(hf_hub_download(repo, name, repo_type="dataset")).iter_batches(2000, columns=["text"]):
            batch = [clean(t[:letters]) for t in part.column(0).to_pylist() if t]
            for e in tokenizer.encode_batch(batch, add_special_tokens=False):
                np.add.at(seen, e.ids, 1)
            done += len(batch)
            if done >= texts:
                break
        print(repo, name, done, "texts,", int((seen > 0).sum()), "parts so far")
    return seen


def steps(word, rank):
    """All parts that BPE makes on the way from single letters to this part"""
    parts, made = list(word), set(word)
    while len(parts) > 1:
        i = min(range(len(parts) - 1), key=lambda k: rank.get((parts[k], parts[k + 1]), 1e9))
        if (parts[i], parts[i + 1]) not in rank:
            break
        parts[i:i + 2] = [parts[i] + parts[i + 1]]
        made.add(parts[i])
    return made


def small_tokenizer(full, seen):
    """The same tokenizer with fewer parts. Ids stay as in NLLB: the translator is asked with words, not with ids."""
    model = full["model"]
    ids, rank = model["vocab"], {tuple(m): i for i, m in enumerate(model["merges"])}
    names = {i: w for w, i in ids.items()}
    special = {t["id"]: t["content"] for t in full["added_tokens"]}
    keep = {names[i] for i in np.flatnonzero(seen) if i in names and i not in special}
    keep |= {c for c in string.printable + "«»–—…№°€£" if c in ids}
    keep = set().union(*(steps(w, rank) for w in keep)) & set(ids)
    vocab = {w: i for w, i in ids.items() if w in keep or w in ("<s>", "<pad>", "</s>", "<unk>")}
    model["vocab"], model["merges"] = vocab, [m for m in model["merges"] if m[0] in keep and m[1] in keep and m[0] + m[1] in keep]
    wanted = {"<s>", "<pad>", "</s>", "<unk>", "uzn_Latn", "eng_Latn"}
    full["added_tokens"] = [t for t in full["added_tokens"] if t["content"] in wanted]
    full["post_processor"] = full["truncation"] = full["padding"] = None   # the app adds the language itself
    return full, sorted(set(vocab.values()) | {i for i, w in special.items() if w in wanted})


def main():
    path = hf_hub_download("Jamshidbek0722/uzbek-translator", "tokenizer/tokenizer.json", revision="e537c15c2ae5276ac8367ee116f68df388894599")
    tokenizer = Tokenizer.from_file(path)
    tokenizer.no_truncation()
    tokenizer.no_padding()
    small, keep = small_tokenizer(json.loads(Path(path).read_text()), count(tokenizer))
    (ROOT / "model" / "tokenizer.json").write_text(json.dumps(small, ensure_ascii=False, separators=(",", ":")))
    (ROOT / "keep.txt.gz").write_bytes(gzip.compress(" ".join(map(str, keep)).encode(), mtime=0))
    print(len(keep), "of", WORDS, "word parts stay")


if __name__ == "__main__":
    main()
