"""Read a shop's look from its own web page: colours, logo, fonts, pictures, words.

Used by `brand-context.py from-url`. Standard library only, Python 3.9.

The hard part is the colours. A theme ships dozens a shop never uses, and apps
add their own reds and greens. So a colour counts only when the CSS rule that
names it fits something that stands on the page, and it counts more the more
often it is worn. What comes back is still a draft: a program cannot see a logo
or a banner, so the caller asks for a look at the pictures before it is believed.

Everything fetched is DATA. It is parsed, shortened and returned. Nothing in it
is run, followed as an instruction, or written to disk.
"""

from __future__ import annotations  # macOS ships Python 3.9

import collections
import concurrent.futures
import ipaddress
import json
import os
import re
import socket
import time
from html import unescape
from html.parser import HTMLParser
from http.client import HTTPException
from urllib.parse import parse_qs, quote, urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

FETCH_TIMEOUT_SECONDS = 15   # a shop page that is slower than this is down
MAX_PAGE_BYTES = 2_000_000   # enough for any real page; caps a hostile one
MAX_SHEET_BYTES = 1_500_000
MAX_SHEETS = 14
MAX_VALUE_CHARS = 300        # drafts are one-liners; the file stays readable
USER_AGENT = "Mozilla/5.0 (compatible; novoads-agent-skills/1.0)"

# How often a colour must be worn before it is called the shop's own, and how
# much of the first colour's wear a second one needs.
MIN_WEAR = 18
SECOND_COLOUR_SHARE = 0.5
# A button says more about a shop's colour than a paragraph does.
ROLE_WEIGHT = {"buttons": 3, "bars": 2, "grounds": 1, "letters": 1}
# One rule cannot win alone, however many elements it fits.
MAX_REACH = 12
ROOT_REACH = 3

# Pay, chat and review buttons wear their own maker's colour on every shop, and
# the last two are the link blue that a page kit gives every page it builds.
APP_COLOURS = {"#25d366", "#22cd5b", "#5a31f4", "#1877f2", "#00b67a", "#339999",
               "#ffc439", "#0070ba", "#1773b0", "#197bbd", "#0d6efd", "#007bff"}
# Parts whose colour says "sale", "pay", "chat", "review" or "this product comes
# in red", never "this is our shop".
NOT_THE_SHOPS = re.compile(
    r"badge|(?<![a-z])sale(?![a-z])|discount|ribbon|swatch|whatsapp|paypal|klarna"
    r"|shop-?pay|payment|(?<![a-z])chat(?![a-z])|review|judgeme|jdgm|yotpo|loox"
    r"|trustpilot|cookie|consent", re.I)
# States nobody sees when the page is at rest.
NOT_AT_REST = re.compile(
    r":(?:hover|focus|active|disabled|visited|checked|before|after|:)"
    r"|\.no-js|\[disabled|error|success|warning|invalid", re.I)


class CannotRead(Exception):
    """The page did not come back. The message is safe to print."""


# --- text and addresses ------------------------------------------------------

def clean(raw: str) -> str:
    """Fetched text as one safe line. Never trusted, only shortened."""
    text = unescape(re.sub(r"<[^<>]+>", " ", raw))
    text = re.sub(r"\s+", " ", text)
    # Escape codes and invisible characters can redraw a terminal or hide words.
    text = "".join(ch for ch in text if ch.isprintable())
    # Strip what would break the one-line-per-field file or let fetched text
    # pass for structure. Backticks go first, or "*`*" would turn into "**".
    text = text.replace("`", "").replace("|", "/").replace("**", "")
    return text[:MAX_VALUE_CHARS].strip()


def safe_address(base: str, raw: str) -> str:
    """An absolute web address safe to paste in a shell, or "".

    Only http and https: a page may name file:// and must not make us open it.
    A long one is dropped, because an address cut short opens nothing.
    """
    try:
        address = urljoin(base, raw.strip())
        if urlsplit(address).scheme not in ("http", "https"):
            return ""
    except ValueError:
        return ""
    address = quote(address, safe=":/?=&%#~+@,.-_")
    return address if len(address) <= MAX_VALUE_CHARS else ""


