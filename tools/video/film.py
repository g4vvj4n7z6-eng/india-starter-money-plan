"""Turns a script and its recorded timings into a HyperFrames composition."""

from __future__ import annotations

import html
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import site_art  # noqa: E402

from . import hindi  # noqa: E402
from .props import PEOPLE, prop  # noqa: E402
from .script import anchor_time  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
WIDTH, HEIGHT = 1920, 1080
GROUND_Y = 690
TINTS = ("#e2f2ea", "#fdeccf", "#dcecf5", "#fbe0d6")
BAR_COLOURS = ("#0f8a68", "#8cc3dc", "#ee7b5c", "#5fb896", "#c77a12")
STRONG = "#f2a93b"
OVERLAP = 0.6  # seconds two scenes share while one replaces the other
READING = 1.9  # seconds the last thing to appear stays on screen
EDGE = 0.05
LETTER = 0.57  # average width of a letter in the heavy type, as a share of its size
ART_CSS = (ROOT / "site-assets" / "visuals.css").read_text(encoding="utf-8").split("[data-md-color-scheme", 1)[0]
ART_CLASSES = "\n".join(
    row for row in (ROOT / "site-assets" / "visuals.css").read_text(encoding="utf-8").splitlines() if re.match(r"\.(a|l)-|\[class\^=\"l-\"", row)
).replace("var(--md-text-font-family)", "Poppins")

CSS = """
@font-face { font-family: Poppins; font-weight: 500; src: url('assets/fonts/Poppins-Medium.ttf'); }
@font-face { font-family: Poppins; font-weight: 700; src: url('assets/fonts/Poppins-Bold.ttf'); }
@font-face { font-family: Poppins; font-weight: 800; src: url('assets/fonts/Poppins-ExtraBold.ttf'); }
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: 1920px; height: 1080px; overflow: hidden; background: #e2f2ea; }
#root { position: relative; width: 1920px; height: 1080px; overflow: hidden; font-family: Poppins; color: #1f2a2e; }
.scene { position: absolute; inset: 0; overflow: hidden; }
.panel { position: absolute; inset: 0; background: var(--sm-panel); overflow: hidden; }
.cam { position: absolute; inset: 0; transform-origin: 50% 55%; }
.abs { position: absolute; }
.t { position: absolute; font-weight: 800; letter-spacing: -0.03em; line-height: 1.12; }
.title { left: 130px; top: 84px; width: 1660px; font-size: 72px; }
.val { font-weight: 800; letter-spacing: -0.03em; line-height: 1.05; color: #0f5c4d; white-space: nowrap; }
.lab { font-weight: 700; line-height: 1.22; }
.sub { font-weight: 500; line-height: 1.3; color: #4d5b5f; }
.mid { text-align: center; }
svg.prop, svg.art { display: block; width: 100%; height: 100%; overflow: visible; }
.bubble { position: absolute; background: #fff; border-radius: 48px; padding: 56px 64px; font-weight: 700; line-height: 1.25; }
.tail { position: absolute; width: 60px; height: 60px; background: #fff; transform: rotate(45deg); }
"""


# Hindi letters hang from a top line and carry signs above and below, so lines need more room and no squeezing.
HINDI_CSS = """
/* The taller lines push the first line down by half the extra height: the margins put it back where an English line sits. */
.t { letter-spacing: 0; line-height: 1.34; margin-top: -0.11em; }
.val { letter-spacing: 0; line-height: 1.3; margin-top: -0.125em; }
.lab { line-height: 1.4; margin-top: -0.09em; }
.sub { line-height: 1.45; margin-top: -0.075em; }
.bubble { line-height: 1.45; margin-top: 0; }
"""
HINDI_WIDER = 1.2  # a Hindi letter takes about this much more room than an English one


def span(text: str) -> int:
    """How long a line is, in English letter-widths."""
    return round(hindi.width(text) * HINDI_WIDER) if hindi.is_hindi(text) else len(text)


def fitted(text: str, width: float, largest: int, smallest: int = 44) -> int:
    """The largest type size at which a line of heavy text fits a width."""
    return int(max(smallest, min(largest, width / (max(span(text), 1) * LETTER))))


AMOUNT = re.compile(r"(₹[\d,.]+) (lakh|crore|लाख|करोड़)")


