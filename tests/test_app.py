import sys
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from backend.app import app  # noqa: E402
from backend.words import clean, latin, sentences  # noqa: E402

client = TestClient(app)


def ask(text, source):
    reply = client.post("/api/translate", json={"text": text, "source": source})
    assert reply.status_code == 200, (text, reply.text)
    return reply.json()["text"]


def test_pages():
    assert client.get("/").status_code == 200
    f = client.get("/api/report").json()["facts"]
    assert abs(f["cut"]["uz_en"]["chrf"] - f["uz_en_chrf"]) < 1 and f["base_en_uz_bleu"] < 15


def test_both_ways():
    assert "book" in ask("Men kecha yangi kitob oldim.", "uz").lower()
    assert "kitob" in ask("I bought a new book yesterday.", "en").lower()


def test_apostrophes_and_cyrillic_give_the_same():
    assert ask("Oʻzbekistonda havo issiq.", "uz") == ask("O'zbekistonda havo issiq.", "uz") == ask("Ўзбекистонда ҳаво иссиқ.", "uz")
    assert latin("Ёшлар, елкан ва пахта. Ер") == "Yoshlar, yelkan va paxta. Yer" and clean("“a”’") == "\"a\"'"


def test_every_sentence_is_translated():
    assert sentences("Bir gap. Ikki gap!\nUch.") == [["Bir gap.", "Ikki gap!"], ["Uch."]]
    answer = ask("Mening ismim Ali.\nMen Toshkentda yashayman. Akam shifokor.", "uz")
    assert answer.count("\n") == 1 and "Ali" in answer and "Tashkent" in answer and "doctor" in answer


def test_strange_input():
    for body in ({"text": ""}, {"text": "  "}, {"text": "x" * 601}, {"text": "salom", "source": "ru"}):
        assert client.post("/api/translate", json=body).status_code == 422
    for text in ("👍", "12345", "?!", "salom\n\n\nxayr", "a " * 290):
        assert "<unk>" not in ask(text, "uz")
