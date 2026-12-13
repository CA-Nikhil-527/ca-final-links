# CA FINAL STUDY MATERIAL - master file (GitHub). Embedded links below; extra links go in mtp_links.txt.
import os, sys, json, time, threading, webbrowser, urllib.request
from collections import Counter
import tkinter as tk
import tkinter.font as tkfont
from tkinter import messagebox
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageTk

LOCAL_DIR = r"G:\My Drive\Automated - CA Final May 27 Solved Papers"
OTHER_DIR = os.path.join(LOCAL_DIR, "Other Files")          # Miscellaneous drop-down
SETTINGS_FILE = os.path.join(os.path.expanduser("~"), ".ca_final_bos.json")
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/130.0 Safari/537.36"}

CONFIG_JSON = r'''
{
 "app": {
  "title": "CA Final Study Material",
  "subtitle": "Select Attempt --> Select Subject --> View/Download the PDF in one click.",
  "signature": "©2026-27 Nikhil Paithankar",
  "window_title": "CA Final - Study Material Downloader",
  "onedrive_folder": ""
 },
 "default_attempt": "November 2026",
 "attempts": ["May 2027", "November 2026", "May 2026", "January 2026", "September 2025", "May 2025", "November 2024", "May 2024"],
 "subjects": [
  ["Financial Reporting", "FR"],
  ["Advanced Financial Management", "AFM"],
  ["Advanced Auditing, Assurance and Professional Ethics", "Audit"],
  ["Direct Tax Laws & International Taxation", "DT"],
  ["Indirect Tax Laws", "IDT"],
  ["Integrated Business Solutions", "IBS"]
 ],
 "cards": [
  {
   "title": "Revision Test Papers",
   "buttons": [
    ["Open RTP", "RTP", "q"]
   ]
  },
  {
   "title": "MTP Series I",
   "buttons": [
    ["Questions", "MTP1 Questions", "q"],
    ["Answers", "MTP1 Answers", "a"]
   ]
  },
  {
   "title": "MTP Series II",
   "buttons": [
    ["Questions", "MTP2 Questions", "q"],
    ["Answers", "MTP2 Answers", "a"]
   ]
  },
  {
   "title": "Previous Year Papers",
   "buttons": [
    ["Questions", "PYQ", "q"],
    ["Answers", "Suggested Answers", "a"]
   ]
  }
 ],
 "type_labels": {
  "RTP": "RTP",
  "PYQ": "Question Paper",
  "Suggested Answers": "Suggested Answer",
  "MTP1 Questions": "MTP Series 1 Question Paper",
  "MTP1 Answers": "MTP Series 1 Answer",
  "MTP2 Questions": "MTP Series 2 Question Paper",
  "MTP2 Answers": "MTP Series 2 Answer"
 },
 "theme": {
  "sidebar": "#1E3A8A",
  "panel": "#F4F6FA",
  "card_bg": "#FFFFFF",
  "card_border": "#D5DCE8",
  "head_blue": "#1D4ED8",
  "muted": "#5B6678",
  "white": "#FFFFFF",
  "txt": "#F1F5F9",
  "buttons": {
   "q": {
    "top": "#FFF4E8",
    "bottom": "#FFD6AD",
    "border": "#F59E4B",
    "edge": "#D9773A",
    "glow": [154, 52, 18],
    "text": "#9A3412"
   },
   "a": {
    "top": "#EAFDF0",
    "bottom": "#B9EFC8",
    "border": "#4FC97F",
    "edge": "#2E9E5B",
    "glow": [22, 101, 52],
    "text": "#166534"
   },
   "q_saved": {
    "top": "#FB923C",
    "bottom": "#EA580C",
    "border": "#C2410C",
    "edge": "#9A3412",
    "glow": [154, 52, 18],
    "text": "#FFFFFF"
   },
   "a_saved": {
    "top": "#4ADE80",
    "bottom": "#16A34A",
    "border": "#15803D",
    "edge": "#166534",
    "glow": [22, 101, 52],
    "text": "#FFFFFF"
   }
  },
  "slicers": {
   "off": {
    "top": "#FFFFFF",
    "bottom": "#D6DEEF",
    "border": "#A9B8DA",
    "edge": "#7F91BD",
    "text": "#1E3A8A"
   },
   "on": {
    "top": "#FFE27A",
    "bottom": "#F5B301",
    "border": "#D99A00",
    "edge": "#9C6B00",
    "text": "#3B2600"
   }
  }
 },
 "cdn": "https://resource.cdn.icai.org/",
 "mtp_base": "https://boslive.icai.org/mock_test_paper/",
 "rtp": {
  "November 2026": ["93963bos-aps6169-rtp-nov2026-ch1.pdf", "93964bos-aps6169-rtp-nov2026-ch2.pdf", "93965bos-aps6169-rtp-nov2026-ch3.pdf", "93966bos-aps6169-rtp-nov2026-ch4.pdf", "93967bos-aps6169-rtp-nov2026-ch5.pdf", "93968bos-aps6169-rtp-nov2026-ch6.pdf"],
  "May 2026": ["91035bos-aps4369-final-may2026-p1.pdf", "91030bos-aps4369-final-may2026-p2.pdf", "91039bos-aps4369-final-may2026-p3.pdf", "91033bos-aps4369-final-may2026-p4.pdf", "91040bos-aps4369-final-may2026-p5.pdf", "91038bos-aps4369-final-may2026-p6.pdf"],
  "January 2026": ["88979bos-aps2822-p1.pdf", "88980bos-aps2822-p2.pdf", "88981bos-aps2822-p3.pdf", "88982bos-aps2822-p4.pdf", "88983bos-aps2822-p5.pdf", "88984bos-aps2822-p6.pdf"],
  "September 2025": ["86597bos-aps1177-g1-p1.pdf", "86598bos-aps1177-g1-p2.pdf", "86599bos-aps1177-g1-p3.pdf", "86600bos-aps1177-g2-p4.pdf", "86601bos-aps1177-g2-p5.pdf", "86602bos-aps1177-g2-p6.pdf"],
  "May 2025": ["84615bos68187-p1.pdf", "84616bos68187-p2.pdf", "84617bos68187-p3.pdf", "84621bos68187-p4.pdf", "84618bos68187-p5.pdf", "84619bos68187-p6.pdf"],
  "November 2024": ["81747bos65928-p1.pdf", "81748bos65928-p2.pdf", "81749bos65928-p3.pdf", "81750bos65928-p4.pdf", "81752bos65928-p5.pdf", "81751bos65928-p6.pdf"],
  "May 2024": ["78736bos63028-p1.pdf", "78737bos63028-p2.pdf", "78898bos63053a.pdf", "78738bos63028-p4.pdf", "78739bos63028-p5.pdf", "78740bos63028-p6.pdf"]
 },
 "pyq": {
  "November 2026": ["94993bos-aps6677-final-nov2026-p1.pdf", "95256bos-aps6677-final-nov2026-p2.pdf", "95257bos-aps6677-final-nov2026-p3.pdf", "95258bos-aps6677-final-nov2026-p4.pdf", "95259bos-aps6677-final-nov2026-p5.pdf", "95260bos-aps6677-final-nov2026-p6.pdf"],
  "May 2026": ["92055bos-aps4903-final-may2026-p1.pdf", "92056bos-aps4903-final-may2026-p2.pdf", "92098bos-aps4903-final-may2026-p3.pdf", "92141bos-aps4903-final-may2026-p4.pdf", "92142bos-aps4903-final-may2026-p5.pdf", "92220bos-aps4903-final-may2026-p6.pdf"],
  "January 2026": ["90237bos-aps3809-final-p1.pdf", "90270bos-aps3809-final-p2.pdf", "90287bos-aps3809-final-p3.pdf", "90293bos-aps3809-final-p4.pdf", "90320bos-aps3809-final-p5.pdf", "90368bos-aps3809-final-p6.pdf"],
  "September 2025": ["88181bos-aps2265-final-p1.pdf", "88182bos-aps2265-final-p2.pdf", "88298bos-final160925-p3.pdf", "88299bos-final160925-p4.pdf", "88300bos-final160925-p5.pdf", "88274bos-aps2265-final-p6.pdf"],
  "May 2025": ["85768bos-aps471-final-p1.pdf", "85769bos-aps471-final-p2.pdf", "85945bos-aps471-final-p3.pdf", "85946bos-aps471-final-p4.pdf", "85947bos-aps471-final-p5.pdf", "85948bos-aps471-final-p6.pdf"],
  "November 2024": ["82721bos66806.pdf", "82720bos66805.pdf", "82760bos66833.pdf", "82790bos66863.pdf", "82884bos66971p5.pdf", "82885bos66971p6.pdf"],
  "May 2024": ["80128bos64233.pdf", "80144bos64256.pdf", "80192bos64339.pdf", "80261bos64418.pdf", "80531bos64714-p5.pdf", "80532bos64714-p6.pdf"]
 },
 "answers": {
  "May 2026": ["92765bos-sa-final-may2026-p1.pdf", "92766bos-sa-final-may2026-p2.pdf", "92767bos-sa-final-may2026-p3.pdf", "92768bos-sa-final-may2026-p4.pdf", "92769bos-sa-final-may2026-p5.pdf", "92770bos-sa-final-may2026-p6.pdf"],
  "January 2026": ["91141bos-aps4314-sa-jan2026-p1.pdf", "91147bos-aps4314-sa-jan2026-p2.pdf", "91143bos-aps4314-sa-jan2026-p3.pdf", "91144bos-aps4314-sa-jan2026-p4.pdf", "91145bos-aps4314-sa-jan2026-p5.pdf", "91146bos-aps4314-sa-jan2026-p6.pdf"],
  "September 2025": ["89276bos-aps3012-final-p1.pdf", "89277bos-aps3012-final-p2.pdf", "89278bos-aps3012-final-p3.pdf", "89279bos-aps3012-final-p4.pdf", "89280bos-aps3012-final-p5.pdf", "89281bos-aps3012-final-p6.pdf"],
  "May 2025": ["86857bos-sa-final-may2025-g1-p1.pdf", "86858bos-sa-final-may2025-g1-p2.pdf", "86859bos-sa-final-may2025-g1-p3.pdf", "86860bos-sa-final-may2025-g2-p4.pdf", "86861bos-sa-final-may2025-g2-p5.pdf", "86862bos-sa-final-may2025-g2-p6.pdf"],
  "November 2024": ["84423bos68027-p1.pdf", "84424bos68027-p2.pdf", "84425bos68027-p3.pdf", "84426bos68027-p4.pdf", "84427bos68027-p5.pdf", "84428bos68027-p6.pdf"],
  "May 2024": ["81680bos65858-p1.pdf", "81681bos65858-p2.pdf", "81682bos65858-p3.pdf", "81683bos65858-p4.pdf", "81684bos65858-p5.pdf", "81685bos65858-p6.pdf"]
 },
 "mtp": {
  "November 2026": {
   "2": [
    72,
    [1790159765, 1790240807, 1790427600, 1790677701, 1790856179, 1790856234],
    [1790165449, 1790427523, 1790599870, 1790771496, 1791200693, 1791200616]
   ],
   "1": [
    73,
    [1788870669, 1791794531, 1789389263, 1789556095, 1789735211, 1789982840],
    [1788957692, 1789129381, 1789537312, 1789646640, 1789982777, 1789992911]
   ]
  },
  "May 2026": {
   "2": [
    66,
    [1774928134, 1775110338, 1775365271, 1775476582, 1775738055, 1775820473],
    [1775043770, 1775365092, 1775551609, 1778045858, 1775826038, 1776314855]
   ],
   "1": [
    65,
    [1773548900, 1773662445, 1774009560, 1774008731, 1774346287, 1774440497],
    [1773663913, 1776234745, 1774009560, 1778045824, 1774439775, 1774928237]
   ]
  },
  "January 2026": {
   "2": [
    59,
    [1764764687, 1764910515, 1765175159, 1765193506, 1765974184, 1765542055],
    [1764910420, 1765018954, 1765352983, 1765452261, 1765974184, 1765945084]
   ],
   "1": [
    60,
    [1763183983, 1763461783, 1765452869, 1763877905, 1765195307, 1764241551],
    [1763461378, 1763638652, 1763878160, 1765880292, 1765195307, 1764490398]
   ]
  },
  "September 2025": {
   "2": [
    54,
    [1754997945, 1756186362, 1754396464, 1754480404, 1754571478, 1754656738],
    [1754997991, 1754395152, 1754975640, 1754571278, 1754653476, 1754975843]
   ],
   "1": [
    53,
    [1752990531, 1753101325, 1753188369, 1753277065, 1755664707, 1753439043],
    [1753172660, 1753339237, 1753434169, 1754477371, 1755664822, 1753548175]
   ]
  },
  "May 2025": {
   "2": [
    45,
    [1743597609, 1743739649, 1743938890, 1744028959, 1744189860, 1744375398],
    [1743739796, 1743938955, 1744114962, 1744435095, 1744435217, 1776265045]
   ],
   "1": [
    46,
    [1741518748, 1742270608, 1744348705, 1742537316, 1742537075, 1742466304],
    [1741872132, 1741872043, 1746185469, 1742537499, 1743675566, 1742880027]
   ]
  },
  "November 2024": {
   "2": [
    38,
    [1727615952, 1727757572, 1727844102, 1727931683, 1729145589, 1728274859],
    [1727757759, 1727929739, 1728043356, 1728106694, 1728275081, 1728304011]
   ],
   "1": [
    32,
    [1727245999, 1730700524, 1726143816, 1726400958, 1726743379, 1726912732],
    [1726034062, 1726806565, 1727334335, 1726671786, 1726745732, 1727064720]
   ]
  },
  "May 2024": {
   "2": [
    20,
    [1711719845, 1712116939, 1712235647, 1712590395, 1712664091, 1714382081],
    [1712751648, 1712571286, 1712590854, 1713009943, 1712895168, 1713164254]
   ],
   "1": [
    18,
    [1710952728, 1709640929, 1709813954, 1709994332, 1713949250, 1710413387],
    [1710997965, 1709814815, 1710055410, 1710333515, 1715748314, 1710738676]
   ]
  }
 }
}
'''

