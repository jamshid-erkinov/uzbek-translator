"""Measure a translator on 500 news sentences of NTREX, translated by people. A CPU is enough, about two minutes.

    python train/score.py          # the model of the site (after python fetch.py); adds "cut" to model/report.json
"""
import json
import os
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from backend.words import clean  # noqa: E402

RAW = ROOT / "data" / "raw"
BASE = "facebook/nllb-200-distilled-600M"
NAMES = {"uz": "uzn_Latn", "en": "eng_Latn"}
URL = "https://huggingface.co/datasets/davidstap/NTREX/resolve/fd20d54141b6da952d5c68a2989472892489da0f/data/"
FILES = {"uz": "uzb_Latn/newstest2019-ref.uzb.txt", "en": "eng_Latn/newstest2019-ref.eng.txt"}


def test_set(size=500):
    texts = {}
    for language, name in FILES.items():
        path = RAW / Path(name).name
        if not path.exists():
            RAW.mkdir(parents=True, exist_ok=True)
            urllib.request.urlretrieve(URL + name, path)
        texts[language] = [clean(line) for line in path.read_text(encoding="utf-8").splitlines()[:size]]
    return texts


def runner(folder, words):
    """translate(list of sentences, from, to) with a CTranslate2 model and a tokenizer.json"""
    os.environ.setdefault("CT2_USE_MKL", "0")
    import ctranslate2
    from tokenizers import Tokenizer
    tokenizer = Tokenizer.from_file(str(words))
    tokenizer.no_truncation()
    tokenizer.no_padding()
    model = ctranslate2.Translator(str(folder), device="cpu", compute_type="int8", intra_threads=4)

    def translate(texts, source, target):
        parts = [[NAMES[source], *tokenizer.encode(t, add_special_tokens=False).tokens[:94], "</s>"] for t in texts]
        found = model.translate_batch(parts, target_prefix=[[NAMES[target]]] * len(texts), max_batch_size=16, beam_size=1, max_decoding_length=128)
        return [clean("".join(f.hypotheses[0][1:]).replace("▁", " ").strip()) for f in found]
    return translate


def marks(got, want):
    """BLEU counts equal words and phrases, chrF counts equal pieces of words: it is fairer to Uzbek with its long endings"""
    import sacrebleu
    return {"bleu": sacrebleu.corpus_bleu(got, [want]).score, "chrf": sacrebleu.corpus_chrf(got, [want]).score}


def both(folder, words):
    test, translate = test_set(), runner(folder, words)
    return {"uz_en": marks(translate(test["uz"], "uz", "en"), test["en"]), "en_uz": marks(translate(test["en"], "en", "uz"), test["uz"])}


def main():
    folder = ROOT / "model" / "download" / "ct2"
    path = ROOT / "model" / "report.json"
    report = json.loads(path.read_text())
    report["facts"]["cut"] = both(folder, ROOT / "model" / "tokenizer.json")
    report["facts"]["cut_mb"] = (folder / "model.bin").stat().st_size / 1e6
    report["facts"]["cut_words"] = len(json.loads((folder / "shared_vocabulary.json").read_text()))
    path.write_text(json.dumps(report, indent=1))
    print(json.dumps(report["facts"], indent=1))


if __name__ == "__main__":
    main()
