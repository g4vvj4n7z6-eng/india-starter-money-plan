"""Hindi for the films: how a written line is said aloud, and how a Hindi script is checked against the English one.

The Hindi scripts are in hi/videos/ and mirror videos/ scene by scene: same pictures, same figures, Hindi words.
speech.py hands any line with Hindi letters to this file, so the rest of the film tools need no changes.
"""

from __future__ import annotations

import difflib
import re
import unicodedata
from collections import Counter
from functools import lru_cache

DEVANAGARI = re.compile(r"[\u0900-\u097f]")
HINDI_DIGIT = re.compile(r"[\u0966-\u096f]")
NUMBERS = (
    "शून्य एक दो तीन चार पाँच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस बीस "
    "इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस चालीस "
    "इकतालीस बयालीस तैंतालीस चौवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास पचास इक्यावन बावन तिरपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ "
    "इकसठ बासठ तिरसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर अठहत्तर उनासी अस्सी "
    "इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी नवासी नब्बे इक्यानवे बानवे तिरानवे चौरानवे पंचानवे छियानवे सत्तानवे अट्ठानवे निन्यानवे"
).split()
SIZES = ((10_000_000, "करोड़"), (100_000, "लाख"), (1000, "हज़ार"), (100, "सौ"))
NUMBER_WORDS = {*NUMBERS, "सौ", "हज़ार", "लाख", "करोड़", "दशमलव", "प्रतिशत"}
LETTERS = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "ए बी सी डी ई एफ़ जी एच आई जे के एल एम एन ओ पी क्यू आर एस टी यू वी डब्ल्यू एक्स वाई ज़ेड".split()))
# Short forms the voice may meet in a Hindi line. Read letter by letter unless a word is given here.
SHORT_FORMS = {"PPF", "EPF", "NPS", "SIP", "EMI", "GST", "UPI", "KYC", "HRA", "CTC", "ITR", "LIC", "TDS", "TCS", "RTO", "UAN", "RBI", "FD", "NRI",
               "ATM", "OTP", "ID", "ETF", "SMS", "PF", "NAV", "EDLI", "CVV", "FIR", "PDF", "EV", "HR", "AI"}
WORDS = {"ULIP": "यूलिप", "ULIPs": "यूलिप", "PAN": "पैन", "SEBI": "सेबी", "RERA": "रेरा", "CIBIL": "सिबिल", "PIN": "पिन", "EMIs": "ई एम आई", "SIPs": "एस आई पी"}
HELPLINES = ("14416", "15100", "1930", "1098", "112", "181")
FIGURE = r"\d(?:[\d,]*\d)?(?:\.\d+)?"
ALONE = r"(?!\d|[,.]\d|%)"  # the figure ends here
HELPLINE = re.compile(r"(?<![\d,.₹])(" + "|".join(HELPLINES) + r")" + ALONE + r"(?= (?:पर|नंबर|डायल)(?![\u0900-\u097f]))")
MARKS = re.compile(r"[\u0900-\u0903\u093a-\u094f\u0951-\u0957\u0962\u0963]")  # signs that sit on a letter and take no room of their own
NOT_SAID = re.compile(r"[()\[\]/;:—–\"“”]|\s-\s|https?:|@")


def is_hindi(text: str) -> bool:
    return bool(DEVANAGARI.search(text))


def number_words(value: int) -> str:
    """Whole numbers the Indian way, up to 99,99,99,999."""
    for size, name in SIZES:
        if value >= size:
            rest = value % size
            return f"{number_words(value // size)} {name}" + (f" {number_words(rest)}" if rest else "")
    return NUMBERS[value]


def figure_words(figure: str) -> str:
    """'1,92,400' or '8.25' in words."""
    whole, _, decimals = figure.replace(",", "").partition(".")
    said = number_words(int(whole))
    return f"{said} दशमलव {' '.join(NUMBERS[int(d)] for d in decimals)}" if decimals else said


def _short_form(match: re.Match) -> str:
    word = match.group(0)
    if word in WORDS:
        return WORDS[word]
    return " ".join(LETTERS[letter] for letter in word) if word.isupper() else word


