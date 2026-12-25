"""Vector illustrations for the site, one scene per chapter plus the home page.

Scenes are inline SVG that only uses CSS classes for colour (see art.css), so
they follow light and dark mode and need no image files.
"""

from __future__ import annotations

W, H = 400, 260


def rect(x: float, y: float, w: float, h: float, cls: str, r: float = 8) -> str:
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" class="{cls}"/>'


def circle(x: float, y: float, r: float, cls: str) -> str:
    return f'<circle cx="{x}" cy="{y}" r="{r}" class="{cls}"/>'


def path(d: str, cls: str) -> str:
    return f'<path d="{d}" class="{cls}"/>'


def line(d: str, cls: str = "l-ink", width: float = 4) -> str:
    return f'<path d="{d}" class="{cls}" stroke-width="{width}"/>'


def group(x: float, y: float, inner: str, scale: float = 1, rotate: float = 0) -> str:
    return f'<g transform="translate({x} {y}) rotate({rotate}) scale({scale})">{inner}</g>'


def coin(x: float, y: float, r: float = 16) -> str:
    return (
        circle(x, y, r, "a-gold") + circle(x, y, r * 0.76, "a-gold2")
        + f'<text x="{x}" y="{y + r * 0.36}" class="a-rupee" font-size="{r * 1.05}">₹</text>'
    )


def coin_stack(x: float, base: float, count: int, w: float = 44) -> str:
    return "".join(
        rect(x - w / 2, base - 10 * (i + 1), w, 9, "a-gold" if i % 2 else "a-gold2", 4.5) for i in range(count)
    )


def plant(x: float, base: float, height: float) -> str:
    """A sprout whose leaves scale with its height."""
    s = height / 80
    stem = line(f"M{x} {base}V{base - height}", "l-green", 4)
    leaves = "".join(
        path(f"M{x} {y}c{d * 6 * s} {-20 * s} {d * 22 * s} {-26 * s} {d * 36 * s} {-24 * s}"
             f"c{-d * 2 * s} {18 * s} {-d * 16 * s} {26 * s} {-d * 36 * s} {24 * s}z", c)
        for y, d, c in ((base - height * 0.38, 1, "a-green2"), (base - height * 0.62, -1, "a-green"), (base - height * 0.9, 1, "a-leaf"))
    )
    return stem + leaves


def pot(x: float, base: float, w: float = 48) -> str:
    return path(f"M{x - w / 2} {base - 34}h{w}l{-w * 0.13} 34h{-w * 0.74}z", "a-coral") + rect(x - w / 2 - 4, base - 42, w + 8, 11, "a-coral2", 4)


def cloud(x: float, y: float, s: float = 1) -> str:
    return group(x, y, circle(18, 16, 14, "a-white") + circle(38, 10, 18, "a-white") + circle(60, 17, 13, "a-white") + rect(8, 14, 64, 16, "a-white", 8), s)


def person(x: float, base: float, shirt: str, long_hair: bool = False, s: float = 1, older: bool = False) -> str:
    """Simple bust: no facial features, so the figure stays neutral."""
    hair = "a-hair2" if older else "a-hair"
    hair_back = path("M-24-92c0-34 48-34 48 0v36c-8 8-40 8-48 0z", hair) if long_hair else ""
    hair_front = path("M-22-88c-2-30 46-32 44 2-10-2-18-8-24-14-4 8-12 12-20 12z", hair)
    body = path("M-46 0c0-34 14-50 46-50s46 16 46 50z", shirt)
    neck = rect(-8, -66, 16, 22, "a-skin2", 8)
    return group(x, base, hair_back + body + neck + circle(0, -82, 20, "a-skin") + hair_front, s)


def document(x: float, y: float, w: float, h: float, rows: int = 4, rotate: float = 0) -> str:
    lines = "".join(rect(12, 18 + i * 15, (w - 24) * (0.55 if i % 3 == 2 else 1), 6, "a-soft2", 3) for i in range(rows))
    return group(x, y, rect(0, 0, w, h, "a-white", 8) + lines, 1, rotate)


def phone(x: float, y: float, inner: str = "", rotate: float = 0) -> str:
    return group(x, y, rect(0, 0, 78, 146, "a-ink", 14) + rect(6, 8, 66, 130, "a-white", 9) + inner, 1, rotate)