def esc(text: str) -> str:
    """Safe for the page, with amounts such as ₹2 crore kept on one line."""
    return AMOUNT.sub("\\1\u00a0\\2", html.escape(str(text), quote=False))


class Scene:
    """Collects the markup and movements of one scene. Times are seconds in the film."""

    def __init__(self, index: int, data: dict, timing: list[dict], start: float, end: float) -> None:
        self.index, self.data, self.timing, self.start, self.end = index, data, timing, start, end
        self.parts: list[str] = []
        self.moves: list[str] = []
        self.count = 0
        self.focus: set[str] = set()
        self.arrivals: list[tuple[float, str]] = []  # when each drawing or figure came in

    def add(self, inner: str, css: str = "abs", style: str = "") -> str:
        self.count += 1
        name = f"s{self.index}e{self.count}"
        self.parts.append(f'<div id="{name}" class="{css}" style="{style}">{inner}</div>')
        return f"#{name}"

    def move(self, target: str, before: str, after: str, at: float, seconds: float = 0.6, ease: str = "expo.out", first: bool = True) -> None:
        at = max(self.start + 0.05, min(at, self.end - seconds - EDGE))
        if first and ease != "none":
            self.arrivals.append((at, target))
        self.moves.append(f'tl.fromTo("{target}",{{{before}}},{{{after},duration:{seconds},ease:"{ease}"{"" if first else ",immediateRender:false"}}},{at:.3f});')

    def pop(self, target: str, at: float, seconds: float = 0.6) -> None:
        self.move(target, 'opacity:0', 'opacity:1', at, 0.12, "none")
        self.move(target, 'scale:0.55,y:46,transformOrigin:"50% 100%"', "scale:1,y:0", at, seconds, "back.out(1.6)")

    def drop(self, target: str, at: float) -> None:
        self.move(target, "opacity:0", "opacity:1", at, 0.1, "none")
        self.move(target, 'y:-420,rotation:-8,transformOrigin:"50% 100%"', "y:0,rotation:0", at, 0.75, "bounce.out")

    def wipe(self, target: str, at: float, seconds: float = 0.7) -> None:
        self.move(target, 'clipPath:"inset(-10% 100% -20% 0%)"', 'clipPath:"inset(-10% -5% -20% 0%)"', at, seconds, "power3.inOut")

    def rise(self, target: str, at: float) -> None:
        self.move(target, 'clipPath:"inset(0% 0% 100% 0%)",y:70', 'clipPath:"inset(-10% -10% -20% -10%)",y:0', at, 0.6, "expo.out")

    def keep_alive(self) -> None:
        """A slow push of the camera, and a nod from the newest drawing or figure when a sentence starts and nothing else moves."""
        lively = {t for _, t in self.arrivals if t in self.focus}
        for sentence in self.timing[1:]:
            beat = sentence["start"] + 0.1
            if beat > self.end - 1.4 or any(beat - 1.6 < at < beat + 1.6 for at, _ in self.arrivals):
                continue
            seen = [(at, t) for at, t in self.arrivals if t in lively and at < beat]
            if seen:
                self.moves.append(f'tl.fromTo("{max(seen)[1]}",{{scale:1}},{{scale:1.09,duration:0.26,ease:"sine.out",yoyo:true,repeat:1,immediateRender:false}},{beat:.3f});')
        self.moves.append(f'tl.fromTo("#c{self.index}",{{scale:1}},{{scale:1.045,duration:{self.end - self.start - 2 * EDGE:.3f},ease:"none"}},{self.start + EDGE:.3f});')

    def when(self, phrase: str | None, share: float) -> float:
        """The moment a phrase is said, or a point part-way through the scene's words."""
        first, last = self.timing[0]["start"], self.timing[-1]["start"] + self.timing[-1]["duration"]
        if phrase:
            return anchor_time(self.data, self.timing, phrase) - 0.12
        return first + (last - first) * share

    def item_times(self) -> list[float]:
        """When each item is mentioned, brought forward if needed so the last can still be read."""
        items = self.data.get("items", [])
        latest = self.end - OVERLAP - READING
        return [min(self.when(i.get("at"), 0.12 + 0.76 * n / len(items)), latest - 0.5 * (len(items) - 1 - n)) for n, i in enumerate(items)]

    def shown(self, number: int, at: float) -> float:
        """When an item's drawing arrives: the first one comes early, so the screen is never bare."""
        return min(at, self.start + 0.9) if number == 0 else at

    def title(self) -> None:
        if self.data.get("title"):
            self.wipe(self.add(esc(self.data["title"]), "t title", f"font-size:{fitted(self.data['title'], 1640, 72)}px"), self.start + 0.35)

    def ground(self, y: int = GROUND_Y, left: int = 110, width: int = 1700) -> None:
        name = self.add("", "abs", f"left:{left}px;top:{y}px;width:{width}px;height:14px;border-radius:7px;background:rgba(36,54,59,.16);transform-origin:0 50%")
        self.move(name, "scaleX:0", "scaleX:1", self.start + 0.25, 0.9, "power3.out")

    def picture(self, name: str, x: float, base: float, size: float) -> str:
        target = self.focus_on(prop(name), "abs", f"left:{x - size / 2:.0f}px;top:{base - size:.0f}px;width:{size:.0f}px;height:{size:.0f}px")
        if name not in ("tick", "cross"):
            self.sway(f"{target} svg", 1.0 if name in PEOPLE else 1.8)
        return target

    def focus_on(self, inner: str, css: str, style: str) -> str:
        """Add something the eye should return to: a drawing or a main figure."""
        target = self.add(inner, css, style)
        self.focus.add(target)
        return target

    def sway(self, target: str, degrees: float) -> None:
        """A slow, small rocking for as long as the scene lasts, so a held picture stays alive."""
        side = 1 if self.count % 2 else -1
        swings = max(2, round((self.end - self.start) / 1.9))
        length = (self.end - self.start - 2 * EDGE) / swings
        self.moves.append(f'tl.fromTo("{target}",{{rotation:{-side * degrees},transformOrigin:"50% 100%"}},'
                          f'{{rotation:{side * degrees},duration:{length:.3f},ease:"sine.inOut",yoyo:true,repeat:{swings - 1}}},{self.start + EDGE:.3f});')