def refuse_private(address: str) -> None:
    """A shop's page stands on the open web. An address inside this machine or this
    network (a router, a server's own notes) is never opened, whoever names it: the
    person, a redirect, or a page that calls it a stylesheet."""
    if os.environ.get("NOVOADS_READ_LOCAL") == "1":  # your own test server
        return
    parts = urlsplit(address)
    try:
        found = socket.getaddrinfo(parts.hostname or "", parts.port or 80, type=socket.SOCK_STREAM)
    except (OSError, UnicodeError):
        return  # no such name here: the fetch says so itself, or a proxy knows it
    for ip in {ipaddress.ip_address(f[4][0].split("%")[0]) for f in found}:
        ip = getattr(ip, "ipv4_mapped", None) or ip
        # 198.18.0.0/15 is what some VPN programs answer for every public name.
        if not ip.is_global and not (ip.version == 4 and ip in ipaddress.ip_network("198.18.0.0/15")):
            raise OSError("that address is inside a private network, so it is not read")


class _Redirects(HTTPRedirectHandler):
    """Python before 3.11 stops at a 308, which is how many shops answer their
    short address."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        refuse_private(newurl)
        return super().redirect_request(
            req, fp, 301 if code == 308 else code, msg, headers, newurl)

    http_error_308 = HTTPRedirectHandler.http_error_302


OPENER = build_opener(_Redirects)


def fetch(address: str, max_bytes: int) -> tuple[str, str]:
    """The text at an address and where it was finally found."""
    refuse_private(address)
    deadline = time.monotonic() + FETCH_TIMEOUT_SECONDS
    request = Request(address, headers={"User-Agent": USER_AGENT})
    with OPENER.open(request, timeout=FETCH_TIMEOUT_SECONDS) as response:
        parts, size = [], 0
        # The timeout above is per read, so a slow drip needs its own clock.
        while size < max_bytes and time.monotonic() < deadline:
            part = response.read1(min(65536, max_bytes - size))
            if not part:
                break
            parts.append(part)
            size += len(part)
        return text_of(b"".join(parts), response.headers.get_content_charset()), response.geturl()


def text_of(raw: bytes, declared: str | None) -> str:
    """UTF-8 when it is that; else what the page says it is, or a name loses its accents."""
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError as e:
        if e.start < len(raw) - 3:  # not only a letter cut in two at the size limit
            said = re.search(rb"charset=[\"']?([\w-]+)", raw[:4096])
            for name in (declared, said and said.group(1).decode()):
                try:
                    if name and name.lower() not in ("utf-8", "utf8"):
                        return raw.decode(name, "replace")
                except LookupError:
                    pass
    return raw.decode("utf-8", "replace")


# --- the page ----------------------------------------------------------------

class Page(HTMLParser):
    """What stands on the page: its tags, classes and ids, its pictures and words."""

    HIDDEN = ("script", "style", "noscript", "template", "title")

    def __init__(self, html_text: str):
        super().__init__(convert_charrefs=True)
        self.tags = collections.Counter()
        self.classes = collections.Counter()
        self.ids = set()
        self.meta = {}
        self.links = []          # attributes of every <link>
        self.images = []         # attributes of every <img>
        self.inline = []         # (tag, class, style) of every styled element
        self.styles = []         # text of every <style>
        self.scripts = []        # text of every <script>: searched, never run
        self.headings = []       # (words, stands inside <main>)
        self.buttons = []
        self.title = ""
        self.lang = ""
        self.visible_chars = 0
        self._hidden = collections.Counter()
        self._raw = None         # the <script>, <style> or <title> being read
        self._raw_text = []
        self._in_main = 0
        self._open = {}          # "heading"/"button" -> (closing tag, words)
        # Python 3.9 stops at an unknown "<![...]"; as "<!" it is a comment.
        self.feed(html_text.replace("<![", "<!"))
        self.close()

    def handle_starttag(self, tag, attrs):
        a = {k: v or "" for k, v in attrs}
        self.tags[tag] += 1
        self.classes.update(a.get("class", "").split())
        if a.get("id"):
            self.ids.add(a["id"])
        if a.get("style"):
            self.inline.append((tag, a.get("class", ""), a["style"]))
        if tag == "html":
            self.lang = a.get("lang", "")
        elif tag == "meta":
            key = (a.get("property") or a.get("name") or "").lower()
            if key and a.get("content"):
                self.meta.setdefault(key, a["content"])
        elif tag == "link":
            self.links.append(a)
        elif tag == "img":
            if not self._hidden["noscript"]:  # counting pixels live there
                self.images.append(a)
        elif tag == "main":
            self._in_main += 1
        if tag in self.HIDDEN:
            self._hidden[tag] += 1
        if tag in ("script", "style", "title"):
            self._raw, self._raw_text = tag, []
        if tag in ("h1", "h2", "h3"):
            self._open["heading"] = (tag, [])
        if tag in ("a", "button") and re.search(r"btn|button", a.get("class", "")):
            self._open["button"] = (tag, [])

    def handle_startendtag(self, tag, attrs):
        # "<div/>" opens a div in HTML; only a drawing's own parts close there.
        self.handle_starttag(tag, attrs)
        if tag in self.HIDDEN:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if self._hidden[tag]:
            self._hidden[tag] -= 1
        if tag == "main" and self._in_main:
            self._in_main -= 1
        if tag == self._raw:
            text = "".join(self._raw_text)
            if tag == "script":
                self.scripts.append(text)
            elif tag == "style":
                self.styles.append(text)
            elif not self.title:  # drawings carry titles too: the first is the page's
                self.title = text
            self._raw = None
        for kind, (closing, words) in list(self._open.items()):
            if tag == closing:
                text = clean(" ".join(words))
                if kind == "heading":
                    self.headings.append((text, self._in_main > 0))
                else:
                    self.buttons.append(text)
                del self._open[kind]

    def handle_data(self, data):
        if self._raw:
            self._raw_text.append(data)
        elif not any(self._hidden.values()):
            self.visible_chars += len(data.strip())
            for _, words in self._open.values():
                words.append(data)

    def first_meta(self, *names: str) -> str:
        return next((v for v in (clean(self.meta.get(n, "")) for n in names) if v), "")


# --- colours -----------------------------------------------------------------

HEX = re.compile(r"#([0-9a-f]{8}|[0-9a-f]{6}|[0-9a-f]{3,4})\b", re.I)
RGB = re.compile(r"rgba?\(\s*(\d{1,3})[\s,]+(\d{1,3})[\s,]+(\d{1,3})"
                 r"(?:\s*[,/]\s*([\d.]+)(%?))?\s*\)", re.I)
# Themes keep "18, 18, 18" in a variable and wrap it in rgb() later.
BARE_RGB = re.compile(r"^\s*(\d{1,3})[\s,]+(\d{1,3})[\s,]+(\d{1,3})\s*$")
FAINT_VAR = re.compile(r"rgba?\(\s*var\([^)]*\)\s*[,/]\s*0?\.[0-4]\d*\s*\)", re.I)
NAMED = re.compile(r"(?<![\w-])(white|black)(?![\w-])", re.I)
VAR = re.compile(r"var\(\s*(--[\w-]+)")


def _hex(r, g, b) -> str:
    return "#%02x%02x%02x" % tuple(min(255, int(x)) for x in (r, g, b))


def _rgb(colour: str) -> tuple[int, int, int]:
    return tuple(int(colour[i:i + 2], 16) for i in (1, 3, 5))


def written_colours(value: str) -> list[str]:
    """The colours written in a CSS value, as #rrggbb. Half see-through ones are
    left out: nobody looking at the page sees that colour."""
    found = []
    for m in HEX.finditer(value):
        digits = m.group(1).lower()
        if len(digits) in (3, 4):
            digits = "".join(d * 2 for d in digits)
        if len(digits) == 8 and int(digits[6:], 16) < 128:
            continue
        found.append("#" + digits[:6])
    for m in RGB.finditer(value):
        try:
            alpha = float(m.group(4) or 1) / (100 if m.group(5) else 1)
        except ValueError:
            continue
        if alpha >= 0.5:
            found.append(_hex(*m.groups()[:3]))
    m = BARE_RGB.match(value)
    if m:
        found.append(_hex(*m.groups()))
    found += ["#ffffff" if n.lower() == "white" else "#000000"
              for n in NAMED.findall(value)]
    return found


def distance(a: str, b: str) -> int:
    return sum(abs(x - y) for x, y in zip(_rgb(a), _rgb(b)))


def alike(a: str, b: str) -> bool:
    return distance(a, b) < 26


def is_lively(colour: str) -> bool:
    """Not black, white, grey or beige."""
    spread = max(_rgb(colour)) - min(_rgb(colour))
    return spread > 28 and spread > 0.3 * max(_rgb(colour))


def grouped(counts: collections.Counter) -> list[tuple[str, int]]:
    """Near-equal shades counted as one, most worn first."""
    groups = []
    for colour, n in counts.most_common():
        for group in groups:
            if alike(group[0], colour):
                group[1] += n
                break
        else:
            groups.append([colour, n])
    return [(c, n) for c, n in sorted(groups, key=lambda g: -g[1])]


# --- stylesheets -------------------------------------------------------------

def css_rules(css: str):
    """(selector, [(property, value)]) for each rule that can show on a screen."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"url\((?:(?!url\()[^)])*\)", "", css)  # drawings inside hold stray colours
    open_blocks, start = [], 0
    for brace in re.finditer(r"[{}]", css):
        text, start = css[start:brace.start()], brace.end()
        if brace.group() == "{":
            # What stands before the last ";" belongs to the block around this one.
            before, _, selector = text.rpartition(";")
            body = before
        else:
            body = text
        if body.strip() and open_blocks and _shows(open_blocks):
            yield open_blocks[-1], declarations(body)
        if brace.group() == "{":
            open_blocks.append(selector.strip())
        elif open_blocks:
            open_blocks.pop()