CONFIG = json.loads(CONFIG_JSON)
APP = CONFIG["app"]
THEME = CONFIG["theme"]
SUBJECTS = [s[0] for s in CONFIG["subjects"]]
SUBJECT_SHORT = {s[0]: s[1] for s in CONFIG["subjects"]}
ATTEMPTS = CONFIG["attempts"]
DEFAULT_ATTEMPT = CONFIG["default_attempt"]


# ==================================================
# 3. BUILD LOOKUP TABLES  (pure in-memory, runs in milliseconds)
# ==================================================

# INDEX[(type, attempt, subject)] -> url
INDEX = {}


def _register(type_name, table):
    for attempt, files in table.items():
        for subject, name in zip(SUBJECTS, files):
            INDEX[(type_name, attempt, subject)] = CONFIG["cdn"] + name


_register("RTP", CONFIG["rtp"])
_register("PYQ", CONFIG["pyq"])
_register("Suggested Answers", CONFIG["answers"])

for _attempt, _series in CONFIG["mtp"].items():
    for _s, (_code, _q, _a) in _series.items():
        for _kind, _stamps in (("Questions", _q), ("Answers", _a)):
            for _i, (_subject, _ts) in enumerate(zip(SUBJECTS, _stamps)):
                INDEX[(f"MTP{_s} {_kind}", _attempt, _subject)] = (
                    f"{CONFIG['mtp_base']}MTP_{_code}_{42 + _i}_{_kind.upper()}_{_ts}.pdf")