def _open(s: Scene, chapter: int) -> None:
    art = site_art.scene(chapter) if chapter else site_art.hero_scene()
    box = re.search(r'viewBox="([^"]+)"', art).group(1)
    inner = re.search(r"<svg[^>]*>(.*)</svg>", art, re.S).group(1)
    s.parts.append(f'<div id="pic{s.index}" class="abs" style="left:800px;top:120px;width:1060px;height:760px;transform-origin:50% 90%"><svg class="art" id="art{s.index}" viewBox="{box}">{inner}</svg></div>')
    s.moves.append(f'gsap.utils.toArray("#art{s.index} > *").forEach((n,i,a)=>{{const t={s.start + 0.1:.3f}+i*Math.min(0.09,1.6/a.length);'
                   'tl.fromTo(n,{opacity:0},{opacity:1,duration:0.1,ease:"none"},t);'
                   'const g=n.getAttribute("transform");if(!g)tl.fromTo(n,{y:34,scale:0.8,transformOrigin:"50% 100%"},{y:0,scale:1,duration:0.6,ease:"back.out(1.5)"},t);});')
    s.focus.add(f"#pic{s.index}")
    s.arrivals.append((s.start + 0.2, f"#pic{s.index}"))
    size = 104 if span(s.data["title"]) <= 34 else 86
    s.wipe(s.add(esc(s.data["title"]), "t", f"left:120px;top:290px;width:760px;font-size:{size}px"), s.start + 0.05, 0.6)
    if s.data.get("sub"):
        s.wipe(s.add(esc(s.data["sub"]), "abs sub", "left:124px;top:720px;width:660px;font-size:44px"), s.when(None, 0.4))


