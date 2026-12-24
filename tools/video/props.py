"""Drawings the films use, each standing on the bottom edge of a 200 by 200 box.

They are built from the same pieces as the site's illustrations, so the films
and the pages look like one thing.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from site_art import circle, coin, coin_stack, document, group, house, line, path, person, phone, plant, pot, rect, tick  # noqa: E402


def _cross(x: float, y: float, r: float = 16) -> str:
    d = r * 0.4
    return circle(x, y, r, "a-coral2") + line(f"M{x - d} {y - d}L{x + d} {y + d}M{x + d} {y - d}L{x - d} {y + d}", "l-white", r * 0.24)


def _bank() -> str:
    pillars = "".join(rect(36 + i * 36, 92, 18, 72, "a-white", 3) for i in range(4))
    return path("M14 78L100 24l86 54z", "a-green") + rect(22, 78, 156, 13, "a-green2", 3) + pillars + rect(18, 164, 164, 14, "a-green2", 3) + rect(10, 178, 180, 22, "a-green", 4) + coin(100, 58, 13)


def _shield() -> str:
    return path("M100 12l80 26v58c0 48-34 78-80 100-46-22-80-52-80-100V38z", "a-green") + path("M100 28l64 22v48c0 38-26 62-64 82z", "a-green2") + line("M66 104l24 26 46-52", "l-white", 12)


def _umbrella() -> str:
    canopy = path("M10 104C16 46 60 18 100 18s84 28 90 86c-12-11-24-11-34 0-10-11-24-11-34 0-8-11-34-11-44 0-10-11-24-11-34 0-10-11-22-11-34 0z", "a-coral")
    return line("M100 18V8M100 96v82c0 18-24 18-24 0", "l-ink", 7) + canopy


def _card() -> str:
    return group(8, 62, rect(0, 0, 184, 116, "a-green", 14) + rect(18, 24, 34, 26, "a-gold2", 5) + rect(18, 68, 104, 10, "a-mint", 5) + rect(18, 88, 60, 8, "a-leaf", 4) + circle(146, 90, 13, "a-gold") + circle(162, 90, 13, "a-coral2"), 1, -4)


def _car() -> str:
    body = path("M4 154c0-20 12-26 30-28l24-34c6-8 12-10 20-10h48c12 0 18 4 24 10l26 32c18 4 22 12 22 30v14H4z", "a-coral")
    glass = path("M58 122l16-24c4-4 6-5 12-5h12v29zM106 93h20c6 0 8 2 12 6l16 23h-48z", "a-sky")
    return body + glass + "".join(circle(x, 176, 23, "a-ink") + circle(x, 176, 9, "a-white") for x in (50, 150)) + rect(184, 142, 12, 9, "a-gold2", 3)


def _suitcase() -> str:
    return line("M74 66V44h52v22", "l-ink", 8) + rect(24, 64, 152, 136, "a-coral", 16) + rect(54, 64, 14, 136, "a-coral2", 0) + rect(132, 64, 14, 136, "a-coral2", 0)


def _calculator() -> str:
    keys = "".join(rect(54 + c * 33, 88 + r * 26, 26, 19, "a-gold" if (r, c) == (3, 2) else "a-white", 4) for r in range(4) for c in range(3))
    return rect(38, 14, 124, 186, "a-ink", 14) + rect(52, 30, 96, 42, "a-mint", 6) + keys


def _clock() -> str:
    marks = "".join(circle(100 + dx, 108 + dy, 5, "a-ink2") for dx, dy in ((0, -66), (66, 0), (0, 66), (-66, 0)))
    return circle(100, 108, 88, "a-gold") + circle(100, 108, 76, "a-white") + marks + line("M100 108V58M100 108l34 22", "l-ink", 9) + circle(100, 108, 8, "a-ink")


def _cap() -> str:
    return path("M100 46l96 40-96 40L4 86z", "a-ink") + path("M46 108v44c22 24 86 24 108 0v-44l-54 22z", "a-green") + line("M182 90v54", "l-gold", 6) + circle(182, 150, 10, "a-gold")


def _heart() -> str:
    return path("M100 190C36 142 8 112 8 72 8 42 30 22 56 22c20 0 34 10 44 26 10-16 24-26 44-26 26 0 48 20 48 50 0 40-28 70-92 118z", "a-coral")


def _lock() -> str:
    return line("M58 94V60a42 42 0 0 1 84 0v34", "l-green", 18) + rect(26, 90, 148, 110, "a-green", 18) + circle(100, 134, 15, "a-gold2") + rect(94, 140, 12, 34, "a-gold2", 4)


def _key() -> str:
    return circle(48, 130, 44, "a-gold") + circle(48, 130, 19, "a-white") + rect(86, 119, 110, 22, "a-gold", 7) + rect(148, 134, 16, 36, "a-gold", 5) + rect(176, 134, 16, 28, "a-gold", 5)


def _calendar() -> str:
    cells = "".join(rect(34 + c * 35, 86 + r * 34, 26, 23, "a-coral" if (r, c) == (1, 2) else "a-soft2", 5) for r in range(3) for c in range(4))
    return rect(16, 28, 168, 172, "a-white", 14) + path("M16 44a16 16 0 0 1 16-16h136a16 16 0 0 1 16 16v28H16z", "a-coral") + rect(52, 14, 12, 32, "a-ink", 6) + rect(136, 14, 12, 32, "a-ink", 6) + cells


def _warning() -> str:
    return path("M100 14c6 0 10 3 13 8l80 148c6 12-2 26-15 26H22c-13 0-21-14-15-26L87 22c3-5 7-8 13-8z", "a-coral") + rect(91, 70, 18, 66, "a-white", 8) + circle(100, 162, 11, "a-white")


def _envelope() -> str:
    return rect(8, 62, 184, 130, "a-gold", 12) + path("M8 74l92 66 92-66v-2a10 10 0 0 0-10-10H18a10 10 0 0 0-10 10z", "a-gold2")


def _jar() -> str:
    coins = "".join(coin(x, y, 19) for x, y in ((62, 172), (102, 176), (140, 170), (82, 142), (122, 142)))
    return rect(30, 40, 140, 160, "a-glass", 24) + rect(38, 22, 124, 22, "a-green", 9) + coins


def _shop() -> str:
    awning = "".join(path(f"M{8 + i * 23} 62h23v24a11.5 11.5 0 0 1-23 0z", "a-coral" if i % 2 else "a-gold2") for i in range(8))
    return rect(16, 62, 168, 138, "a-white", 6) + awning + rect(8, 46, 184, 18, "a-green", 5) + rect(116, 114, 48, 86, "a-green2", 5) + rect(34, 114, 66, 52, "a-sky", 5) + coin(66, 142, 14)


def _pram() -> str:
    wheels = "".join(circle(x, 180, 20, "a-ink") + circle(x, 180, 8, "a-white") for x in (70, 136))
    return path("M30 84h142c0 52-30 78-71 78s-71-26-71-78z", "a-green") + path("M104 84V20c42 0 68 28 68 64z", "a-green2") + line("M30 84L8 58", "l-ink", 8) + wheels


def _plane() -> str:
    body = path("M0 26l74-26c10-2 14 6 6 12L56 26l8 40-12 4-18-34-22 8-2 14-8 2-4-20-14-12 6-4z", "a-white")
    return circle(100, 104, 88, "a-sky2") + group(24, 64, body, 1.85)


def _globe() -> str:
    land = path("M44 60c30-24 62-12 58 12s-36 16-44 40-32 2-32-16 8-28 18-36zM124 100c32-10 56 8 48 36s-34 48-46 30 8-28-8-40-8-22 6-26z", "a-green")
    return circle(100, 106, 90, "a-sky2") + land


def _hospital() -> str:
    windows = "".join(rect(x, y, 26, 24, "a-sky", 4) for x in (32, 142) for y in (96, 136))
    return rect(16, 72, 168, 128, "a-white", 6) + rect(62, 30, 76, 170, "a-mint", 8) + rect(90, 48, 20, 60, "a-coral", 4) + rect(70, 68, 60, 20, "a-coral", 4) + windows + rect(80, 146, 40, 54, "a-green2", 5)


def _gift() -> str:
    return rect(24, 92, 152, 108, "a-green2", 8) + rect(14, 66, 172, 34, "a-green", 8) + rect(88, 66, 24, 134, "a-gold", 0) + path("M100 66C70 60 48 44 58 28s36 4 42 38c6-34 32-54 42-38s-12 32-42 38z", "a-gold")


def _piggy() -> str:
    body = path("M22 116c0-40 36-62 80-62 48 0 84 26 84 66 0 24-14 42-30 52v26h-28v-16H78v16H50v-24c-16-10-28-32-28-58z", "a-coral")
    return body + path("M74 62L58 34c22-2 38 8 44 22z", "a-coral2") + rect(6, 106, 26, 36, "a-coral2", 9) + circle(64, 102, 7, "a-ink") + rect(96, 60, 44, 8, "a-ink", 4) + coin(120, 26, 19)


def _laptop() -> str:
    screen = rect(26, 54, 148, 104, "a-ink", 10) + rect(36, 64, 128, 84, "a-mint", 5)
    chart = line("M52 130l24-20 20 10 28-32 22 10", "l-green", 7)
    return screen + chart + path("M8 164h184l-10 24H18z", "a-ink2")


def _books() -> str:
    rows = (("a-coral", 14, 164, 172), ("a-green2", 30, 128, 150), ("a-gold", 20, 92, 146))
    return "".join(rect(x, y, w, 35, c, 6) + rect(x + 18, y + 8, 12, 19, "a-white", 2) for c, x, y, w in rows)


def _scales() -> str:
    left = line("M30 62l-24 66M30 62l24 66", "l-soft", 4) + path("M-4 128h68c-3 22-18 30-34 30s-31-8-34-30z", "a-green2")
    right = line("M170 44l-24 66M170 44l24 66", "l-soft", 4) + path("M136 110h68c-3 22-18 30-34 30s-31-8-34-30z", "a-coral")
    return left + right + line("M30 62l140-18M100 52v128", "l-ink", 8) + rect(56, 180, 88, 20, "a-green", 8) + circle(100, 50, 12, "a-gold")


def _chart_up() -> str:
    bars = "".join(rect(18 + i * 44, 200 - h, 32, h, c, 6) for i, (h, c) in enumerate(((44, "a-mint2"), (76, "a-leaf"), (112, "a-green2"), (156, "a-green"))))
    return bars + line("M18 124l44-26 40-16 56-52", "l-gold", 8) + path("M144 22l34-10-10 34z", "a-gold")


def _chart_down() -> str:
    bars = "".join(rect(18 + i * 44, 200 - h, 32, h, c, 6) for i, (h, c) in enumerate(((150, "a-mint2"), (118, "a-gold2"), (82, "a-gold"), (46, "a-coral"))))
    return bars + line("M22 26l44 26 40 20 52 52", "l-soft", 8) + path("M172 106l-4 34-30-16z", "a-coral2")


def _magnifier() -> str:
    return line("M128 134l52 56", "l-ink", 20) + circle(84, 88, 72, "a-ink2") + circle(84, 88, 58, "a-sky") + rect(48, 74, 72, 11, "a-white", 5) + rect(48, 94, 48, 11, "a-white", 5)


def _bell() -> str:
    return path("M100 20c40 0 58 30 58 68 0 44 14 56 28 72H14c14-16 28-28 28-72 0-38 18-68 58-68z", "a-gold") + circle(100, 18, 11, "a-gold2") + path("M76 168h48c0 18-10 28-24 28s-24-10-24-28z", "a-ink")


def _lamp() -> str:
    return path("M100 198c-52 0-80-22-80-46h160c0 24-28 46-80 46z", "a-gold") + circle(100, 96, 58, "a-gold3") + path("M100 152c-28-22-20-54 0-90 20 36 28 68 0 90z", "a-coral")


def _flowers() -> str:
    vase = path("M72 200c-22-26-18-54 0-72h56c18 18 22 46 0 72z", "a-sky2") + line("M100 128V62M88 130L58 80M112 130l30-50", "l-green", 6)
    petals = "".join(circle(x + dx, y + dy, 13, c) for x, y, c in ((100, 46, "a-gold"), (54, 70, "a-coral"), (146, 70, "a-gold")) for dx, dy in ((0, -13), (13, 0), (0, 13), (-13, 0)))
    return vase + petals + "".join(circle(x, y, 9, "a-white") for x, y in ((100, 46), (54, 70), (146, 70)))


def _safe() -> str:
    return rect(16, 30, 168, 156, "a-ink2", 16) + rect(30, 44, 140, 128, "a-ink", 10) + circle(100, 108, 38, "a-gold2") + line("M100 80v56M72 108h56", "l-ink", 7) + rect(32, 186, 28, 14, "a-ink", 3) + rect(140, 186, 28, 14, "a-ink", 3)


def _gold() -> str:
    bar = lambda x, y: path(f"M{x} {y}h64l14 44h-92z", "a-gold") + path(f"M{x + 6} {y + 6}h52l5 14h-62z", "a-gold2")  # noqa: E731
    return bar(20, 156) + bar(114, 156) + bar(67, 108)


def _trap() -> str:
    return rect(6, 160, 188, 28, "a-bark", 7) + rect(6, 186, 188, 12, "a-ink2", 4) + line("M38 160V66h90M38 66l92 94", "l-ink", 8) + rect(126, 146, 56, 15, "a-gold2", 5) + coin(154, 120, 25)


def _tree() -> str:
    return rect(88, 120, 24, 80, "a-bark", 6) + circle(100, 70, 58, "a-green") + circle(58, 96, 36, "a-green2") + circle(142, 96, 36, "a-green2") + circle(100, 46, 26, "a-leaf")


def _flats() -> str:
    windows = "".join(rect(48 + c * 40, 46 + r * 38, 26, 24, "a-gold2" if (r, c) == (1, 1) else "a-mint", 4) for r in range(3) for c in range(3))
    return rect(28, 20, 144, 180, "a-green2", 8) + rect(18, 10, 164, 18, "a-green", 6) + windows + rect(82, 162, 36, 38, "a-coral", 5)


def _signed() -> str:
    return document(34, 12, 132, 188, 7) + line("M54 166c12-20 20 12 32-4s18 10 30-6 14 6 24-2", "l-ink", 6)


def _phone_alert() -> str:
    screen = rect(16, 26, 46, 38, "a-coral", 6) + rect(36, 32, 6, 16, "a-white", 2) + circle(39, 56, 3.6, "a-white") + rect(16, 76, 46, 8, "a-soft2", 4) + rect(16, 92, 34, 8, "a-soft2", 4)
    return group(48, 0, phone(0, 0, screen), 1.34)


def _phone_pay() -> str:
    screen = coin(39, 48, 19) + rect(16, 80, 46, 8, "a-soft2", 4) + rect(16, 104, 46, 16, "a-green", 8)
    return group(48, 0, phone(0, 0, screen), 1.34)


def _beach() -> str:
    return circle(146, 54, 34, "a-gold") + path("M0 200c30-34 170-34 200 0z", "a-sand") + line("M84 190L70 60", "l-bark", 9) + path("M4 82C16 36 60 24 92 34s52 40 46 72z", "a-coral") + path("M40 92C36 62 52 40 78 32c22 14 30 40 22 66z", "a-gold2")


def _tools() -> str:
    return rect(14, 92, 172, 104, "a-coral", 12) + rect(14, 126, 172, 14, "a-coral2", 0) + line("M70 92V66h60v26", "l-ink", 10) + rect(86, 118, 28, 30, "a-gold2", 5)


def _court() -> str:
    return group(96, 86, rect(-60, -26, 120, 52, "a-bark", 8) + rect(-70, -32, 18, 64, "a-gold", 5) + rect(52, -32, 18, 64, "a-gold", 5) + rect(-9, 26, 18, 84, "a-bark", 6), 0.9, -38) + rect(34, 176, 132, 24, "a-ink2", 8)


def _bus() -> str:
    glass = "".join(rect(20 + i * 42, 66, 34, 38, "a-sky", 5) for i in range(4))
    return rect(6, 44, 188, 134, "a-gold", 18) + glass + rect(6, 122, 188, 12, "a-gold2", 0) + "".join(circle(x, 178, 21, "a-ink") + circle(x, 178, 8, "a-white") for x in (50, 150))


def _food() -> str:
    return path("M12 112h176c0 50-34 80-88 80s-88-30-88-80z", "a-green") + path("M30 112c0-40 30-58 70-58s70 18 70 58z", "a-gold2") + circle(74, 88, 9, "a-coral") + circle(116, 78, 9, "a-green2") + circle(140, 98, 8, "a-coral") + rect(4, 104, 192, 14, "a-green2", 7)


def _bill() -> str:
    paper = path("M42 8h116v184l-19-14-19 14-20-14-20 14-19-14-19 14z", "a-white")
    rows = "".join(rect(60, 34 + i * 24, 80 if i % 2 else 54, 10, "a-soft2", 5) for i in range(4))
    return paper + rows + coin(120, 146, 18)


def _handover() -> str:
    left = path("M0 118h62l44 18c10 4 8 18-4 18H66l-10 20H0z", "a-skin") + rect(-4, 110, 30, 72, "a-green", 6)
    right = path("M200 70h-58l-46 12c-10 4-8 18 4 18h38l12 18h50z", "a-skin2") + rect(174, 58, 30, 70, "a-coral", 6)
    return left + right + coin(104, 60, 22)


def _bust(shirt: str, long_hair: bool = False, older: bool = False) -> str:
    return person(100, 200, shirt, long_hair, 1.85, older)


PROPS = {
    "coin": lambda: coin(100, 112, 84), "coins": lambda: coin_stack(56, 200, 6, 76) + coin_stack(144, 200, 11, 76), "coins_small": lambda: group(0, 0, coin_stack(58, 111, 5, 72), 1.8),
    "plant": lambda: pot(100, 200, 74) + plant(100, 158, 130), "sprout": lambda: pot(100, 200, 74) + plant(100, 158, 60), "tree": _tree,
    "house": lambda: house(100, 200, 1.5), "flats": _flats, "paper": lambda: document(34, 12, 132, 188, 9), "signed": _signed, "bill": _bill,
    "phone": lambda: group(48, 0, phone(0, 0, rect(16, 24, 46, 30, "a-mint", 6) + rect(16, 64, 46, 8, "a-soft2", 4) + rect(16, 80, 46, 8, "a-soft2", 4) + rect(16, 106, 46, 16, "a-green", 8)), 1.34),
    "phone_alert": _phone_alert, "phone_pay": _phone_pay, "shield": _shield, "umbrella": _umbrella, "card": _card, "car": _car, "bus": _bus, "suitcase": _suitcase,
    "calculator": _calculator, "bank": _bank, "clock": _clock, "cap": _cap, "heart": _heart, "lock": _lock, "key": _key, "calendar": _calendar,
    "warning": _warning, "envelope": _envelope, "jar": _jar, "shop": _shop, "tick": lambda: tick(100, 110, 84), "cross": lambda: _cross(100, 110, 84),
    "pram": _pram, "plane": _plane, "globe": _globe, "hospital": _hospital, "gift": _gift, "piggy": _piggy, "laptop": _laptop, "books": _books,
    "scales": _scales, "chart_up": _chart_up, "chart_down": _chart_down, "magnifier": _magnifier, "bell": _bell, "lamp": _lamp, "flowers": _flowers,
    "safe": _safe, "gold": _gold, "trap": _trap, "beach": _beach, "tools": _tools, "court": _court, "food": _food, "handover": _handover,
    "asha": lambda: _bust("a-coral", True), "kabir": lambda: _bust("a-white"), "farah": lambda: _bust("a-gold", True), "arjun": lambda: _bust("a-sky2"),
    "meena": lambda: _bust("a-green2", True, True), "joseph": lambda: _bust("a-gold", False, True),
}
PEOPLE = ("asha", "kabir", "farah", "arjun", "meena", "joseph")


def prop(name: str, css: str = "prop") -> str:
    """One drawing as an SVG element."""
    return f'<svg class="{css}" viewBox="0 0 200 200" overflow="visible">{PROPS[name]()}</svg>'