def tick(x: float, y: float, r: float = 16) -> str:
    return circle(x, y, r, "a-green") + line(f"M{x - r * 0.42} {y}l{r * 0.32} {r * 0.34}l{r * 0.56} {-r * 0.66}", "l-white", r * 0.24)


def house(x: float, base: float, s: float = 1) -> str:
    return group(
        x, base,
        rect(-50, -70, 100, 70, "a-white", 4) + path("M-64-66L0-116 64-66z", "a-coral")
        + rect(-14, -40, 28, 40, "a-green", 4) + rect(-40, -54, 20, 18, "a-sky", 3) + rect(20, -54, 20, 18, "a-sky", 3), s,
    )


def ground(y: float = 222) -> str:
    return rect(30, y, 340, 8, "a-shade", 4)


def scene_basics() -> str:
    pig = (
        path("M150 150c0-36 34-56 74-56 44 0 76 24 76 60 0 22-12 38-28 48v22h-26v-12h-46v12h-26v-20c-14-8-24-28-24-54z", "a-coral")
        + path("M196 100l-14-24c18-2 32 6 38 18z", "a-coral2") + rect(136, 142, 22, 30, "a-coral2", 8)
        + circle(188, 138, 5, "a-ink") + rect(224, 100, 36, 6, "a-ink", 3)
    )
    return ground() + plant(92, 180, 74) + pot(92, 222) + pig + coin(242, 62, 20) + coin(290, 44, 13) + coin_stack(334, 222, 5)


def scene_two_paths() -> str:
    desk = rect(48, 178, 140, 10, "a-ink2", 4) + rect(212, 178, 140, 10, "a-ink2", 4)
    legs = rect(58, 186, 8, 36, "a-ink2", 3) + rect(170, 186, 8, 36, "a-ink2", 3) + rect(222, 186, 8, 36, "a-ink2", 3) + rect(334, 186, 8, 36, "a-ink2", 3)
    badge = line("M118 132l-12 26M118 132l12 26", "l-white", 3) + rect(108, 154, 20, 22, "a-white", 3)
    laptop = rect(252, 142, 62, 38, "a-white", 5) + rect(258, 148, 50, 26, "a-mint", 3)
    cup = rect(326, 160, 18, 18, "a-gold", 4)
    return ground() + person(118, 180, "a-green") + person(282, 180, "a-coral", True) + badge + laptop + cup + desk + legs + rect(199, 60, 2, 130, "a-soft2", 1) + coin(70, 62, 14) + cloud(300, 26, 0.8)


def scene_salary() -> str:
    envelope = rect(196, 104, 150, 100, "a-gold", 10) + path("M196 114l75 52 75-52v-2a8 8 0 0 0-8-8H204a8 8 0 0 0-8 8z", "a-gold2")
    slip = document(214, 48, 114, 90, 4)
    confetti = "".join(rect(x, y, 9, 9, c, 2) for x, y, c in ((176, 40, "a-coral"), (356, 66, "a-green"), (348, 28, "a-gold"), (60, 48, "a-green2"), (150, 78, "a-gold"), (36, 104, "a-coral")))
    return ground() + slip + envelope + person(106, 222, "a-green", True, 1.25) + tick(330, 200, 18) + confetti


def scene_accounts() -> str:
    bank = (
        path("M44 104L122 58l78 46z", "a-green") + rect(50, 104, 144, 12, "a-green2", 3)
        + "".join(rect(62 + i * 34, 118, 16, 74, "a-white", 3) for i in range(4)) + rect(46, 192, 152, 14, "a-green2", 3) + rect(38, 206, 168, 16, "a-green", 4)
    )
    app = rect(16, 24, 46, 26, "a-mint", 6) + rect(16, 58, 46, 8, "a-soft2", 4) + rect(16, 74, 46, 8, "a-soft2", 4) + rect(16, 90, 30, 8, "a-soft2", 4) + rect(16, 110, 46, 16, "a-green", 8)
    locker = rect(320, 158, 58, 64, "a-ink2", 8) + circle(349, 190, 14, "a-gold2") + line("M349 180v20M339 190h20", "l-ink", 3)
    return ground() + bank + phone(224, 76, app) + locker + coin(122, 88, 11)