def _talk(s: Scene) -> None:
    s.ground(870, 90, 760)
    s.pop(s.picture(s.data["who"], 440, 874, 640), s.start + 0.15, 0.7)
    if s.data.get("name"):
        s.wipe(s.add(esc(s.data["name"]), "abs lab", "left:120px;top:90px;width:700px;font-size:52px;color:#0f5c4d"), s.when(None, 0.05))
    at = s.when(s.data.get("at"), 0.3)
    text = s.data["bubble"]
    size = 84 if span(text) < 34 else 68 if span(text) < 58 else 58
    has_prop = bool(s.data.get("prop"))
    bubble = s.add(f'<div class="tail" style="left:-24px;top:58%"></div><div style="position:relative">{esc(text)}</div>', "bubble",
                   f"left:860px;top:{130 if has_prop else 250}px;width:930px;font-size:{size}px;transform-origin:0% 60%")
    s.move(bubble, "opacity:0", "opacity:1", at, 0.12, "none")
    s.move(bubble, "scale:0.5", "scale:1", at, 0.6, "back.out(1.5)")
    if has_prop:
        s.drop(s.picture(s.data["prop"], 1440, 890, 330), s.when(s.data.get("prop_at"), 0.62))


def _big(s: Scene) -> None:
    flip = s.index % 2 == 0
    text_x, art_x = (820, 440) if flip else (130, 1470)
    s.title()
    s.ground(850, art_x - 330, 660)
    s.drop(s.picture(s.data["prop"], art_x, 854, 560), s.start + 0.3)
    value = s.data["value"]
    size = fitted(value, 930, 290)
    at = s.when(s.data.get("at") or (value if value.lower() in s.data["say"].lower() else None), 0.3)
    s.rise(s.focus_on(esc(value), "abs val", f"left:{text_x}px;top:{470 - size * 0.8:.0f}px;font-size:{size}px"), at)
    # Hindi letters carry signs above the line, so the label sits a little lower and smaller under the figure.
    label_top, label_size, sub_top, sub_size = (552, 56, 716, 44) if hindi.is_hindi(s.data["label"]) else (536, 62, 710, 46)
    s.wipe(s.add(esc(s.data["label"]), "abs lab", f"left:{text_x + 6}px;top:{label_top}px;width:940px;font-size:{label_size}px"), at + 0.45)
    if s.data.get("sub"):
        s.wipe(s.add(esc(s.data["sub"]), "abs sub", f"left:{text_x + 6}px;top:{sub_top}px;width:900px;font-size:{sub_size}px"), s.when(s.data.get("sub_at"), 0.7))