RULES: tuple[tuple[re.Pattern, object], ...] = (
    (re.compile(rf"₹({FIGURE})[-–]₹?({FIGURE})(?: (लाख|करोड़))?"),
     lambda m: f"{figure_words(m.group(1))} से {figure_words(m.group(2))} {m.group(3) + ' ' if m.group(3) else ''}रुपये"),
    (re.compile(rf"₹({FIGURE})(?: (लाख|करोड़))?"), lambda m: f"{figure_words(m.group(1))} {m.group(2) + ' ' if m.group(2) else ''}रुपये"),
    (re.compile(rf"\$({FIGURE})"), lambda m: f"{figure_words(m.group(1))} डॉलर"),
    (re.compile(rf"({FIGURE})[-–]({FIGURE})%"), lambda m: f"{figure_words(m.group(1))} से {figure_words(m.group(2))} प्रतिशत"),
    (re.compile(rf"({FIGURE})%"), lambda m: f"{figure_words(m.group(1))} प्रतिशत"),
    (re.compile(r"(?<!\d)(20\d\d)-(\d\d)(?!\d)"), lambda m: f"{number_words(int(m.group(1)))} {number_words(int(m.group(2)))}"),
    (HELPLINE, lambda m: " ".join(NUMBERS[int(d)] for d in m.group(1))),
    (re.compile(rf"(?<![\d,.]){FIGURE}(?!\d|,\d)"), lambda m: figure_words(m.group(0))),
    (re.compile(r"[A-Za-z]+"), _short_form),
)


def spoken(text: str) -> str:
    """The line as the voice should say it: figures and short forms in Hindi words."""
    said = " ".join(text.replace("“", "").replace("”", "").replace("’", "'").split())
    for pattern, replacement in RULES:
        said = pattern.sub(replacement, said)
    said = re.sub(r"(?<=[\u0900-\u097f])-(?=[\u0900-\u097f])", " ", said)  # दिन-रात is said as two words, never as "dash"
    return said if said[-1:] in "।?!" else said + "।"


def sentences(text: str) -> list[str]:
    """The pieces that are recorded one at a time."""
    return [s.strip() for s in re.split(r"(?<=[।?!])\s+", text.strip()) if s.strip()]


def width(text: str) -> int:
    """How many letter-widths a line takes on screen. Signs that sit on a letter take none."""
    return len(MARKS.sub("", unicodedata.normalize("NFC", str(text))))


FOLD = str.maketrans({"ी": "ि", "ू": "ु", "ै": "े", "ौ": "ो", "ॉ": "ो", "ई": "इ", "ऊ": "उ", "ऐ": "ए", "औ": "ओ", "ऑ": "ओ", "ण": "न", "ष": "श",
                      "़": None, "ँ": None, "ं": None, "ः": None, "्": None})


def _fold(word: str) -> str:
    return unicodedata.normalize("NFD", word).replace("ये", "ए").replace("यी", "ई").translate(FOLD)


def _tidy(text: str) -> str:
    """A listener may write '12 .75', '20 %' or '2026 -27': put the figure back together."""
    return re.sub(r"(?<=\d) (?=[.%]|-\d)", "", text)


def heard_words(text: str) -> list[str]:
    """Words for comparing what was written with what a listener wrote down: spellings that sound alike are made the same."""
    said = spoken(_tidy(text)).replace("।", " ")
    return [w for w in (_fold(word) for word in re.findall(LETTERS_ONLY, said)) if w]


# A listener also writes numbers these ways. साथ (with) sounds like सात (seven): counting it on both sides keeps the comparison fair.
ALSO_HEARD = (("छः", 6), ("छे", 6), ("ज़ीरो", 0), ("सिफ़र", 0), ("साथ", 7), ("आट", 8), ("दश", 10), ("ग्यारा", 11), ("बारा", 12), ("तेरा", 13),
              ("चौदा", 14), ("पंद्रा", 15), ("पन्द्रह", 15), ("सोला", 16), ("सत्रा", 17), ("अठारा", 18), ("उन्निस", 19), ("पचीस", 25))
VALUES = {_fold(word): value for value, word in enumerate(NUMBERS)} | {_fold(word): value for word, value in ALSO_HEARD}
TIMES = {_fold(word): size for size, word in SIZES}
POINT = _fold("दशमलव")
LONG_NUMBERS = [key for key in VALUES if len(key) >= 5]


@lru_cache(maxsize=4096)
def _number_key(key: str) -> str:
    """The number word a listener meant: उनतालेस is उनतालीस. Short words must match exactly."""
    if key in VALUES or key in TIMES or key == POINT or len(key) < 5:
        return key
    close = difflib.get_close_matches(key, LONG_NUMBERS, n=1, cutoff=0.8)
    return close[0] if close else key