def scene_umbrella() -> str:
    rain = "".join(line(f"M{x} {y}l-6 16", "l-sky", 4) for x, y in ((60, 40), (108, 24), (158, 14), (250, 14), (302, 28), (346, 50), (44, 96), (362, 104)))
    canopy = path("M84 128C90 62 150 34 202 34s112 28 118 94c-14-12-30-12-40 0-12-12-28-12-40 0-12-12-28-12-40 0-12-12-28-12-40 0-10-12-28-12-36 0z", "a-coral")
    handle = line("M202 34v-12M202 118v92c0 18 26 18 26 0", "l-ink", 6)
    jar = rect(110, 154, 74, 68, "a-glass", 12) + rect(116, 146, 62, 12, "a-green", 5) + coin(132, 204, 13) + coin(160, 206, 13) + coin(146, 184, 13)
    return ground() + rain + handle + canopy + jar + plant(286, 222, 52)


def scene_shield() -> str:
    shield = path("M200 28l92 30v66c0 54-38 84-92 106-54-22-92-52-92-106V58z", "a-green") + path("M200 46l74 24v54c0 44-30 68-74 86z", "a-green2")
    return ground() + shield + house(200, 178, 0.86) + tick(276, 190, 22) + cloud(24, 40, 0.9) + cloud(310, 64, 0.8) + plant(62, 222, 44) + plant(344, 222, 56)


def scene_growth() -> str:
    bars = "".join(rect(126 + i * 48, 222 - h, 30, h, c, 5) for i, (h, c) in enumerate(((34, "a-mint2"), (58, "a-leaf"), (86, "a-green2"), (124, "a-green"))))
    trend = line("M124 166l52-28 46-22 58-46", "l-gold", 5) + path("M268 60l28-8-10 28z", "a-gold")
    can = group(38, 118, rect(0, 14, 48, 40, "a-sky2", 8) + line("M48 28l24-14", "l-sky2", 8) + line("M8 14c0-20 32-20 32 0", "l-sky2", 5))
    drops = "".join(circle(x, y, 3.5, "a-sky2") for x, y in ((116, 142), (122, 154), (112, 160)))
    return ground() + bars + trend + can + drops + coin(334, 86, 20) + plant(340, 222, 70)


def scene_balance() -> str:
    beam = line("M92 88l216-22", "l-ink", 6) + line("M200 78v130", "l-ink", 7) + rect(156, 206, 88, 16, "a-green", 6) + circle(200, 76, 10, "a-gold")
    left = line("M92 88l-34 62M92 88l34 62", "l-soft", 3) + path("M48 150h88c-4 26-22 36-44 36s-40-10-44-36z", "a-green2") + coin_stack(92, 150, 3, 38)
    right = line("M308 66l-34 62M308 66l34 62", "l-soft", 3) + path("M264 128h88c-4 26-22 36-44 36s-40-10-44-36z", "a-coral") + line("M280 116l14-18 12 14 14-30 14 24", "l-gold", 5)
    return ground() + left + right + beam + cloud(168, 18, 0.8)


def scene_tax() -> str:
    calc = rect(222, 66, 104, 146, "a-ink", 12) + rect(234, 80, 80, 28, "a-mint", 5) + "".join(
        rect(234 + c * 28, 120 + r * 22, 22, 16, "a-gold" if (r, c) == (3, 2) else "a-white", 4) for r in range(4) for c in range(3))
    pen = group(196, 196, rect(0, 0, 84, 10, "a-coral", 4) + path("M84 0l16 5-16 5z", "a-ink"), 1, -32)
    return ground() + document(74, 40, 124, 170, 9, -4) + calc + pen + tick(86, 196, 20) + coin(346, 50, 15)


