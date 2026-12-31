"""Teach NLLB more Uzbek with LoRA. It was run on a Kaggle GPU (T4), about 40 minutes; the results are in model/report.json.

    pip install -r requirements-train.txt
    python train/train.py          # needs a GPU; writes data/raw/ct2 and data/raw/report.json

The result is almost the same as the released NLLB: 5,952 clean pairs are too few to teach it something new.
train/score.py measures the finished model on a CPU, train/vocabulary.py makes it smaller for the site.

Data: training pairs from NLLB (slone/nllb-200-10M-sample, ODC-BY); test NTREX (CC BY-SA 4.0). Model NLLB-200 600M, CC BY-NC 4.0.
"""
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from train.score import BASE, NAMES, RAW, both, test_set  # noqa: E402

MAX_LEN, SIZE, EPOCHS = 96, 12, 3


def pairs(held, most=30000):
    """Uzbek and English sentences that mean the same; the program that found them on the web makes mistakes too"""
    import pyarrow.compute as pc
    import pyarrow.dataset as pds
    from huggingface_hub import snapshot_download
    folder = snapshot_download("slone/nllb-200-10M-sample", repo_type="dataset", allow_patterns="data/*")
    uz, en = NAMES["uz"], NAMES["en"]
    keep = ((pc.field("lang1") == uz) & (pc.field("lang2") == en)) | ((pc.field("lang1") == en) & (pc.field("lang2") == uz))
    found = []
    for r in pds.dataset(folder + "/data", format="parquet").to_table(filter=keep).to_pylist():
        a, b = (r["text1"], r["text2"]) if r["lang1"] == uz else (r["text2"], r["text1"])
        if a not in held and b not in held and 2 < len(a.split()) < 60 and 2 < len(b.split()) < 60:
            found.append((a, b))
    random.shuffle(found)
    return found[:most]


def fit(tokenizer, model, found):
    """LoRA: NLLB itself stays as it is, small tables of size 16 are added to its attention and only they learn"""
    import torch
    from peft import LoraConfig, get_peft_model
    from transformers import get_linear_schedule_with_warmup
    model = get_peft_model(model, LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05, target_modules=["q_proj", "k_proj", "v_proj", "out_proj"]))
    batches = []
    for source, target, part in (("uz", "en", found), ("en", "uz", [(b, a) for a, b in found])):
        batches += [(NAMES[source], NAMES[target], part[i:i + SIZE]) for i in range(0, len(part), SIZE)]
    optimizer = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=3e-4)
    schedule = get_linear_schedule_with_warmup(optimizer, 100, EPOCHS * len(batches))
    scaler = torch.amp.GradScaler()
    for epoch in range(EPOCHS):
        model.train()
        random.shuffle(batches)
        for source, target, rows in batches:
            tokenizer.src_lang, tokenizer.tgt_lang = source, target
            e = tokenizer([a for a, _ in rows], text_target=[b for _, b in rows], padding=True, truncation=True, max_length=MAX_LEN, return_tensors="pt").to("cuda")
            e["labels"][e["labels"] == tokenizer.pad_token_id] = -100
            with torch.autocast("cuda"):
                loss = model(**e).loss
            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()
            schedule.step()
            optimizer.zero_grad()
        print("pass", epoch + 1, "loss", round(loss.item(), 3))
    return model.merge_and_unload().cpu()


def convert(model, folder):
    """Hugging Face model -> CTranslate2, 8-bit numbers"""
    subprocess.run(["ct2-transformers-converter", "--model", str(model), "--output_dir", str(folder), "--quantization", "int8", "--force"], check=True)


def main():
    import json

    import torch
    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
    random.seed(42)
    torch.manual_seed(42)
    test = test_set()
    found = pairs(set(test["uz"]) | set(test["en"]))
    tokenizer = AutoTokenizer.from_pretrained(BASE)
    merged = fit(tokenizer, AutoModelForSeq2SeqLM.from_pretrained(BASE).float().cuda(), found)
    merged.save_pretrained(RAW / "merged")
    tokenizer.save_pretrained(RAW / "merged")
    convert(RAW / "merged", RAW / "ct2")
    convert(BASE, RAW / "base-ct2")
    words = str(RAW / "merged" / "tokenizer.json")
    facts = {"train": len(found), "test": len(test["uz"]), **both(RAW / "ct2", words), "base": both(RAW / "base-ct2", words)}
    (RAW / "report.json").write_text(json.dumps({"facts": facts, "base_model": BASE, "max_len": MAX_LEN}, indent=1))
    print(json.dumps(facts, indent=1))


if __name__ == "__main__":
    main()