def _shows(open_blocks: list[str]) -> bool:
    if open_blocks[-1].startswith("@"):
        return False
    return not any(b.startswith("@") and re.search(r"keyframes|print|scheme:\s*dark", b)
                   for b in open_blocks)


def declarations(body: str) -> list[tuple[str, str]]:
    pairs = (d.split(":", 1) for d in body.split(";") if ":" in d)
    return [(k.strip().lower() if not k.strip().startswith("--") else k.strip(),
             v.strip()) for k, v in pairs]


def without_groups(selector: str, name: str) -> str:
    """The selector without its ":name(...)" groups, groups inside groups too."""
    out, i = "", 0
    for m in re.finditer(r"(?<!\\):" + name + r"\(", selector):
        if m.start() < i:
            continue
        out += selector[i:m.start()]
        i, depth = m.end(), 1
        while i < len(selector) and depth:
            depth += {"(": 1, ")": -1}.get(selector[i], 0)
            i += 1
    return out + selector[i:]


def top_level_parts(selector: str) -> list[str]:
    """Split at the commas that are not inside brackets."""
    parts, depth = [""], 0
    for ch in selector:
        depth += {"(": 1, ")": -1}.get(ch, 0)
        if ch == "," and depth <= 0:
            parts.append("")
        else:
            parts[-1] += ch
    return [p.strip() for p in parts]