def scene_beach() -> str:
    sun = circle(292, 92, 42, "a-gold2") + circle(292, 92, 30, "a-gold")
    sea = rect(30, 132, 340, 60, "a-sky2", 6) + line("M52 150c10-8 20 8 30 0s20 8 30 0M250 164c10-8 20 8 30 0s20 8 30 0", "l-white", 3)
    sand = path("M30 186c80-22 250-22 340 0v32a12 12 0 0 1-12 12H42a12 12 0 0 1-12-12z", "a-sand")
    palm = line("M74 206c4-50 10-78 26-104", "l-bark", 8) + "".join(path(d, "a-green") for d in ("M100 102c-34-20-60-4-66 18 22-10 44-12 66-18z", "M100 102c26-32 56-26 68-6-24-2-46 2-68 6z", "M100 102c-8-34 14-52 38-52-10 18-24 34-38 52z", "M100 102c26 0 44 16 44 36-14-14-28-26-44-36z"))
    bench = rect(172, 180, 116, 9, "a-bark", 4) + rect(172, 160, 116, 9, "a-bark", 4) + rect(182, 160, 7, 52, "a-bark", 3) + rect(270, 160, 7, 52, "a-bark", 3)
    couple = person(208, 182, "a-coral", True, 0.62, True) + person(252, 182, "a-green", False, 0.62, True)
    return sun + sea + sand + palm + couple + bench


def scene_card() -> str:
    back = group(108, 62, rect(0, 0, 190, 118, "a-coral", 14), 1, -10)
    front = group(122, 74, rect(0, 0, 190, 118, "a-green", 14) + rect(18, 24, 34, 26, "a-gold2", 5) + rect(18, 68, 108, 10, "a-mint", 5) + rect(18, 88, 62, 8, "a-leaf", 4) + circle(152, 90, 13, "a-gold") + circle(168, 90, 13, "a-coral2"), 1, 6)
    return ground() + back + front + coin_stack(70, 222, 4) + coin_stack(346, 222, 2) + coin(346, 180, 15)


def scene_home() -> str:
    key = group(292, 116, circle(0, 0, 20, "a-gold") + circle(0, 0, 9, "a-bg") + rect(16, -5, 56, 10, "a-gold", 4) + rect(52, 2, 9, 16, "a-gold", 3) + rect(64, 2, 9, 12, "a-gold", 3), 1, 24)
    block = rect(42, 88, 74, 134, "a-green2", 6) + "".join(rect(54 + c * 28, 102 + r * 28, 20, 16, "a-gold2" if (r + c) % 3 == 0 else "a-mint", 3) for r in range(4) for c in range(2))
    return ground() + cloud(200, 20, 1) + block + house(190, 222, 1.12) + key + plant(330, 222, 46) + plant(282, 222, 30)


def scene_car() -> str:
    car = (
        path("M96 176c0-20 14-28 34-30l28-38c6-8 14-12 24-12h66c12 0 20 4 28 12l30 36c24 4 34 14 34 34v18H96z", "a-coral")
        + path("M160 144l20-28c4-4 8-6 14-6h18v34zM222 110h24c6 0 10 2 14 6l22 28h-60z", "a-sky")
        + "".join(circle(x, 200, 24, "a-ink") + circle(x, 200, 10, "a-white") for x in (152, 288)) + rect(328, 164, 14, 10, "a-gold2", 4)
    )
    road = rect(30, 222, 340, 10, "a-ink2", 5) + "".join(rect(60 + i * 76, 226, 36, 3, "a-gold2", 1) for i in range(4))
    return cloud(50, 34, 1) + cloud(296, 26, 0.8) + plant(62, 222, 66) + car + road


def scene_studies() -> str:
    cap = path("M200 40l98 38-98 38-98-38z", "a-ink") + path("M146 100v34c22 20 86 20 108 0v-34l-54 20z", "a-green") + line("M298 78v44", "l-gold", 4) + circle(298, 126, 7, "a-gold")
    books = rect(108, 194, 176, 26, "a-coral", 5) + rect(124, 168, 150, 26, "a-green2", 5) + rect(116, 142, 140, 26, "a-gold", 5) + rect(236, 148, 10, 14, "a-white", 2) + rect(130, 174, 10, 14, "a-white", 2) + rect(260, 200, 10, 14, "a-white", 2)
    globe = circle(338, 172, 32, "a-sky2") + path("M322 150c14-6 24 4 18 14s-22 4-26-2 2-10 8-12zM344 178c12-2 16 10 6 18s-14-16-6-18z", "a-green") + rect(320, 208, 36, 14, "a-ink2", 5)
    return ground() + books + cap + globe + plant(64, 222, 54)