COUNTS = Counter(key[0] for key in INDEX)          # PDFs available per type



def add_extra_links(text):
    """One per line:  Attempt | Type | Subject | URL   (overrides an embedded link)."""
    names = {**{x.lower(): x for x in SUBJECTS}, **{SUBJECT_SHORT[x].lower(): x for x in SUBJECTS}}
    types = {k[0].lower(): k[0] for k in INDEX}
    for line in text.splitlines():
        p = [x.strip() for x in line.split("|")]
        if len(p) == 4 and not line.lstrip().startswith("#") and p[1].lower() in types and p[2].lower() in names and p[3].startswith("http"):
            INDEX[(types[p[1].lower()], p[0], names[p[2].lower()])] = p[3]


def file_name(type_name, attempt, subject):
    month, year = attempt.split()
    label = type_name.replace("MTP1", "MTP Series 1").replace("MTP2", "MTP Series 2")
    return f"{month[:3]} {year} - {SUBJECT_SHORT[subject]} - {label}.pdf"


SCALE, SS = 1.0, 4
RESAMPLE = getattr(Image, "Resampling", Image).LANCZOS
BASE_W, BASE_H, SIDE_W = 760, 581, 270
KEY = "#010203"
SIDEBAR, PANEL = THEME["sidebar"], THEME["panel"]
CARD_BG, CARD_BORDER = THEME["card_bg"], THEME["card_border"]
HEAD_BLUE, MUTED, WHITE = THEME["head_blue"], THEME["muted"], THEME["white"]
BTN_STYLES = {k: dict(v, glow=tuple(v["glow"])) for k, v in THEME["buttons"].items()}
SLICER_STYLES = THEME["slicers"]
SLICER_H, SLICER_GAP, SLICER_COLS = 32, 8, 3
BTN_PAD_X, BTN_PAD_T, BTN_PAD_B, BTN_H = 12, 2, 18, 42

def download_pdf(url, path):
    """Download to a temp file first, so a broken download never leaves a bad PDF behind."""
    tmp = path + ".part"
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=60) as resp, open(tmp, "wb") as f:
            first = resp.read(5)
            if not first.startswith(b"%PDF"):
                raise ValueError("The server did not return a PDF file.")
            f.write(first)
            while True:
                chunk = resp.read(1 << 16)
                if not chunk:
                    break
                f.write(chunk)
        os.replace(tmp, path)               # existing files are never half-overwritten
    finally:
        if os.path.exists(tmp):
            try:
                os.remove(tmp)
            except OSError:
                pass