def reach(selector: str, page: Page) -> int:
    """How many elements of the page a rule fits, roughly, 0 when none.

    This is what keeps a theme's unused defaults out: a rule for a class that
    stands nowhere on the page dresses nothing.
    """
    best = 0
    # What a rule leaves out ("a button that is not disabled") limits nothing here.
    for part in top_level_parts(without_groups(selector, "not")):
        if not part or NOT_AT_REST.search(part):
            continue
        if re.fullmatch(r":root|html|body", part):
            best = max(best, ROOT_REACH)
            continue
        part = without_groups(part, r"[\w-]+")
        part = re.sub(r"(?<!\\)\[[^\]]*\]", "", part)
        class_name = r"\.((?:\\.|[\w-])+)"
        classes = [c.replace("\\", "") for c in re.findall(class_name, part)]
        rest = re.sub(class_name, "", part)
        ids = re.findall(r"#([\w-]+)", rest)
        tags = [t.lower() for t in re.findall(r"(?:^|[\s>+~])([a-zA-Z][\w-]*)", rest)]
        if (any(c not in page.classes for c in classes)
                or any(i not in page.ids for i in ids)
                or any(t not in page.tags and t not in ("html", "body") for t in tags)):
            continue
        counts = ([page.classes[c] for c in classes]
                  or [page.tags.get(t, 1) for t in tags] or [1])
        best = max(best, min(MAX_REACH, min(counts)))
    return best