def scene_travel() -> str:
    globe = circle(204, 140, 82, "a-sky2") + "".join(path(d, "a-green") for d in ("M150 96c24-20 52-10 48 10s-30 14-36 34-26 2-26-14 6-22 14-30z", "M222 132c26-8 46 6 40 30s-28 40-38 24 6-22-6-32-6-18 4-22z"))
    plane = group(262, 48, path("M0 26l74-26c10-2 14 6 6 12L56 26l8 40-12 4-18-34-22 8-2 14-8 2-4-20-14-12 6-4z", "a-white"), 1.05)
    trail = '<path d="M62 176c20-70 90-124 188-108" class="l-gold" stroke-width="4" stroke-dasharray="2 11"/>'
    case = rect(34, 150, 76, 72, "a-coral", 10) + rect(50, 150, 8, 72, "a-coral2", 0) + rect(86, 150, 8, 72, "a-coral2", 0) + line("M58 150v-14h28v14", "l-ink", 5)
    passport = group(306, 148, rect(0, 0, 54, 74, "a-green", 6) + circle(27, 32, 13, "a-gold2") + rect(14, 54, 26, 5, "a-gold2", 2), 1, 8)
    return ground() + globe + trail + case + passport + plane


def scene_life() -> str:
    boxes = rect(48, 158, 80, 64, "a-gold", 5) + rect(80, 158, 14, 64, "a-gold2", 0) + rect(62, 112, 58, 46, "a-coral", 5) + rect(84, 112, 12, 46, "a-coral2", 0)
    heart = path("M200 126c-30-24-46-40-46-60 0-16 12-28 26-28 10 0 16 6 20 12 4-6 10-12 20-12 14 0 26 12 26 28 0 20-16 36-46 60z", "a-coral")
    pram = path("M262 142h84c0 34-18 52-42 52s-42-18-42-52z", "a-green") + path("M304 142V98c26 0 42 18 42 44z", "a-green2") + line("M262 142l-18-18", "l-ink", 5) + circle(284, 208, 13, "a-ink") + circle(326, 208, 13, "a-ink") + circle(284, 208, 5, "a-white") + circle(326, 208, 5, "a-white")
    return ground() + boxes + heart + person(200, 222, "a-gold", True, 0.72) + pram


def scene_baby() -> str:
    """A cot with a mobile above it, a teddy and a birth certificate."""
    mobile = line("M62 222V44h110", "l-bark", 6) + line("M172 44v18M142 62h60M142 62v20M172 62v30M202 62v20", "l-ink", 3)
    mobile += coin(142, 92, 12) + path("M172 118c-14-10-18-16-18-22 0-10 14-12 18-4 4-8 18-6 18 4 0 6-4 12-18 22z", "a-coral") + circle(202, 94, 12, "a-sky2")
    baby = rect(90, 156, 52, 26, "a-white", 12) + circle(118, 150, 17, "a-skin") + path("M101 147c0-22 34-22 34 0-9-8-25-8-34 0z", "a-hair")
    blanket = path("M136 182c0-26 12-32 34-32h40c14 0 22 12 22 32z", "a-green2")
    cot = "".join(rect(94 + i * 20, 176, 6, 34, "a-gold", 3) for i in range(7)) + rect(76, 170, 168, 10, "a-gold", 5) + rect(76, 202, 168, 10, "a-gold", 5)
    cot += rect(76, 132, 11, 90, "a-gold", 5) + rect(233, 146, 11, 76, "a-gold", 5)
    paper = document(270, 66, 78, 100, 4, 6) + tick(338, 156, 15)
    teddy = circle(290, 178, 8, "a-bark") + circle(318, 178, 8, "a-bark") + circle(304, 208, 17, "a-bark") + circle(304, 186, 14, "a-bark") + circle(304, 190, 6, "a-gold3")
    return ground() + paper + mobile + baby + blanket + cot + teddy


