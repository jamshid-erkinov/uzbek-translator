"""Uzbek - English translator. API and page.   uvicorn backend.app:app"""
import asyncio
import json
import os
from functools import lru_cache
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.concurrency import run_in_threadpool
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .words import clean, latin, sentences

ROOT = Path(__file__).resolve().parent.parent
MEMORY_MB = 475   # measured, with the model in memory
SHOW = [16, 26, 17, 2]   # sentences of the test on the page
NAMES = {"uz": "uzn_Latn", "en": "eng_Latn"}
app = FastAPI(title="Uzbek - English translator")
one_at_a_time = asyncio.Lock()


async def work(function, *args):
    """The model runs in a thread, one visitor at a time. The website puts its own version here, shared by all its apps."""
    async with one_at_a_time:
        return await run_in_threadpool(function, *args)


class Text(BaseModel):
    text: str = Field(min_length=1, max_length=600)
    source: Literal["uz", "en"] = "uz"


@lru_cache(maxsize=1)
def report_data():
    report = json.loads((ROOT / "model" / "report.json").read_text())
    examples = json.loads((ROOT / "model" / "examples.json").read_text())
    facts = report["facts"]
    for part, name in ((facts, ""), (facts["base"], "base_")):   # one flat list of numbers for the texts of the page
        facts = facts | {f"{name}{way}_{mark}": value for way in ("uz_en", "en_uz") for mark, value in part[way].items()}
    return report | {"facts": facts, "examples": [{"uz": clean(examples[i]["uz"]), "en": clean(examples[i]["en"])} for i in SHOW]}


@lru_cache(maxsize=1)
def model():
    os.environ.setdefault("CT2_USE_MKL", "0")   # MKL keeps a second copy of the weights while loading: 830 MB instead of 500
    import ctranslate2
    from tokenizers import Tokenizer
    folder = ROOT / "model" / "download" / "ct2"
    if not (folder / "shared_vocabulary.json").exists():
        raise HTTPException(503, "The model is not here yet: python fetch.py")
    translator = ctranslate2.Translator(str(folder), device="cpu", compute_type="int8", intra_threads=2)
    return translator, Tokenizer.from_file(str(ROOT / "model" / "tokenizer.json"))


def translate(texts, source, target):
    """A list of single sentences -> their translations"""
    translator, tokenizer = model()
    limit = report_data()["max_len"] - 2
    words = [[NAMES[source], *tokenizer.encode(clean(t), add_special_tokens=False).tokens[:limit], "</s>"] for t in texts]
    found = translator.translate_batch(words, target_prefix=[[NAMES[target]]] * len(texts), max_batch_size=8, beam_size=1,
                                       max_decoding_length=128, disable_unk=True)
    return [clean("".join(f.hypotheses[0][1:]).replace("▁", " ").strip()) for f in found]


def read(text, source):
    paragraphs = sentences(latin(text) if source == "uz" else text)
    done = iter(translate([s for p in paragraphs for s in p], source, "en" if source == "uz" else "uz"))
    return {"text": "\n".join(" ".join(next(done) for _ in p) for p in paragraphs)}


@app.get("/api/report")
async def report():
    return report_data()


@app.get("/api/ready")
async def ready():
    return {"ready": model.cache_info().currsize > 0}


@app.post("/api/translate")
async def answer(body: Text):
    if not body.text.strip():
        raise HTTPException(422, "empty")
    return await work(read, body.text.strip(), body.source)


app.mount("/", StaticFiles(directory=ROOT / "static", html=True))