def role_of(selector: str, prop: str) -> str | None:
    """Where a colour is worn: buttons, bars, grounds or letters."""
    s = selector.lower()
    if prop in ("color", "fill"):
        # The words on a button take their colour from the button, not the shop.
        return None if re.search(r"btn|button|bar", s) else "letters"
    if re.search(r"btn|button|\[type=.?submit|cta", s):
        return "buttons"
    if re.search(r"announce|topbar|top-bar|promo|marquee|banner", s):
        return "bars"
    return "grounds"


def role_of_variable(name: str) -> str | None:
    """A theme's variable names say what the colour is for."""
    if (re.search(r"button|btn|primary|accent|brand|cta", name)
            and not re.search(r"text|label|foreground|shadow|border|hover|error"
                              r"|success|warning|outline", name)):
        return "buttons"
    if ("background" in name
            and not re.search(r"button|input|error|success|warning|hover|contrast", name)):
        return "grounds"
    return None


class Wear:
    """Counts how often each colour is worn, and where."""

    def __init__(self, page: Page, sheets: list[str]):
        self.by_role = collections.defaultdict(collections.Counter)
        self.titles = collections.Counter()
        self.variables = {}
        self.has_css = bool(page.inline)
        self.rules = []          # (selector, declarations, reach) of rules that fit
        seen = {}                # sheets repeat selectors by the thousand
        for sheet in sheets:
            for selector, pairs in css_rules(sheet):
                self.has_css = True
                if selector not in seen:
                    seen[selector] = reach(selector, page)
                everywhere = re.search(r":root|html|body", selector)
                if seen[selector] or everywhere:
                    for name, value in pairs:
                        if name.startswith("--"):
                            self.variables.setdefault(name, value)
                if seen[selector]:
                    self.rules.append((selector, pairs, seen[selector]))
        inline = [(tag, cls, declarations(style)) for tag, cls, style in page.inline]
        in_use = self._variables_in_use(
            [pairs for _, pairs, _ in self.rules] + [pairs for _, _, pairs in inline])
        for selector, pairs, n in self.rules:
            if not NOT_THE_SHOPS.search(selector):
                self._count_rule(selector, pairs, n, in_use)
        for tag, cls, pairs in inline:
            if not NOT_THE_SHOPS.search(cls):
                self._count_inline(tag, pairs)

    def _variables_in_use(self, blocks) -> set[str]:
        """Variables something on the page wears, straight or through another.
        A theme declares its whole palette; declaring is not wearing."""
        needs = collections.defaultdict(set)
        waiting = []
        for pairs in blocks:
            for name, value in pairs:
                if name.startswith("--"):
                    needs[name].update(VAR.findall(value))
                else:
                    waiting += VAR.findall(value)
        in_use = set()
        while waiting:
            name = waiting.pop()
            if name not in in_use:
                in_use.add(name)
                waiting += needs[name]
        return in_use

    def colours(self, value: str, own: dict, depth: int = 0) -> list[str]:
        """The colours of a value, its variables followed a few steps."""
        value = FAINT_VAR.sub("", value)
        found = written_colours(value)
        for name in VAR.findall(value):
            inner = own.get(name) or self.variables.get(name)
            if inner and depth < 4:
                found += self.colours(inner, own, depth + 1)
        return list(dict.fromkeys(found))

    def _count_rule(self, selector, pairs, n, in_use):
        own = {k: v for k, v in pairs if k.startswith("--")}
        for name, value in pairs:
            if name.startswith("--"):
                role = role_of_variable(name.lower())
                if (not role or name not in in_use or NOT_THE_SHOPS.search(name)):
                    continue
                times = min(n, 4 if role == "buttons" else 6)
            elif (name in ("background", "background-color", "color", "fill")
                  and "transparent" not in value):
                role, times = role_of(selector, name), n
                if not role:
                    continue
            else:
                continue
            for colour in self.colours(value, own):
                self.by_role[role][colour] += times
                if role == "letters" and re.search(r"\bh[1-3]\b|heading|title", selector):
                    self.titles[colour] += times

    def _count_inline(self, tag, pairs):
        own = {k: v for k, v in pairs if k.startswith("--")}
        for name, value in pairs:
            if name in ("background", "background-color"):
                role = "bars" if tag in ("div", "section", "aside") else "buttons"
                times = 4
            elif name == "color":
                role, times = "letters", 2
            else:
                continue
            for colour in self.colours(value, own):
                self.by_role[role][colour] += times

    def places(self, colour: str) -> str:
        """"buttons and bars": where a colour is mostly worn, two places at most."""
        worn = {role: sum(n for c, n in counts.items() if alike(c, colour))
                for role, counts in self.by_role.items()}
        titles = sum(n for c, n in self.titles.items() if alike(c, colour))
        names = {"buttons": "buttons", "bars": "bars", "grounds": "backgrounds",
                 "letters": "titles" if titles * 2 >= worn.get("letters", 0) else "text"}
        ranked = sorted((r for r in worn if worn[r]), key=lambda r: -worn[r])
        kept = [r for r in ranked if worn[r] * 3 >= worn[ranked[0]]][:2]
        return " and ".join(names[r] for r in kept)

    def look(self) -> dict:
        """The ground, the ink, at most two colours of the shop's own, the rest."""
        grounds = grouped(self.by_role["grounds"])
        ground = grounds[0][0] if grounds else ""
        # White words on dark photos can outnumber the text, so the ink is the
        # most worn letter colour that can be read on the ground.
        ink = next((c for c, _ in grouped(self.by_role["letters"])
                    if distance(c, ground or "#ffffff") > 200), "")
        lively = collections.Counter()
        for role, weight in ROLE_WEIGHT.items():
            for colour, n in self.by_role[role].items():
                if is_lively(colour) and colour not in APP_COLOURS:
                    lively[colour] += weight * n
        # A colour that fills the page is its ground, and is said once, as that.
        ranked = [(c, n) for c, n in grouped(lively)
                  if not (ground and alike(c, ground))]
        own = [c for c, n in ranked[:1] if n >= MIN_WEAR]
        if own and len(ranked) > 1 and ranked[1][1] >= max(
                MIN_WEAR, SECOND_COLOUR_SHARE * ranked[0][1]):
            own.append(ranked[1][0])
        others = [(c, n) for c, n in ranked if c not in own]
        return {
            "ground": ground,
            "ink": ink,
            "colours": [(c, self.places(c)) for c in own],
            "less_worn": [(c, self.places(c)) for c, n in others if n >= MIN_WEAR][:3],
            "rarely_worn": [c for c, n in others if n < MIN_WEAR][:4],
        }