def scene_parent() -> str:
    """A framed photo of two people, a lamp and flowers: remembering someone."""
    frame = rect(146, 46, 112, 132, "a-bark", 8) + rect(156, 56, 92, 112, "a-gold3", 4)
    pair = person(186, 168, "a-green", False, 0.62, True) + person(222, 168, "a-coral", True, 0.56)
    table = rect(64, 184, 272, 12, "a-bark", 5) + rect(82, 194, 10, 30, "a-bark", 3) + rect(308, 194, 10, 30, "a-bark", 3)
    lamp = path("M282 184c-16 0-24-8-24-14h56c0 6-8 14-24 14z", "a-gold") + circle(286, 150, 20, "a-gold3") + path("M286 168c-9-8-6-18 0-28 6 10 9 20 0 28z", "a-coral")
    vase = path("M94 184c-10-12-8-26 0-34h20c8 8 10 22 0 34z", "a-sky2") + line("M104 150v-34M100 152l-14-28M108 152l14-26", "l-green", 3)
    flowers = "".join(circle(x + dx, y + dy, 6, c) for x, y, c in ((104, 108, "a-gold"), (84, 118, "a-coral"), (124, 120, "a-gold")) for dx, dy in ((0, -6), (6, 0), (0, 6), (-6, 0))) + "".join(circle(x, y, 4, "a-white") for x, y in ((104, 108), (84, 118), (124, 120)))
    return ground() + frame + pair + table + lamp + vase + flowers


def scene_paper() -> str:
    folder = path("M56 88a10 10 0 0 1 10-10h50l16 18h90a10 10 0 0 1 10 10v106a10 10 0 0 1-10 10H66a10 10 0 0 1-10-10z", "a-gold")
    lock = rect(258, 128, 92, 78, "a-green", 12) + line("M278 128v-22a26 26 0 0 1 52 0v22", "l-green", 11) + circle(304, 160, 10, "a-gold2") + rect(300, 164, 8, 20, "a-gold2", 3)
    return ground() + document(88, 40, 110, 120, 6, -5) + document(108, 48, 104, 110, 6, 4) + folder + rect(56, 118, 176, 104, "a-gold2", 10) + tick(144, 172, 24) + lock


def scene_trap() -> str:
    board = rect(70, 176, 260, 30, "a-bark", 7) + rect(70, 202, 260, 8, "a-ink2", 4)
    bar = line("M112 176V96h110M112 96l110 80", "l-ink", 6) + circle(112, 176, 9, "a-ink2")
    bait = rect(240, 164, 62, 14, "a-gold2", 5) + coin(271, 140, 26)
    sign = path("M338 48l38 66h-76z", "a-coral") + rect(334, 70, 8, 22, "a-white", 3) + circle(338, 100, 4.5, "a-white")
    shine = line("M271 98v-14M302 110l10-10M240 110l-10-10", "l-gold", 4)
    return ground() + board + bar + bait + shine + sign


def scene_calendar() -> str:
    page = rect(104, 48, 192, 166, "a-white", 14) + path("M104 62a14 14 0 0 1 14-14h164a14 14 0 0 1 14 14v24H104z", "a-coral") + rect(142, 36, 10, 28, "a-ink", 5) + rect(248, 36, 10, 28, "a-ink", 5)
    special = {(0, 1): "a-gold", (1, 3): "a-green", (2, 0): "a-gold", (2, 4): "a-coral"}
    cells = "".join(rect(122 + c * 33, 102 + r * 34, 24, 22, special.get((r, c), "a-soft2"), 5) for r in range(3) for c in range(5))
    return ground() + page + cells + tick(298, 194, 26) + plant(62, 222, 60) + coin_stack(346, 222, 4)


def scene_later() -> str:
    """A tree planted later still grows: an older gardener, a sapling, a clock."""
    clock = circle(312, 92, 44, "a-white") + circle(312, 92, 44, "a-ring") + line("M312 92V64M312 92l20 12", "l-ink", 5) + circle(312, 92, 5, "a-ink")
    clock += "".join(circle(312 + dx, 92 + dy, 3, "a-ink2") for dx, dy in ((0, -34), (34, 0), (0, 34), (-34, 0)))
    can = group(142, 128, rect(0, 14, 44, 36, "a-sky2", 8) + line("M44 28l22-12", "l-sky2", 8) + line("M8 14c0-18 28-18 28 0", "l-sky2", 5))
    drops = "".join(circle(x, y, 3.5, "a-sky2") for x, y in ((214, 150), (220, 162), (210, 168)))
    return ground() + clock + person(92, 222, "a-green", True, 1.2, True) + can + drops + pot(234, 222, 52) + plant(234, 180, 62) + coin_stack(312, 222, 4) + coin(356, 192, 13)