LETTERS_ONLY = r"[\u0900-\u0963\u0966-\u097f]+"  # Hindi letters, without the full stop "।"
NUMBER_PIECE = re.compile(rf"{FIGURE}|{LETTERS_ONLY}")


def _run_digits(run: list[str]) -> str:
    """One stretch of number words and figures as digits: 'एक लाख बानवे हज़ार चार सौ' and '1,92,400' both give 192400."""
    if not any(t in TIMES or t == POINT for t in run):
        return "".join(run)  # read out digit by digit, such as a helpline
    out: list[float] = []
    total, whole, decimals, fresh, last = 0.0, None, None, False, 0

    def so_far() -> float | None:
        return float(f"{int(whole or 0)}.{decimals}") if decimals else whole

    for piece in run:
        if piece == POINT:
            decimals = ""
        elif piece in TIMES:
            value = so_far() or 1
            if TIMES[piece] == 100:
                whole = value * 100
            else:
                if last and TIMES[piece] >= last:  # हज़ार after हज़ार: the figure before it has ended
                    out.append(total)
                    total = 0.0
                total, whole, last = total + value * TIMES[piece], None, TIMES[piece]
            decimals, fresh = None, False
        elif decimals is not None:
            decimals += piece
        else:
            if whole is not None and fresh:  # two plain numbers in a row: a new figure starts
                out.append(total + whole)
                total, whole, last = 0.0, None, 0
            whole, fresh = (whole or 0) + float(piece), True
    out.append(total + (so_far() or 0))
    return "".join(f"{value:.4f}".rstrip("0").rstrip(".") for value in out)


def figures_heard(text: str) -> str:
    """Every figure in a line as one string of digits, whether it was written in digits or in Hindi words.

    The digits run together, because a listener may or may not write the comma between "तीन, चार".
    """
    digits, run = [], []
    for piece in NUMBER_PIECE.findall(_tidy(text)) + ["।"]:
        key = _number_key(_fold(piece))
        if piece[0].isdigit():
            run.append(piece.replace(",", ""))
        elif key in VALUES:
            run.append(str(VALUES[key]))
        elif key in TIMES or key == POINT:
            run.append(key)
        elif run:
            while run and run[-1] == POINT:
                run.pop()
            if any(t not in TIMES for t in run):
                digits.append(_run_digits(run))
            run = []
    return "".join(digits)


def same_figures(wanted: str, heard: str) -> bool:
    """Whether two strings of digits from figures_heard are the same figures.

    One known fault of the listener is allowed. It writes उनसठ (59) as 69, उनतालीस (39) as 49 and उनासी (79) as 89: an
    "उन-" number, one short of the next ten, comes out ten too high. The two words sound nothing alike, so the voice
    cannot have made this slip; only a tens digit that sits before a 9 and is exactly one too high is let through.
    """
    if len(wanted) != len(heard):
        return False
    for at, (a, b) in enumerate(zip(wanted, heard)):
        if a != b and not (a.isdigit() and b.isdigit() and int(b) == int(a) + 1 and wanted[at + 1: at + 2] == "9"):
            return False
    return True


# ---- checking a Hindi script against the English one ----

SCENE_TEXT = ("title", "sub", "name", "bubble", "label", "value", "wrong", "right", "month", "day")
ITEM_TEXT = ("label", "value", "sub")
LEFT_OUT = {"proof", "illustrative"}  # the English script carries the proof; the Hindi one mirrors its figures
# Letter-widths, a little under the English limits: Hindi letters are wider.
LIMITS = {"title": 52, "label": 38, "value": 14, "bubble": 68, "wrong": 60, "right": 68, "name": 22, "sub": 52}
ITEM_LIMITS = {"label": 23, "value": 14, "sub": 38}
SENTENCE_WORDS = (3, 26)
_DIGITS = re.compile(FIGURE)


def _figures(text: object) -> Counter:
    return Counter(_DIGITS.findall(str(text)))