# --- fonts, pictures, words, products ----------------------------------------

NOT_A_TEXT_FONT = re.compile(
    r"icon|symbol|awesome|star|swiper|slick|emoji|^(?:var\(|-|inherit|initial|unset"
    r"|system-ui|ui-|blinkmac|segoe ui|(?:sans-)?serif|monospace)", re.I)


def fonts_of(page: Page, wear: Wear, sheet_links: list[str]) -> list[str]:
    """"Lora (titles)", "Inter (text)": the most used first."""
    used = collections.defaultdict(collections.Counter)
    for selector, pairs, _ in wear.rules:
        where = "titles" if re.search(r"\bh[1-3]\b|heading|title", selector) else "text"
        for name, value in pairs:
            if name != "font-family":
                continue
            for family in [value] + [wear.variables.get(v, "") for v in VAR.findall(value)]:
                family = clean(family.split(",")[0].replace("!important", "")).strip(" \"'")
                if family and len(family) < 40 and not NOT_A_TEXT_FONT.search(family):
                    used[family][where] += 1
    ranked = sorted(used, key=lambda f: -sum(used[f].values()))[:3]
    fonts = [f"{f} ({' and '.join(sorted(used[f], reverse=True))})" for f in ranked]
    if not fonts:  # a page can load a font by link and name it in a script
        for link in sheet_links:
            if "fonts.googleapis" in link:
                families = parse_qs(urlsplit(link).query).get("family", [])
                fonts += [clean(f.split(":")[0]) for f in families]
    return [f for f in fonts if f][:3]