def scene_renting() -> str:
    """A flat with one lit window, a front door key and a signed agreement."""
    flats = rect(48, 54, 124, 168, "a-green2", 8) + rect(40, 46, 140, 14, "a-green", 6)
    flats += "".join(rect(64 + c * 34, 76 + r * 36, 24, 22, "a-gold2" if (r, c) == (1, 1) else "a-mint", 4) for r in range(3) for c in range(3))
    flats += rect(94, 186, 32, 36, "a-coral", 5) + circle(119, 205, 3, "a-gold")
    paper = document(214, 62, 104, 132, 5, 5) + group(214, 62, line("M16 112c8-14 14 8 22-2s12 6 20-4", "l-ink", 3), 1, 5)
    key = group(300, 168, circle(0, 0, 20, "a-gold") + circle(0, 0, 9, "a-bg") + rect(16, -5, 52, 10, "a-gold", 4) + rect(48, 2, 9, 15, "a-gold", 3) + rect(60, 2, 8, 11, "a-gold", 3), 1, 32)
    return ground() + cloud(196, 18, 0.9) + flats + paper + key + plant(196, 222, 40) + coin(344, 88, 14)


def scene_business() -> str:
    """A small shop front with an awning and an open sign."""
    wall = rect(92, 92, 216, 130, "a-white", 6) + rect(92, 210, 216, 12, "a-green", 3)
    awning = "".join(path(f"M{84 + i * 29} 84h29v26a14.5 14.5 0 0 1-29 0z", "a-coral" if i % 2 else "a-gold2") for i in range(8)) + rect(84, 72, 232, 16, "a-green", 5)
    door = rect(228, 134, 56, 78, "a-green2", 5) + rect(236, 144, 40, 34, "a-sky", 3) + circle(274, 186, 4, "a-gold")
    window = rect(110, 134, 100, 58, "a-sky", 5) + rect(110, 176, 100, 16, "a-bark", 3) + coin(134, 162, 12) + rect(152, 150, 20, 26, "a-coral", 3) + rect(180, 156, 18, 20, "a-gold", 3)
    sign = line("M150 40l-14 32M250 40l14 32", "l-soft", 3) + rect(140, 26, 120, 30, "a-ink", 8) + tick(162, 41, 9) + rect(180, 37, 62, 8, "a-gold2", 4)
    return ground() + wall + door + window + awning + sign + plant(62, 222, 58) + coin_stack(346, 222, 6)


def scene_glossary() -> str:
    """An open book with a magnifying glass over one word."""
    left = path("M200 92c-28-18-72-22-118-12v118c46-10 90-6 118 12z", "a-white")
    right = path("M200 92c28-18 72-22 118-12v118c-46-10-90-6-118 12z", "a-white")
    cover = path("M70 92h260v122H70z", "a-green") + path("M200 214c-12-8-26-12-40-14h80c-14 2-28 6-40 14z", "a-green2")
    words = "".join(rect(100, 104 + i * 18, 78 if i % 2 else 60, 7, "a-soft2", 3) for i in range(5)) + "".join(rect(222, 104 + i * 18, 60 if i % 2 else 76, 7, "a-soft2", 3) for i in range(5))
    lens = line("M286 180l34 34", "l-ink", 12) + circle(264, 156, 34, "a-sky") + circle(264, 156, 34, "a-ring") + rect(244, 150, 40, 11, "a-coral", 4)
    bubbles = coin(108, 48, 15) + rect(150, 28, 62, 28, "a-coral", 10) + rect(162, 39, 38, 6, "a-white", 3) + rect(232, 40, 48, 24, "a-gold2", 9) + rect(242, 49, 28, 6, "a-white", 3)
    return ground() + cover + left + right + words + lens + bubbles