def _bars(s: Scene) -> None:
    s.title()
    items = s.data["items"]
    top = max(float(i["size"]) for i in items) or 1
    pitch = min(240, 640 // len(items))
    for n, (item, at) in enumerate(zip(items, s.item_times())):
        y = 250 + n * pitch
        width = max(14, 1180 * float(item["size"]) / top)
        colour = STRONG if item.get("strong") else BAR_COLOURS[0]
        height = min(120, pitch - 78)
        track = s.add("", "abs", f"left:130px;top:{y + 60}px;width:1180px;height:{height}px;border-radius:14px;background:rgba(36,54,59,.07);transform-origin:0 50%")
        s.move(track, "scaleX:0", "scaleX:1", s.start + 0.5 + n * 0.1, 0.6, "power3.out")
        s.wipe(s.add(esc(item["label"]), "abs lab", f"left:130px;top:{y}px;width:1500px;font-size:44px"), min(at - 0.1, s.start + 0.7 + n * 0.15), 0.5)
        bar = s.add("", "abs", f"left:130px;top:{y + 60}px;width:{width:.0f}px;height:{height}px;border-radius:14px;background:{colour};transform-origin:0 50%")
        s.move(bar, "scaleX:0", "scaleX:1", at, 0.9, "power3.out")
        s.rise(s.add(esc(item["value"]), "abs val", f"left:{160 + width:.0f}px;top:{y + 60 + height / 2 - 34:.0f}px;font-size:62px"), at + 0.55)


def _versus(s: Scene) -> None:
    left, right = s.data["items"]
    times = s.item_times()
    half = s.add("", "abs", "left:960px;top:0;width:960px;height:1080px;background:rgba(255,255,255,.62)")
    s.move(half, "x:960", "x:0", s.start + 0.3, 0.8, "power3.inOut")
    for item, at, x in ((left, times[0], 480), (right, times[1], 1440)):
        s.pop(s.picture(item["prop"], x, 575, 440), s.shown(0 if x < 960 else 1, at))
        s.wipe(s.add(esc(item["label"]), "abs lab mid", f"left:{x - 420}px;top:600px;width:840px;font-size:64px"), at + 0.2)
        if item.get("value"):
            s.rise(s.add(esc(item["value"]), "abs val mid", f"left:{x - 440}px;top:700px;width:880px;font-size:104px"), at + 0.35)
        if item.get("sub"):
            s.wipe(s.add(esc(item["sub"]), "abs sub mid", f"left:{x - 400}px;top:{820 if item.get('value') else 700}px;width:800px;font-size:42px"), at + 0.5)
        if item.get("mark") in ("tick", "cross"):
            s.pop(s.picture(item["mark"], x + 220, 250, 130), max(at + 0.9, s.when(None, 0.78)), 0.5)


def _steps(s: Scene) -> None:
    s.title()
    items, times = s.data["items"], s.item_times()
    gap = 1700 / len(items)
    xs = [110 + gap * (n + 0.5) for n in range(len(items))]
    size = 400 if len(items) < 4 else 330
    s.ground(GROUND_Y)
    dot = s.add("", "abs", f"left:{xs[0] - 24:.0f}px;top:{GROUND_Y - 17}px;width:48px;height:48px;border-radius:50%;background:#f2a93b;border:8px solid #fff")
    s.move(dot, "scale:0", "scale:1", s.shown(0, times[0]), 0.4, "back.out(2)")
    for n in range(1, len(items)):
        s.move(dot, f"x:{xs[n - 1] - xs[0]:.0f}", f"x:{xs[n] - xs[0]:.0f}", times[n] - 0.3, min(0.6, times[n] - times[n - 1]), "power2.inOut", first=False)
    for item, at, x in zip(items, times, xs):
        s.pop(s.picture(item["prop"], x, GROUND_Y - 18, size), s.shown(xs.index(x), at))
        y = GROUND_Y + 44
        if item.get("value"):
            s.rise(s.add(esc(item["value"]), "abs val mid", f"left:{x - gap / 2:.0f}px;top:{y}px;width:{gap:.0f}px;font-size:{64 if len(items) < 4 else 54}px"), at + 0.25)
            y += 74
        s.wipe(s.add(esc(item["label"]), "abs lab mid", f"left:{x - gap / 2 + 14:.0f}px;top:{y}px;width:{gap - 28:.0f}px;font-size:{46 if len(items) < 4 else 40}px"), at + 0.3, 0.5)


def _split(s: Scene) -> None:
    s.title()
    items, times = s.data["items"], s.item_times()
    total = sum(float(i["size"]) for i in items)
    whole = s.add("", "abs", "left:130px;top:560px;width:1660px;height:150px;border-radius:28px;background:#fff;transform-origin:0 50%")
    s.move(whole, "scaleX:0", "scaleX:1", s.start + 0.5, 0.8, "power3.out")
    x = 130.0
    for n, (item, at) in enumerate(zip(items, times)):
        width = 1660 * float(item["size"]) / total
        ends = f"{28 if n == 0 else 6}px {28 if n == len(items) - 1 else 6}px {28 if n == len(items) - 1 else 6}px {28 if n == 0 else 6}px"
        part = s.add("", "abs", f"left:{x + 3:.0f}px;top:560px;width:{width - 6:.0f}px;height:150px;border-radius:{ends};background:{STRONG if item.get('strong') else BAR_COLOURS[n % 4]};transform-origin:0 50%")
        s.move(part, "scaleX:0", "scaleX:1", at, 0.7, "power3.inOut")
        size = min(250, max(150, width * 0.62))
        s.pop(s.picture(item["prop"], x + width / 2, 536, size), at + 0.3)
        s.rise(s.add(esc(item["value"]), "abs val mid", f"left:{x:.0f}px;top:730px;width:{width:.0f}px;font-size:{76 if width > 330 else 58}px"), at + 0.35)
        s.wipe(s.add(esc(item["label"]), "abs lab mid", f"left:{x:.0f}px;top:826px;width:{width:.0f}px;font-size:{42 if width > 330 else 36}px"), at + 0.45, 0.5)
        x += width


def _grow(s: Scene) -> None:
    s.title()
    items, times = s.data["items"], s.item_times()
    gap = 1700 / len(items)
    top = max(float(i["size"]) for i in items)
    s.ground(780)
    for n, (item, at) in enumerate(zip(items, times)):
        x = 110 + gap * (n + 0.5)
        height = max(60, 360 * float(item["size"]) / top)
        plant = f'<svg class="prop" viewBox="0 0 {300} {height + 60:.0f}" overflow="visible">{site_art.pot(150, height + 60, 110)}{site_art.plant(150, height + 24, height)}</svg>'
        node = s.add(plant, "abs", f"left:{x - 150:.0f}px;top:{780 - height - 60:.0f}px;width:300px;height:{height + 60:.0f}px;transform-origin:50% 100%")
        s.move(node, "opacity:0", "opacity:1", at, 0.1, "none")
        s.move(node, "scaleY:0.12,scaleX:0.6", "scaleY:1,scaleX:1", at, 1.1, "back.out(1.2)")
        s.rise(s.add(esc(item["value"]), "abs val mid", f"left:{x - gap / 2:.0f}px;top:{780 - height - 185:.0f}px;width:{gap:.0f}px;font-size:66px"), at + 0.6)
        s.wipe(s.add(esc(item["label"]), "abs lab mid", f"left:{x - gap / 2:.0f}px;top:816px;width:{gap:.0f}px;font-size:46px"), min(at + 0.1, s.start + 0.7 + n * 0.15), 0.5)


def _myth(s: Scene) -> None:
    wrong_at, right_at = s.when(s.data.get("wrong_at"), 0.05), s.when(s.data.get("at"), 0.55)
    size = 78 if span(s.data["wrong"]) < 42 else 64
    bubble = s.add(f'“{esc(s.data["wrong"])}”', "bubble", f"left:130px;top:120px;width:1280px;font-size:{size}px;color:#56696d;transform-origin:0% 100%")
    s.move(bubble, "opacity:0", "opacity:1", wrong_at, 0.12, "none")
    s.move(bubble, "scale:0.7", "scale:1", wrong_at, 0.6, "back.out(1.4)")
    s.pop(s.picture("cross", 1500, 370, 210), right_at - 0.65, 0.45)
    s.wipe(s.add(esc(s.data["right"]), "t", "left:520px;top:560px;width:1260px;font-size:82px;color:#0f5c4d"), right_at, 0.9)
    s.ground(880, 110, 380)
    s.drop(s.picture(s.data.get("prop", "magnifier"), 300, 884, 330), s.start + 0.5)


def _date(s: Scene) -> None:
    at = s.when(s.data.get("at"), 0.25)
    page = s.add("", "abs", "left:150px;top:150px;width:660px;height:700px;border-radius:44px;background:#fff;transform-origin:50% 0")
    s.move(page, "rotationX:70,opacity:0,transformPerspective:1400", "rotationX:0,opacity:1", s.start + 0.2, 0.8, "power3.out")
    head = s.add(esc(s.data["month"]), "abs lab mid", "left:150px;top:150px;width:660px;height:170px;border-radius:44px 44px 0 0;background:#ee7b5c;color:#fff;font-size:76px;line-height:170px")
    s.move(head, "opacity:0", "opacity:1", s.start + 0.7, 0.2, "none")
    day = str(s.data["day"])
    s.rise(s.add(esc(day), "abs val mid", f"left:150px;top:{400 if len(day) < 3 else 460}px;width:660px;font-size:{360 if len(day) < 3 else 170}px"), at)
    s.wipe(s.add(esc(s.data["label"]), "t", "left:900px;top:240px;width:900px;font-size:86px"), at + 0.35, 0.8)
    if s.data.get("prop"):
        s.pop(s.picture(s.data["prop"], 1100, 890, 330), s.when(s.data.get("sub_at"), 0.6))
    if s.data.get("sub"):
        s.wipe(s.add(esc(s.data["sub"]), "abs sub", f"left:{1300 if s.data.get('prop') else 904}px;top:640px;width:{500 if s.data.get('prop') else 860}px;font-size:46px"), s.when(s.data.get("sub_at"), 0.65))


def _flow(s: Scene) -> None:
    s.title()
    items, times = s.data["items"], s.item_times()
    gap = 1660 / len(items)
    xs = [130 + gap * (n + 0.5) for n in range(len(items))]
    for n, (item, at, x) in enumerate(zip(items, times, xs)):
        s.pop(s.picture(item["prop"], x, 650, 400), s.shown(n, at))
        y = 676
        if item.get("value"):
            s.rise(s.add(esc(item["value"]), "abs val mid", f"left:{x - gap / 2:.0f}px;top:{y}px;width:{gap:.0f}px;font-size:{fitted(item['value'], gap - 60, 76)}px"), at + 0.3)
            y += 90
        s.wipe(s.add(esc(item["label"]), "abs lab mid", f"left:{x - gap / 2 + 10:.0f}px;top:{y}px;width:{gap - 20:.0f}px;font-size:48px"), at + 0.3, 0.5)
        if n:
            start_x = xs[n - 1] + 200
            length = gap - 400
            arrow = s.add(f'<svg viewBox="0 0 {length:.0f} 60" style="width:100%;height:100%;overflow:visible"><path d="M8 30H{length - 14:.0f}M{length - 40:.0f} 8L{length - 12:.0f} 30L{length - 40:.0f} 52" class="l-ink" stroke-width="12"/></svg>', "abs", f"left:{start_x:.0f}px;top:440px;width:{length:.0f}px;height:60px")
            s.wipe(arrow, at - 0.35, 0.45)


def _guard(s: Scene) -> None:
    s.title()
    items, times = s.data["items"], s.item_times()
    s.ground(870, 1090, 700)
    s.pop(s.picture(s.data["prop"], 1440, 874, 520 if s.data.get("title") else 600), s.start + 0.3, 0.7)
    top = 250 if s.data.get("title") else 130
    pitch = min(200, (880 - top) // len(items))
    for n, (item, at) in enumerate(zip(items, times)):
        y = top + n * pitch
        icon = s.picture(item["prop"], 230, y + pitch - 20, pitch - 30)
        s.move(icon, "opacity:0", "opacity:1", s.shown(n, at), 0.1, "none")
        s.move(icon, "x:-420,rotation:-30", "x:0,rotation:0", s.shown(n, at), 0.7, "back.out(1.3)")
        s.wipe(s.add(esc(item["label"]), "abs lab", f"left:380px;top:{y + pitch / 2 - 44:.0f}px;width:720px;font-size:56px"), at + 0.2, 0.5)
    s.wipe(s.add(esc(s.data["label"]), "abs lab mid", f"left:1080px;top:{190 if s.data.get('title') else 120}px;width:720px;font-size:50px;color:#0f5c4d"), s.when(s.data.get("at"), 0.8))


def _list(s: Scene) -> None:
    items, times = s.data["items"], s.item_times()
    sheet = s.add("", "abs", "left:130px;top:80px;width:1180px;height:830px;border-radius:36px;background:#fff")
    s.move(sheet, "y:900,rotation:4", "y:0,rotation:0", s.start + 0.2, 0.8, "expo.out")
    s.wipe(s.add(esc(s.data["title"]), "t", "left:200px;top:130px;width:1040px;font-size:62px;color:#0f5c4d"), s.start + 0.7)
    pitch = min(136, 620 // len(items))
    for n, (item, at) in enumerate(zip(items, times)):
        y = 260 + n * pitch
        box = s.add("", "abs", f"left:200px;top:{y}px;width:72px;height:72px;border-radius:18px;border:8px solid #cfe9df")
        s.move(box, "scale:0", "scale:1", s.start + 0.9 + n * 0.08, 0.4, "back.out(1.6)")
        s.wipe(s.add(esc(item["label"]), "abs lab", f"left:310px;top:{y + 4}px;width:960px;font-size:52px"), at, 0.5)
        s.pop(s.picture("tick", 236, y + 72, 72), at + 0.45, 0.4)
    s.ground(870, 1380, 420)
    s.pop(s.picture(s.data.get("prop", "asha"), 1590, 874, 460), s.start + 0.5, 0.7)


def _close(s: Scene) -> None:
    s.parts.append('<div class="abs" style="left:0;top:820px;width:1920px;height:260px;background:#0b4a3e"></div>')
    cast = s.data.get("cast") or ["joseph", "asha", "arjun"]
    for n, name in enumerate(cast):
        s.pop(s.picture(name, 1190 + n * 250, 822, 400 + 40 * (n % 2)), s.start + 0.25 + n * 0.14, 0.7)
    size = 104 if span(s.data["title"]) < 36 else 84
    s.wipe(s.add(esc(s.data["title"]), "t", f"left:130px;top:150px;width:{1000}px;font-size:{size}px;color:#fff"), s.when(s.data.get("at"), 0.1), 0.9)
    if s.data.get("sub"):
        s.wipe(s.add(esc(s.data["sub"]), "abs lab", "left:134px;top:860px;width:1500px;font-size:44px;color:#ffd384"), s.when(None, 0.6))


DRAW = {"talk": _talk, "big": _big, "bars": _bars, "versus": _versus, "steps": _steps, "split": _split, "grow": _grow, "myth": _myth,
        "date": _date, "flow": _flow, "guard": _guard, "list": _list, "close": _close}


def _enter(index: int, start: float) -> str:
    """How a scene replaces the one before it. Three ways, taken in turn."""
    if index == 0:
        return ""
    name, before = f"#p{index}", f"#p{index - 1}"
    style = index % 3
    if style == 1:
        return (f'tl.fromTo("{name}",{{xPercent:100}},{{xPercent:0,duration:{OVERLAP},ease:"power3.inOut"}},{start:.3f});'
                f'tl.fromTo("{before}",{{xPercent:0}},{{xPercent:-30,duration:{OVERLAP - 0.02},ease:"power3.inOut"}},{start:.3f});')
    if style == 2:
        return f'tl.fromTo("{name}",{{clipPath:"circle(0% at 50% 62%)"}},{{clipPath:"circle(120% at 50% 62%)",duration:{OVERLAP},ease:"power2.inOut"}},{start:.3f});'
    return (f'tl.fromTo("{name}",{{yPercent:100}},{{yPercent:0,duration:{OVERLAP},ease:"power3.inOut"}},{start:.3f});'
            f'tl.fromTo("{before}",{{yPercent:0}},{{yPercent:-30,duration:{OVERLAP - 0.02},ease:"power3.inOut"}},{start:.3f});')


def composition(script: dict, timing: dict) -> str:
    """The film as one HTML page. `timing` comes from the voice recording."""
    chapter = int(script.get("chapter", 0))
    scenes, total = script["scenes"], timing["duration"]
    starts = [0.0] + [max(t[0]["start"] - 0.45, 0) for t in timing["scenes"][1:]]
    blocks, moves = [], []
    for i, data in enumerate(scenes):
        end = min(starts[i + 1] + OVERLAP, total) if i + 1 < len(scenes) else total
        s = Scene(i, data, timing["scenes"][i], starts[i], end)
        _open(s, chapter) if data["kind"] == "open" else DRAW[data["kind"]](s)
        s.keep_alive()
        tint = "#0f5c4d" if data["kind"] == "close" else TINTS[(i + chapter) % len(TINTS)]
        blocks.append(
            f'<section id="scene{i}" class="scene clip" data-start="{starts[i]:.3f}" data-duration="{end - starts[i]:.3f}" data-track-index="{i % 2 + 1}" style="z-index:{i + 1}">'
            f'<div id="p{i}" class="panel" style="--sm-panel:{tint}"><div id="c{i}" class="cam">{"".join(s.parts)}</div></div></section>')
        moves += [_enter(i, starts[i]), *s.moves]
    joined = "\n".join(blocks)
    in_hindi = hindi.is_hindi(script["title"])
    return f"""<!doctype html>
<html lang="{'hi' if in_hindi else 'en'}"><head><meta charset="UTF-8"><title>{esc(script['title'])}</title>
<script src="assets/gsap.min.js"></script>
<style>{ART_CSS}
{ART_CLASSES}
{CSS}{HINDI_CSS if in_hindi else ""}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total:.3f}" data-width="{WIDTH}" data-height="{HEIGHT}">
{joined}
<audio id="voice" src="assets/voice.wav" data-start="0" data-duration="{total:.3f}" data-track-index="9" data-volume="1"></audio>
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(m for m in moves if m)}
window.__timelines["main"] = tl;
</script></body></html>
"""