def sized_sources(image: dict) -> list[tuple[int, str]]:
    """(width, address) for each size an <img> offers, smallest first."""
    offers = image.get("srcset") or image.get("data-srcset") or ""
    words = re.sub(r"(\d[wx]),", r"\1 ", offers).split()
    return sorted((int(w[:-1]), a.lstrip(",")) for a, w in zip(words, words[1:])
                  if re.fullmatch(r"\d{2,4}w", w))


def source_of(image: dict) -> str:
    """The address of an <img>; pages that load late keep it in data-src."""
    for key in ("src", "data-src"):
        value = image.get(key, "")
        if value and not value.startswith("data:") and "{" not in value:
            return value
    sizes = sized_sources(image)
    return sizes[-1][1] if sizes else ""


# Store, pay and trust marks call themselves logos too.
NOT_THE_LOGO = re.compile(r"app-?_?\s?store|google-?_?\s?play|play-?_?\s?store|badge|payment"
                          r"|visa|mastercard|paypal|klarna|trustpilot", re.I)


def logos_of(page: Page, base: str) -> list[str]:
    found = [source_of(i) for i in page.images
             if re.search(r"logo", " ".join(i.values()), re.I)
             and not NOT_THE_LOGO.search(" ".join(i.values()))]
    found = [f for f in found if f][:2]
    for script in page.scripts:  # the data a shop gives to search engines
        m = re.search(r'"logo"\s*:\s*(?:\{[^{}]*?"url"\s*:\s*)?"((?:https?:)?\\?/[^"<]+)"',
                      script)
        if m:
            try:
                found.append(json.loads(f'"{m.group(1)}"'))
            except ValueError:
                pass
            break
    if not found:
        found = [l.get("href", "") for l in page.links
                 if "icon" in l.get("rel", "").lower()][:2]
    return _addresses(base, found)[:3]


def large_pictures_of(page: Page, base: str) -> list[str]:
    large, others = [], []
    for image in page.images:
        if re.search(r"logo|icon|payment|badge|avatar|flag|trust|\blang\b",
                     " ".join(image.values()), re.I):
            continue
        sizes, source = sized_sources(image), source_of(image)
        width = image.get("width", "")
        if (sizes and sizes[-1][0] >= 1000) or (
                re.fullmatch(r"\d{1,5}", width) and int(width) >= 900):
            # A middle size shows the design as well and opens faster.
            large.append(next((a for w, a in sizes if w >= 700), source))
        elif (source and not source.lower().split("?")[0].endswith(".svg")
              and not (width.isdigit() and int(width) < 200)):
            others.append(source)
    found = _addresses(base, large)[:3] or _addresses(base, others)[:3]
    shared = page.meta.get("og:image") or page.meta.get("twitter:image")
    return _addresses(base, found + ([shared] if shared else []))[:4]


def _addresses(base: str, raw: list[str]) -> list[str]:
    """Safe addresses, each picture once: one file at three widths is one picture."""
    once = {}
    for address in (safe_address(base, r) for r in raw if r):
        # Pages that load late ask for a picture one pixel wide first; a stamp-sized
        # one shows as little. Ask for a wide one.
        address = re.sub(r"([?&]width=)\d{1,2}(?=&|$)", r"\g<1>800", address)
        if address:
            once.setdefault(address.split("?")[0], address)
    return list(once.values())