def scene_calculator() -> str:
    body = rect(136, 44, 128, 178, "a-green", 20) + rect(152, 62, 96, 34, "a-mint", 8) + rect(204, 74, 32, 10, "a-green2", 4)
    keys = "".join(
        rect(152 + 34 * col, 110 + 26 * row, 28, 18, "a-gold" if (row, col) == (3, 2) else "a-coral" if col == 2 else "a-white", 6)
        for row in range(4) for col in range(3)
    )
    return ground() + coin_stack(84, 222, 5) + plant(84, 172, 58) + body + keys + coin_stack(318, 222, 3) + coin(318, 150, 20) + coin(292, 62, 13) + tick(262, 48, 17)


SCENES = {
    1: scene_basics, 2: scene_two_paths, 3: scene_salary, 4: scene_accounts, 5: scene_umbrella,
    6: scene_shield, 7: scene_growth, 8: scene_balance, 9: scene_tax, 10: scene_beach, 11: scene_later, 18: scene_business,
    12: scene_card, 13: scene_renting, 14: scene_home, 15: scene_car, 16: scene_studies, 17: scene_travel,
    19: scene_life, 20: scene_baby, 21: scene_parent, 22: scene_paper, 23: scene_trap, 24: scene_calendar,
}


def scene(number: int) -> str:
    """The chapter's illustration, or an empty string if none is drawn yet."""
    draw = SCENES.get(number)
    if draw is None:
        return ""
    return f'<svg class="sm-art" viewBox="0 0 {W} {H}" aria-hidden="true" focusable="false">{draw()}</svg>'


def glossary_scene() -> str:
    """Illustration for the glossary page."""
    return f'<svg class="sm-art" viewBox="0 0 {W} {H}" aria-hidden="true" focusable="false">{scene_glossary()}</svg>'


def profile_scene() -> str:
    """Illustration for the My profile page: a person beside a card with their ticks."""
    card = rect(196, 62, 150, 160, "a-white", 14) + "".join(tick(222, 96 + i * 42, 12) + rect(246, 91 + i * 42, 82 if i != 1 else 60, 10, "a-soft2", 5) for i in range(3))
    drawn = ground() + card + person(120, 222, "a-green", False, 1.5) + plant(362, 222, 54)
    return f'<svg class="sm-art" viewBox="0 0 {W} {H}" aria-hidden="true" focusable="false">{drawn}</svg>'


def calculator_scene() -> str:
    """Illustration for the calculators page."""
    return f'<svg class="sm-art" viewBox="0 0 {W} {H}" aria-hidden="true" focusable="false">{scene_calculator()}</svg>'


def hero_scene() -> str:
    """Home page: a path from a first coin, past growing plants, to a home at sunrise."""
    sky = circle(430, 118, 84, "a-gold3") + circle(430, 118, 58, "a-gold2") + circle(430, 118, 40, "a-gold")
    hills = (
        path("M0 420c40-110 130-196 250-190 110 6 200 44 350-32v222H0z", "a-hill1")
        + path("M0 420c60-84 160-126 290-120 120 6 200 22 310-26v146H0z", "a-hill2")
        + path("M0 420c90-48 200-72 330-62 110 8 190 6 270-14v76H0z", "a-hill3")
    )
    trail = '<path d="M286 398c50-10 70-34 96-62s54-60 92-74" class="l-white" stroke-width="5" stroke-dasharray="3 14"/>'
    grown = coin_stack(330, 362, 3, 46) + plant(330, 332, 44) + coin_stack(404, 366, 5, 46) + plant(404, 316, 66)
    people = person(240, 424, "a-sky2", True, 1.02, True) + person(80, 424, "a-gold", False, 1.08) + person(160, 424, "a-coral", True, 1.2)
    plane = group(188, 60, path("M0 26l74-26c10-2 14 6 6 12L56 26l8 40-12 4-18-34-22 8-2 14-8 2-4-20-14-12 6-4z", "a-white"), 0.9)
    extras = cloud(44, 74, 1.15) + cloud(300, 40, 0.9) + plane + coin(84, 226, 17) + coin(300, 168, 13)
    return (
        '<svg class="sm-art sm-art--hero" viewBox="0 0 600 420" role="img" '
        'aria-label="People of different ages looking out over hills at sunrise, with plants growing from stacks of coins on the way to a house">'
        + sky + extras + hills + trail + house(486, 262, 0.82) + grown + people + "</svg>"
    )