def px(n):
    """Scale a pixel size with the screen's DPI scaling."""
    return int(round(n * SCALE))


# ---------- Pillow drawing helpers ----------
def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(c1, c2, t):
    return tuple(int(round(a + (b - a) * t)) for a, b in zip(c1, c2))


def rr_mask(size, box, radius):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle([box[0], box[1], box[2] - 1, box[3] - 1],
                                        radius=max(0, radius), fill=255)
    return m


BTN_PAD_X, BTN_PAD_T, BTN_PAD_B = 12, 2, 18      # room around a button for its shadow
BTN_H = 42


def make_button_image(w, h, kind, state):
    """3D pill button (gradient, bright top edge, solid bottom edge, soft shadow)."""
    st = BTN_STYLES[kind]
    S = SS
    padx, padt, padb = px(BTN_PAD_X), px(BTN_PAD_T), px(BTN_PAD_B)
    iw, ih = w + 2 * padx, h + padt + padb
    big = (iw * S, ih * S)
    pressed = state == "pressed"
    dy = px(3) if pressed else 0
    hard = px(1) if pressed else px(4)
    soft_dy = px(3) if pressed else px(7)
    soft_a = {"normal": .28, "hover": .34, "pressed": .16}[state]

    def pill(offset, inset=0.0):
        x0, y0 = (padx + inset) * S, (padt + offset + inset) * S
        x1, y1 = (padx + w - inset) * S, (padt + offset + h - inset) * S
        return rr_mask(big, (x0, y0, x1, y1), (y1 - y0) / 2)

    out = Image.new("RGBA", big, (0, 0, 0, 0))

    glow = Image.new("RGBA", big, tuple(st["glow"]) + (0,))
    soft = pill(soft_dy).filter(ImageFilter.GaussianBlur(px(5) * S))
    glow.putalpha(soft.point(lambda v: int(v * soft_a)))
    out = Image.alpha_composite(out, glow)

    edge = Image.new("RGBA", big, hex_rgb(st["edge"]) + (255,))
    edge.putalpha(pill(dy + hard))
    out = Image.alpha_composite(out, edge)

    border = Image.new("RGBA", big, hex_rgb(st["border"]) + (255,))
    border.putalpha(pill(dy))
    out = Image.alpha_composite(out, border)

    top, bot = hex_rgb(st["top"]), hex_rgb(st["bottom"])
    if state == "hover":
        top, bot = mix(top, (255, 255, 255), .35), mix(bot, (255, 255, 255), .30)
    elif pressed:
        top, bot = mix(top, (0, 0, 0), .05), mix(bot, (0, 0, 0), .07)
    inner = pill(dy, max(1.0, 1.5 * SCALE))
    grad = Image.linear_gradient("L").resize((big[0], int(h * S)))
    gfull = Image.new("L", big, 0)
    gfull.paste(grad, (0, int((padt + dy) * S)))
    face = Image.composite(Image.new("RGB", big, bot), Image.new("RGB", big, top), gfull)
    face = face.convert("RGBA")
    face.putalpha(inner)
    out = Image.alpha_composite(out, face)

    shift = max(1, int(round(SCALE))) * S
    hl = ImageChops.subtract(inner, ImageChops.offset(inner, 0, shift))
    white = Image.new("RGBA", big, (255, 255, 255, 0))
    white.putalpha(hl.point(lambda v: int(v * .9)))
    out = Image.alpha_composite(out, white)
    return out.resize((iw, ih), RESAMPLE)


def make_slicer_image(w, h, kind, state):
    """Small 3D slicer button: gradient face on a solid bottom edge."""
    st = SLICER_STYLES[kind]
    S = SS
    depth, rad = px(4), px(7)
    ih = h + depth + px(2)
    big = (w * S, ih * S)
    dy = {"normal": 0, "hover": 0, "pressed": px(3)}[state]

    def box(offset, inset=0):
        return rr_mask(big, (inset * S, (offset + inset) * S,
                             (w - inset) * S, (offset + h - inset) * S), (rad - inset) * S)

    def layer(colour, mask):
        img = Image.new("RGBA", big, tuple(colour) + (0,))
        img.putalpha(mask)
        return img

    out = layer((0, 0, 0), box(depth + px(2)).point(lambda v: int(v * .30)))   # shadow
    out = Image.alpha_composite(out, layer(hex_rgb(st["edge"]), box(depth)))
    out = Image.alpha_composite(out, layer(hex_rgb(st["border"]), box(dy)))

    top, bot = hex_rgb(st["top"]), hex_rgb(st["bottom"])
    if state == "hover":
        top, bot = mix(top, (255, 255, 255), .40), mix(bot, (255, 255, 255), .35)
    inner = box(dy, max(1, px(1)))
    gfull = Image.new("L", big, 0)
    gfull.paste(Image.linear_gradient("L").resize((big[0], h * S)), (0, dy * S))
    face = Image.composite(Image.new("RGB", big, bot), Image.new("RGB", big, top), gfull)
    face = face.convert("RGBA")
    face.putalpha(inner)
    out = Image.alpha_composite(out, face)

    shift = max(1, int(round(SCALE))) * S
    hl = ImageChops.subtract(inner, ImageChops.offset(inner, 0, shift))
    out = Image.alpha_composite(out, layer((255, 255, 255), hl.point(lambda v: int(v * .9))))
    return out.resize((w, ih), RESAMPLE)


def make_background(W, H, r, sidebar_w, card_rects):
    """Whole window: rounded outline, navy sidebar, light panel, white cards."""
    S = SS
    big = Image.new("RGB", (W * S, H * S), hex_rgb(PANEL))
    d = ImageDraw.Draw(big)
    d.rectangle([0, 0, sidebar_w * S - 1, H * S - 1], fill=hex_rgb(SIDEBAR))
    rad, bw = px(10), max(1, px(1))
    for (x, y, w, h) in card_rects:
        d.rounded_rectangle([x * S, y * S, (x + w) * S - 1, (y + h) * S - 1],
                            radius=rad * S, fill=hex_rgb(CARD_BORDER))
        d.rounded_rectangle([(x + bw) * S, (y + bw) * S, (x + w - bw) * S - 1, (y + h - bw) * S - 1],
                            radius=(rad - bw) * S, fill=hex_rgb(CARD_BG))
    img = big.resize((W, H), RESAMPLE)
    if r > 0:
        m = Image.new("L", (W * S, H * S), 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, W * S - 1, H * S - 1], radius=r * S, fill=255)
        m = m.resize((W, H), RESAMPLE)
        # narrow the anti-alias band so no dark rim shows against the transparent key colour
        m = m.point(lambda v: 0 if v < 64 else (255 if v > 192 else int((v - 64) * 255 / 128)))
        img = Image.composite(img, Image.new("RGB", (W, H), hex_rgb(KEY)), m)
    return img