def _text_problems(where: str, name: str, english: object, hindi: object, limit: int | None) -> list[str]:
    found = []
    if isinstance(english, (int, float)):
        return [] if english == hindi else [f"{where}: '{name}' must stay {english!r}"]
    if _figures(english) != _figures(hindi):
        found.append(f"{where}: figures in '{name}' differ from the English: {dict(_figures(english))} against {dict(_figures(hindi))}")
    for sign in "₹%":
        if str(english).count(sign) != str(hindi).count(sign):
            found.append(f"{where}: '{sign}' in '{name}' appears {str(english).count(sign)} times in English and {str(hindi).count(sign)} here")
    if HINDI_DIGIT.search(str(hindi)):
        found.append(f"{where}: '{name}' uses Hindi digits: use 0-9")
    if re.search(r"[A-Za-z]{3,}", str(english)) and str(english) == str(hindi) and not str(english).isupper():
        found.append(f"{where}: '{name}' is not translated")
    if limit and str(hindi) != str(english) and width(hindi) > limit:  # a bare figure fits as it does in English
        found.append(f"{where}: '{name}' is {width(hindi)} letters wide, over {limit}: {hindi!r}")
    return found


def _say_problems(where: str, say: str) -> list[str]:
    found = []
    if not is_hindi(say):
        return [f"{where}: 'say' has no Hindi in it"]
    if NOT_SAID.search(say):
        found.append(f"{where}: 'say' has brackets, a slash, a colon, a semicolon, quote marks or a dash, which the voice cannot say")
    for word in re.findall(r"[A-Za-z]+", say):
        if word not in SHORT_FORMS and word not in WORDS:
            found.append(f"{where}: write {word!r} in Hindi letters in 'say', as it is said")
    for number in HELPLINES:
        for match in re.finditer(rf"(?<![\d,.₹]){number}{ALONE}", say):
            if not HELPLINE.match(say, match.start()):
                found.append(f"{where}: write the helpline as '{number} पर' or '{number} नंबर', so it is read digit by digit")
    for sentence in sentences(say):
        count = len(sentence.split())
        if not SENTENCE_WORDS[0] <= count <= SENTENCE_WORDS[1]:
            found.append(f"{where}: a sentence of {count} words, outside {SENTENCE_WORDS}: {sentence!r}")
        if sentence[-1] not in "।?!":
            found.append(f"{where}: a sentence must end in । ? or !: {sentence!r}")
    return found


def problems(hindi: dict, english: dict) -> list[str]:
    """Everything wrong with a Hindi script, as short sentences. Empty means it is ready."""
    found: list[str] = []
    if hindi.get("chapter") != english.get("chapter"):
        found.append("'chapter' must be the same as in the English script")
    if not is_hindi(str(hindi.get("title", ""))):
        found.append("'title' must be in Hindi")
    ours, theirs = hindi.get("scenes", []), english.get("scenes", [])
    if len(ours) != len(theirs):
        return [*found, f"has {len(ours)} scenes, but the English script has {len(theirs)}"]
    for number, (scene, same) in enumerate(zip(ours, theirs), 1):
        where = f"scene {number}"
        wanted = set(same) - LEFT_OUT
        if set(scene) != wanted:
            found.append(f"{where}: fields differ from the English scene: missing {sorted(wanted - set(scene))}, extra {sorted(set(scene) - wanted)}")
            continue
        anchors = {name for name in wanted if name == "at" or name.endswith("_at")}
        for name in wanted - {"say", "items", *anchors, *SCENE_TEXT}:
            if scene[name] != same[name]:
                found.append(f"{where}: '{name}' must stay {same[name]!r}")
        for name in wanted & set(SCENE_TEXT):
            found += _text_problems(where, name, same[name], scene[name], LIMITS.get(name))
        found += _text_problems(where, "say", same["say"], scene["say"], None)
        found += _say_problems(where, scene["say"])
        items, same_items = scene.get("items", []), same.get("items", [])
        if len(items) != len(same_items):
            found.append(f"{where}: has {len(items)} items, but the English scene has {len(same_items)}")
            continue
        for n, (item, same_item) in enumerate(zip(items, same_items), 1):
            spot = f"{where}, item {n}"
            if set(item) != set(same_item):
                found.append(f"{spot}: fields differ from the English item: {sorted(set(item) ^ set(same_item))}")
                continue
            for name in set(item) - {"at", *ITEM_TEXT}:
                if item[name] != same_item[name]:
                    found.append(f"{spot}: '{name}' must stay {same_item[name]!r}")
            for name in set(item) & set(ITEM_TEXT):
                found += _text_problems(spot, name, same_item[name], item[name], ITEM_LIMITS.get(name))
        for phrase in [*(scene[name] for name in anchors), *(i.get("at") for i in items)]:
            if phrase and not any(phrase in s for s in sentences(scene["say"])):
                found.append(f"{where}: 'at', 'sub_at' and the like must be copied exactly from one sentence of 'say': {phrase!r}")
    return found
