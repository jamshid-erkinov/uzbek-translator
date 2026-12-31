# Uzbek - English translator

Write in Uzbek or English and read it in the other language. The model runs on the server itself, without a paid service.

| 500 news sentences | Released NLLB-200 | With my LoRA training |
|---|---|---|
| Uzbek to English, BLEU / chrF | 21.1 / 49.8 | 20.9 / 50.0 |
| English to Uzbek, BLEU / chrF | 8.7 / 44.7 | 9.0 / 45.3 |

The training changed almost nothing: 5,952 pairs are few. What did help is the size: `fetch.py` keeps only the word parts of Uzbek and
English (66,793 of 256,206), so the model takes 428 MB and not 629 MB, with the same score.

## Run it on your computer

You need Python 3.12. In this folder:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn backend.app:app --port 8000
```

Then open http://localhost:8000. To run the tests, open the notebook or train again:

```bash
pip install -r requirements-train.txt
pytest
python train/train.py
```

Training needs a GPU; it was run on Kaggle (T4). `train/train.py` is that code, `train/score.py` measures on a CPU, `train/vocabulary.py` chooses the word parts.

## Data

- Training pairs: NLLB, a sample by slone, ODC-BY: https://huggingface.co/datasets/slone/nllb-200-10M-sample
- Test: NTREX, CC BY-SA 4.0: https://huggingface.co/datasets/davidstap/NTREX
- NLLB-200 distilled 600M, Meta, CC BY-NC 4.0 (non-commercial): https://huggingface.co/facebook/nllb-200-distilled-600M

## Limits

It translates every sentence alone. Names, jokes and sayings often go wrong. Up to 600 letters.

Code: MIT, Jamshid Erkinov. Live: https://jamshidbek-ml.work/uzbek-translator