def wrap_lines(font, text, max_w):
    lines, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if font.measure(t) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


class Slicer:
    """Excel-style slicer: a grid of 3D buttons, exactly one selected."""

    def __init__(self, app, x, y, w, items, var):
        """items = list of (button label, value stored in var)."""
        self.cv, self.var = app.canvas, var
        h, gap, cols = px(SLICER_H), px(SLICER_GAP), SLICER_COLS
        bw = (w - gap * (cols - 1)) // cols
        self.imgs = {(k, s): ImageTk.PhotoImage(make_slicer_image(bw, h, k, s), master=app)
                     for k in SLICER_STYLES for s in ("normal", "hover", "pressed")}
        self.buttons = {}               # value -> (image item, text item, text centre)
        self.hover = self.pressed = None
        for i, (label, value) in enumerate(items):
            row, col = divmod(i, cols)
            bx, by = x + col * (bw + gap), y + row * (h + gap + px(2))
            item = self.cv.create_image(bx, by, anchor="nw", tags=("ui",))
            centre = (bx + bw / 2, by + h / 2)
            text = self.cv.create_text(*centre, text=label, font=app.f_slicer, state="disabled")
            self.buttons[value] = (item, text, centre)
            for ev, fn in (("<Enter>", self._enter), ("<Leave>", self._leave),
                           ("<ButtonPress-1>", self._press), ("<ButtonRelease-1>", self._release)):
                self.cv.tag_bind(item, ev, lambda e, f=fn, v=value: f(v))
        rows = (len(items) + cols - 1) // cols
        self.bottom = y + rows * h + (rows - 1) * (gap + px(2))
        var.trace_add("write", lambda *a: self.redraw())
        self.redraw()

    def redraw(self):
        for value, (item, text, (tx, ty)) in self.buttons.items():
            kind = "on" if value == self.var.get() else "off"
            state = ("pressed" if value == self.pressed
                     else "hover" if value == self.hover else "normal")
            self.cv.itemconfig(item, image=self.imgs[(kind, state)])
            self.cv.itemconfig(text, fill=SLICER_STYLES[kind]["text"])
            self.cv.coords(text, tx, ty + (px(3) if state == "pressed" else 0))

    def _enter(self, value):
        self.hover = value
        self.cv.config(cursor="hand2")
        self.redraw()

    def _leave(self, _value):
        self.hover = self.pressed = None
        self.cv.config(cursor="")
        self.redraw()

    def _press(self, value):
        self.pressed = value
        self.redraw()

    def _release(self, value):
        if self.pressed != value:
            return
        self.pressed = None
        self.var.set(value)             # redraws through the trace


class PillButton:
    """3D button. state: "normal" (link only), "saved" (dark), "missing" (faint)."""
    cache = {}

    def __init__(self, app, x, y, w, label, kind, command):
        self.app, self.cv, self.kind, self.label = app, app.canvas, kind, label
        self.w, self.h, self.command = w, px(BTN_H), command
        self.cx, self.cy = x + w / 2, y + self.h / 2
        self.tag = f"b{id(self)}"
        self.state, self.icon, self.pressed = "normal", False, False
        self.item = self.cv.create_image(x - px(BTN_PAD_X), y - px(BTN_PAD_T), anchor="nw",
                                         tags=("ui", self.tag))
        for ev, fn in (("<Enter>", lambda e: self.show("hover")), ("<Leave>", lambda e: self.leave()),
                       ("<ButtonPress-1>", lambda e: self.press()), ("<ButtonRelease-1>", lambda e: self.release())):
            self.cv.tag_bind(self.tag, ev, fn)

    def photo(self, mouse):
        faint = self.state == "missing"
        kind = self.kind + ("_saved" if self.state == "saved" else "")
        key = (self.w, kind, mouse, faint)
        if key not in self.cache:               # drawn only when first needed = fast start
            img = make_button_image(self.w, self.h, kind, mouse)
            if faint:
                img.putalpha(img.getchannel("A").point(lambda v: int(v * .45)))
            self.cache[key] = ImageTk.PhotoImage(img, master=self.app)
        return self.cache[key]

    def show(self, mouse):
        self.cv.config(cursor="hand2")
        self.cv.itemconfig(self.item, image=self.photo(mouse))

    def set(self, state, icon):
        self.state, self.icon = state, icon
        self.cv.itemconfig(self.item, image=self.photo("normal"))
        kind = self.kind + ("_saved" if state == "saved" else "")
        colour = BTN_STYLES[kind]["text"]
        if state == "missing":
            colour = "#%02x%02x%02x" % mix(hex_rgb(colour), hex_rgb(CARD_BG), .55)
        self.cv.delete(self.tag + "t")
        tags = ("ui", self.tag, self.tag + "t")
        iw, gap = (px(15), px(7)) if icon else (0, 0)
        left = self.cx - (iw + gap + self.app.f_btn.measure(self.label)) / 2
        self.cv.create_text(left + iw + gap, self.cy, anchor="w", text=self.label, fill=colour,
                            font=self.app.f_btn, tags=tags)
        if icon:
            m, t, line = left + iw / 2, self.cy - px(8), dict(fill=colour, width=px(2), tags=tags)
            self.cv.create_line(m, t, m, t + px(10), **line)
            self.cv.create_line(m - px(4), t + px(6), m, t + px(10), m + px(4), t + px(6), **line)
            self.cv.create_line(left, t + px(11), left, t + px(15), left + iw, t + px(15),
                                left + iw, t + px(11), **line)

    def press(self):
        self.pressed = True
        self.show("pressed")
        self.cv.move(self.tag + "t", 0, px(3))

    def lift(self):
        if self.pressed:
            self.pressed = False
            self.cv.move(self.tag + "t", 0, -px(3))

    def leave(self):
        self.lift()
        self.cv.config(cursor="")
        self.cv.itemconfig(self.item, image=self.photo("normal"))

    def release(self):
        if self.pressed:
            self.lift()
            self.show("hover")
            self.command()


