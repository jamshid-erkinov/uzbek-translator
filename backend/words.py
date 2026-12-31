"""How a text is prepared for the translator. Used by the app and by train/."""
import re

CYRILLIC = dict(zip("абвгдзийклмнопрстуфхъэўқғҳы", ["a", "b", "v", "g", "d", "z", "i", "y", "k", "l", "m", "n", "o", "p", "r", "s", "t", "u", "f", "x", "'", "e", "o'", "q", "g'", "h", "i"]))
CYRILLIC |= {"е": "e", "ё": "yo", "ж": "j", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "sh", "ь": "", "ю": "yu", "я": "ya"}


def clean(text):
    """One way to write apostrophes and quotes"""
    return re.sub("[\u02bb\u02bc\u2018\u2019`\u00b4]", "'", text).replace("\u201c", '"').replace("\u201d", '"')


def latin(text):
    """Uzbek in Cyrillic letters -> Latin letters, the model was trained on them"""
    def letter(m):
        small = m[0].lower()
        new = "ye" if small == "е" and (not m.start() or text[m.start() - 1].lower() in " \n\"(аоиуэеёюяўъь-") else CYRILLIC.get(small, m[0])
        return new.capitalize() if m[0] != small else new
    return re.sub("[а-яёўқғҳА-ЯЁЎҚҒҲ]", letter, text)


def sentences(text):
    """The model was trained on single sentences: a list of paragraphs, every paragraph is a list of sentences"""
    return [[s for s in re.split(r"(?<=\w\w[.!?…])\s+|(?<=[.!?…][\")»])\s+", p.strip()) if s] for p in text.split("\n")]