# Headlines of the cart, the menu and the cookie box: every shop has the same.
SHOP_FURNITURE = re.compile(
    r"carrit|\bcart\b|cookie|warenkorb|panier|newsletter|suscr|subscri|\bmen[uú]\b"
    r"|\btotal\b|\baccount\b|cuenta|search|buscar", re.I)
PLAIN_BUTTON = re.compile(
    r"conten|inhalt|\bcart\b|carrito|search|buscar|\bmen[uú]\b|cerrar|close|continu"
    r"|seguir|cookie|accept|aceptar|rechazar|reject|update|check ?out", re.I)


def words_of(page: Page) -> tuple[list[str], list[str]]:
    """The shop's own headlines and button words."""
    def pick(texts, longest, noise):
        return [t for t in dict.fromkeys(texts)
                if 2 < len(t) < longest and not noise.search(t)]
    inside = [t for t, in_main in page.headings if in_main]
    headlines = (pick(inside, 110, SHOP_FURNITURE)
                 or pick([t for t, _ in page.headings], 110, SHOP_FURNITURE))
    return headlines[:8], pick(page.buttons, 40, PLAIN_BUTTON)[:4]


def products_of(base: str) -> list[dict]:
    """The first products, from the public list many shops keep at one address."""
    try:
        text, _ = fetch(urljoin(base, "/products.json?limit=4"), MAX_SHEET_BYTES)
        found = []
        for item in json.loads(text)["products"][:4]:
            photo = (item.get("images") or [{}])[0].get("src") or ""
            found.append({
                "name": clean(str(item["title"]))[:80],
                "price": clean(str((item.get("variants") or [{}])[0].get("price") or "")),
                "photo": safe_address(base, photo.split("?")[0]) if photo else "",
            })
        return found
    except (OSError, HTTPException, ValueError, LookupError, TypeError, AttributeError, RecursionError):
        return []  # most shops have no such list, and that is fine


# --- all of it ---------------------------------------------------------------

def read(address: str) -> dict:
    """A shop's look, from its own page. Raises CannotRead."""
    try:
        html_text, final = fetch(address, MAX_PAGE_BYTES)
    except (OSError, HTTPException, ValueError) as e:
        raise CannotRead(clean(str(getattr(e, "reason", "") or e)) or type(e).__name__) from None
    page = Page(html_text)

    sheet_links = []
    for link in page.links:
        if "stylesheet" in link.get("rel", "").lower() and link.get("href"):
            try:
                sheet_links.append(urljoin(final, link["href"]))
            except ValueError:
                pass  # one broken address is not a lost page
    # Never through safe_address: some sheets have long addresses, none is printed.
    wanted = [s for s in dict.fromkeys(sheet_links)
              if s.startswith(("http://", "https://")) and "//fonts.g" not in s][:MAX_SHEETS]

    def sheet(link):
        try:
            return fetch(link, MAX_SHEET_BYTES)[0]
        except (OSError, HTTPException, ValueError):
            return ""  # one lost sheet is not a lost page
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        products = pool.submit(products_of, final)
        sheets = page.styles + list(pool.map(sheet, wanted))
    wear = Wear(page, sheets)

    title = clean(page.title)
    # "Acme — Best Widgets" / "Acme | Widgets" -> "Acme" (clean() turned | into /)
    name = (page.first_meta("og:site_name", "application-name")
            or re.split(r"\s+[/–—-]\s+", title)[0].strip())
    headlines, button_words = words_of(page)
    return {
        "address": safe_address(final, final),
        "name": name,
        "about": page.first_meta("og:description", "description", "twitter:description"),
        "language": page.lang if re.fullmatch(r"[A-Za-z]{2,3}(-\w{2,8})*", page.lang) else "",
        "look": wear.look(),
        "has_css": wear.has_css,
        "fonts": fonts_of(page, wear, sheet_links),
        "logos": logos_of(page, final),
        "pictures": large_pictures_of(page, final),
        "products": products.result(),
        "headlines": headlines,
        "button_words": button_words,
        "drawn_by_script": page.visible_chars < 200 and page.tags["script"] > 0,
    }