def sharp_text():
    """Stops Windows from stretching (blurring) the window on 125% / 150% screens."""
    try:
        import ctypes
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except Exception:
            ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass


sharp_text()   # must run before any window is created


class App(tk.Tk):
    def __init__(self):
        global SCALE
        super().__init__()
        self.withdraw()
        self.title(APP["window_title"])
        SCALE = max(1.0, self.winfo_fpixels("1i") / 96.0)
        W, H, SW = px(BASE_W), px(BASE_H), px(SIDE_W)
        frameless = self.frameless = sys.platform == "win32"
        self.busy, self.saved = set(), set()
        if frameless:
            self.overrideredirect(True)
            self.wm_attributes("-transparentcolor", KEY)
        self.geometry(f"{W}x{H}+{(self.winfo_screenwidth() - W) // 2}+{max(0, (self.winfo_screenheight() - H) // 2)}")
        cv = self.canvas = tk.Canvas(self, width=W, height=H, bd=0, highlightthickness=0, bg=KEY)
        cv.place(x=0, y=0)
        F = lambda fam, size, *st: tkfont.Font(root=self, family=fam, size=-px(size),
            weight="bold" if "b" in st else "normal", slant="italic" if "i" in st else "roman")
        self.f_title, self.f_sub = F("Segoe UI Semibold", 25, "b"), F("Segoe UI", 13, "i")
        self.f_label, self.f_slicer = F("Segoe UI", 11, "b"), F("Segoe UI Semibold", 13)
        self.f_row, self.f_btn = F("Segoe UI", 15, "b"), F("Segoe UI Semibold", 14)
        self.f_count, self.f_foot = F("Segoe UI", 11), F("Segoe UI", 12, "i")

        card_x = SW + px(24)
        rects = [(card_x, px(54 + i * 104), W - card_x - px(24), px(94)) for i in range(5)]   # 5th = Miscellaneous
        self.bg = ImageTk.PhotoImage(make_background(W, H, px(20) if frameless else 0, SW, rects), master=self)
        cv.create_image(0, 0, anchor="nw", image=self.bg)

        def text(x, y, t, font, fill, anchor="w"):
            cv.create_text(x, y, text=t, font=font, fill=fill, anchor=anchor, state="disabled")

        pad, inner = px(22), SW - px(44)
        y = px(66)
        for line in wrap_lines(self.f_title, APP["title"], inner):
            text(pad, y, line, self.f_title, WHITE)
            y += px(27.5)
        for i, line in enumerate(wrap_lines(self.f_sub, APP["subtitle"], inner)):
            text(pad, px(126 + i * 20), line, self.f_sub, WHITE)
        text(pad, px(552), APP["signature"], self.f_foot, WHITE)

        try:
            with open(SETTINGS_FILE, encoding="utf-8") as f:
                last = dict(json.load(f))
        except (OSError, ValueError, TypeError):
            last = {}
        pick = lambda k, ok, d: tk.StringVar(self, last.get(k) if last.get(k) in ok else d)
        self.attempt = pick("attempt", ATTEMPTS, DEFAULT_ATTEMPT)
        self.subject = pick("subject", SUBJECTS, SUBJECTS[0])
        self.mode = pick("mode", ("View", "Download"), "View")

        text(pad, px(187), " ".join("ATTEMPT"), self.f_label, WHITE)
        self.s1 = Slicer(self, pad, px(203), inner,
                         [(f"{a[:3]} {a[-2:]}", a) for a in ATTEMPTS], self.attempt)
        text(pad, px(348), " ".join("SUBJECT"), self.f_label, WHITE)
        self.s2 = Slicer(self, pad, px(363), inner,
                         [(f"{i}. {SUBJECT_SHORT[s]}", s) for i, s in enumerate(SUBJECTS, 1)], self.subject)
        text(pad, px(456), " ".join("MODE"), self.f_label, WHITE)
        self.toggle(pad, px(475), inner, px(37))

        self.buttons = []
        for (cx, cy, cw, ch), card in zip(rects, CONFIG["cards"]):
            text(cx + px(14), cy + ch / 2, card["title"], self.f_row, HEAD_BLUE)
            ax, n = cx + px(178), len(card["buttons"])
            bw = (cx + cw - px(14) - ax - px(10) * (n - 1)) / n
            for i, (label, type_name, kind) in enumerate(card["buttons"]):
                bx = ax + i * (bw + px(10))
                b = PillButton(self, int(bx), cy + px(12), int(bw), label, kind,
                               lambda t=type_name: self.clicked(t))
                self.buttons.append((b, type_name, label))
                text(bx + bw / 2, cy + px(75), f"{COUNTS.get(type_name, 0)} PDFs", self.f_count, MUTED, "center")

        self.misc_card(*rects[4])

        for v in (self.attempt, self.subject, self.mode):
            v.trace_add("write", lambda *a: self.changed())
        self.refresh()

        close = tk.Label(self, text="\u2715", bg=PANEL, fg="#8A94A6", cursor="hand2", font=F("Segoe UI", 14))
        close.place(x=W - px(58), y=px(16), width=px(34), height=px(30))
        close.bind("<Enter>", lambda e: close.config(bg="#E5484D", fg=WHITE))
        close.bind("<Leave>", lambda e: close.config(bg=PANEL, fg="#8A94A6"))
        close.bind("<Button-1>", lambda e: self.destroy())
        cv.bind("<ButtonPress-1>", self.drag_start)
        cv.bind("<B1-Motion>", self.drag_move)
        self.bind("<Escape>", lambda e: self.destroy())
        self.bind("<FocusIn>", lambda e: self.refresh() if e.widget is self else None)
        self.deiconify()
        if frameless:
            self.after(50, self.taskbar)

    # ---------- Miscellaneous: files in the "Other Files" sub-folder ----------
    def misc_card(self, cx, cy, cw, ch):
        cv = self.canvas
        cv.create_text(cx + px(14), cy + ch / 2, text="Miscellaneous", anchor="w",
                       font=self.f_row, fill=HEAD_BLUE, state="disabled")
        ax = cx + px(178)
        bw = (cx + cw - px(14) - ax - px(10)) / 2          # same size as the buttons above
        bx = ax + bw + px(10)                              # same place as "Answers"
        x, y, h = cx + px(140), cy + px(12), px(BTN_H)
        w = int(bx - px(10) - x)
        box = Image.new("RGBA", (w * SS, h * SS))
        ImageDraw.Draw(box).rounded_rectangle([0, 0, w * SS - 1, h * SS - 1], px(10) * SS,
                                              fill=WHITE, outline="#A9B8DA", width=max(1, px(1)) * SS)
        self.misc_img = ImageTk.PhotoImage(box.resize((w, h), RESAMPLE), master=self)
        field = cv.create_image(x, y, anchor="nw", image=self.misc_img, tags=("ui",))
        self.misc_text = cv.create_text(x + px(12), y + h / 2, anchor="w", font=self.f_slicer,
                                        fill=SLICER_STYLES["off"]["text"], state="disabled")
        cv.create_text(x + w - px(14), y + h / 2, text="\u25bc", font=self.f_count,
                       fill=SLICER_STYLES["off"]["text"], state="disabled")
        self.misc_name, self.misc_width = "", w - px(38)
        self.misc_menu = tk.Menu(self, tearoff=0, font=self.f_slicer)

        def open_list(_event):
            menu = self.misc_menu
            menu.delete(0, "end")
            files = self.update_misc()                     # read the folder at this moment
            for name in files:
                menu.add_command(label=name, command=lambda n=name: self.pick_misc(n))
            if not files:
                menu.add_command(label="No files in Other Files", state="disabled")
            try:
                menu.tk_popup(self.winfo_rootx() + int(x), self.winfo_rooty() + int(y) + h)
            finally:
                menu.grab_release()

        cv.tag_bind(field, "<ButtonRelease-1>", open_list)
        cv.tag_bind(field, "<Enter>", lambda e: cv.config(cursor="hand2"))
        cv.tag_bind(field, "<Leave>", lambda e: cv.config(cursor=""))
        button = PillButton(self, int(bx), y, int(bw), "Open", "a", self.open_misc)
        button.set("saved", False)                         # dark green
        self.misc_count = cv.create_text(bx + bw / 2, cy + px(75), font=self.f_count,
                                         fill=MUTED, state="disabled")

    def file_subject(self, name):
        """Subject number from the name: "1." to "5." = FR to IDT, anything else = 6 (IBS)."""
        start = name.lstrip().split(".", 1)[0].strip()
        has_dot = "." in name
        return int(start) if has_dot and start in ("1", "2", "3", "4", "5") else 6

    def other_files(self):
        wanted = SUBJECTS.index(self.subject.get()) + 1
        try:
            with os.scandir(OTHER_DIR) as it:
                return sorted((f.name for f in it if f.is_file() and f.name.lower() != "desktop.ini"
                              and self.file_subject(f.name) == wanted),
                              key=str.lower)
        except OSError:
            return []

    def update_misc(self):
        files = self.other_files()
        if self.misc_name not in files:
            self.misc_name = ""
        shown = self.misc_name or "Select file"
        if self.f_slicer.measure(shown) > self.misc_width:
            while shown and self.f_slicer.measure(shown + "...") > self.misc_width:
                shown = shown[:-1]
            shown += "..."
        self.canvas.itemconfig(self.misc_text, text=shown)
        self.canvas.itemconfig(self.misc_count, text=f"{len(files)} files")
        return files

    def pick_misc(self, name):
        self.misc_name = name
        self.update_misc()

    def open_misc(self):
        self.update_misc()
        if self.misc_name:
            self.open_file(os.path.join(OTHER_DIR, self.misc_name))
        else:
            messagebox.showinfo("Miscellaneous", "Select a file from the list first.", parent=self)

    def toggle(self, x, y, w, h):
        def pill(pw, ph, fill, line):
            img = Image.new("RGBA", (pw * SS, ph * SS))
            ImageDraw.Draw(img).rounded_rectangle([0, 0, pw * SS - 1, ph * SS - 1], ph * SS // 2,
                                                  fill=fill, outline=line, width=px(2) * SS)
            return ImageTk.PhotoImage(img.resize((pw, ph), RESAMPLE), master=self)
        cv, half = self.canvas, (w - px(6)) // 2
        self.track = pill(w, h, "#1d2f6f", "#5b7be0")
        self.knob = pill(half, h - px(6), "#e8edff", None)
        cv.create_image(x, y, anchor="nw", image=self.track, tags=("ui",))
        k = cv.create_image(0, y + px(3), anchor="nw", image=self.knob, tags=("ui",))
        labels = {}
        for i, m in enumerate(("View", "Download")):
            labels[m] = cv.create_text(x + px(3) + half * i + half / 2, y + h / 2, text=m,
                                       font=self.f_slicer, state="disabled")

        def draw(*_):
            on = self.mode.get()
            cv.coords(k, x + px(3) + (half if on == "Download" else 0), y + px(3))
            for m, item in labels.items():
                cv.itemconfig(item, fill="#1d2f6f" if m == on else WHITE)

        def click(e):
            self.mode.set("View" if e.x < x + w / 2 else "Download")

        for item in cv.find_overlapping(x, y, x + w, y + h)[1:]:
            cv.tag_bind(item, "<Button-1>", click)
        self.mode.trace_add("write", draw)
        draw()

    def changed(self):
        try:
            with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
                json.dump({"attempt": self.attempt.get(), "subject": self.subject.get(),
                           "mode": self.mode.get()}, f)
        except OSError:
            pass
        self.refresh()

    def lookup(self, type_name):
        key = (type_name, self.attempt.get(), self.subject.get())
        return INDEX.get(key), file_name(*key)

    def refresh(self):
        try:                                    # one folder listing is much faster on G: drive
            with os.scandir(LOCAL_DIR) as it:
                self.saved = {f.name.lower() for f in it if f.name.lower().endswith(".pdf")}
        except OSError:
            self.saved = set()
        down = self.mode.get() == "Download"
        for b, type_name, label in self.buttons:
            url, name = self.lookup(type_name)
            state = "saved" if name.lower() in self.saved else "normal" if url else "missing"
            b.label = ("Download RTP" if down else "Open RTP") if type_name == "RTP" else label
            b.set(state, down)
        self.update_misc()

    def clicked(self, type_name):
        self.refresh()
        url, name = self.lookup(type_name)
        path = os.path.join(LOCAL_DIR, name)
        have = name.lower() in self.saved
        down = self.mode.get() == "Download"
        if have and not down:
            self.open_file(path)
        elif not url:
            messagebox.showinfo("Not available", f"{name[:-4]}\nis not available yet.", parent=self)
        elif not down:
            self.open_link(url)
        elif url not in self.busy:
            if have:
                choice = self.ask_replace(name)
                if choice == "view":
                    self.mode.set("View")
                if choice != "replace":
                    return
            self.download(url, path)

    def open_link(self, url):
        try:
            os.startfile("microsoft-edge:" + url)        # official links open in Edge
        except OSError:
            webbrowser.open(url)

    def ask_replace(self, name):
        """Returns "replace", "view" or None (Esc / closed). Default: switch to View."""
        d, answer = tk.Toplevel(self), []
        d.withdraw()
        d.title("Replace file?")
        d.configure(bg="#ffffff", padx=px(24), pady=px(18))
        d.resizable(False, False)
        d.transient(self)

        def label(text, size, colour, weight="normal"):
            tk.Label(d, text=text, bg="#ffffff", fg=colour, wraplength=px(320),
                     font=("Segoe UI", -px(size), weight)).pack(pady=px(3))

        def done(choice):
            answer.append(choice)
            d.destroy()

        def button(text, bg, fg, choice):
            b = tk.Button(d, text=text, bg=bg, fg=fg, activebackground=bg, activeforeground=fg,
                          relief="flat", bd=0, cursor="hand2", font=("Segoe UI", -px(14), "bold"),
                          highlightthickness=px(2), highlightbackground="#ffffff",
                          highlightcolor="#f5b301", command=lambda: done(choice))
            b.pack(fill="x", pady=(px(8), 0), ipady=px(5))
            b.bind("<Return>", lambda e: done(choice))
            return b

        label("\u26a0", 40, "#d97706")
        label("Replace this file?", 19, "#1e3a8a", "bold")
        label(name, 14, "#111111", "bold")
        label("It is already in your folder. Replacing it will overwrite your notes and highlights.",
              13, "#5b6678")
        view = button("Switch to View mode", "#1e3a8a", "#ffffff", "view")
        button("Replace", "#fee2e2", "#b91c1c", "replace")
        d.bind("<Escape>", lambda e: done(None))
        d.update_idletasks()
        d.geometry(f"+{self.winfo_x() + (self.winfo_width() - d.winfo_reqwidth()) // 2}"
                   f"+{self.winfo_y() + (self.winfo_height() - d.winfo_reqheight()) // 2}")
        d.deiconify()
        d.wait_visibility()
        d.grab_set()
        view.focus_force()                              # default choice
        self.wait_window(d)
        return answer[0] if answer else None

    def download(self, url, path):
        self.busy.add(url)
        self.config(cursor="watch")
        self.canvas.config(cursor="watch")
        result, start = [], time.time()
        if not hasattr(self, "toast_box"):
            self.toast_box = tk.Label(self, bg="#1f2937", fg="#ffffff", font=self.f_btn, padx=px(16), pady=px(8))
            self.hide_job = None
        if self.hide_job:
            self.after_cancel(self.hide_job)
            self.hide_job = None

        def toast(text):
            self.toast_box.config(text=text)
            self.toast_box.place(x=(px(SIDE_W) + px(BASE_W)) // 2, y=px(520), anchor="center")
            self.toast_box.lift()

        def work():
            try:
                os.makedirs(LOCAL_DIR, exist_ok=True)
                download_pdf(url, path)
                result.append(None)
            except Exception as e:
                result.append(e)

        def poll():
            took = f"{time.time() - start:.1f} s"
            if not result:
                toast(f"Downloading... {took}")
                return self.after(100, poll)
            self.busy.discard(url)
            if not self.busy:
                self.config(cursor="")
                self.canvas.config(cursor="")
            self.refresh()
            if not self.busy:
                toast("Download failed" if result[0] else f"Saved in {took}")
                self.hide_job = self.after(2500, self.toast_box.place_forget)
            if result[0]:
                messagebox.showerror("Download failed", str(result[0]), parent=self)

        threading.Thread(target=work, daemon=True).start()
        poll()

    def open_file(self, path):
        try:
            os.startfile(path)
        except Exception as e:
            messagebox.showerror("Could not open", str(e), parent=self)

    def taskbar(self):
        try:
            import ctypes
            u = ctypes.windll.user32
            hwnd = u.GetParent(self.winfo_id())
            u.SetWindowLongW(hwnd, -20, (u.GetWindowLongW(hwnd, -20) & ~0x80) | 0x40000)
            self.withdraw()
            self.after(10, self.deiconify)
        except Exception:
            pass

    def drag_start(self, e):
        self.dragging = "ui" not in self.canvas.gettags("current")
        self.dx, self.dy = e.x_root - self.winfo_x(), e.y_root - self.winfo_y()

    def drag_move(self, e):
        if self.frameless and self.dragging:
            self.geometry(f"+{e.x_root - self.dx}+{e.y_root - self.dy}")


def launch_application(extra_links="", ready=None):
    add_extra_links(extra_links)
    COUNTS.clear()
    COUNTS.update(k[0] for k in INDEX)
    app = App()
    app.update()
    if ready:
        ready()
    app.mainloop()


if __name__ == "__main__":
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mtp_links.txt")
    launch_application(open(p, encoding="utf-8-sig").read() if os.path.exists(p) else "")
