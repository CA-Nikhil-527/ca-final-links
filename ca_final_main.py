# ==================================================
# ICAI CA FINAL STUDY MATERIAL  (RTP + PYQ + Suggested Answers + MTP)
# --------------------------------------------------
# * Every link is stored INSIDE this file (section 2)  -> no scraping, no startup delay.
# * This ONE file is the master copy on GitHub: the laptop exe and the phone page both read it.
# * First time a PDF is opened : downloaded from ICAI and saved in LOCAL_DIR.
# * Every later time           : opened straight from LOCAL_DIR (no internet).
# * Downloads run in a background thread, so the window never freezes.
# ==================================================

import sys
import os
import json
import subprocess
import threading
import urllib.request
from collections import Counter

import tkinter as tk
from tkinter import messagebox


# ==================================================
# 1. SETTINGS
# ==================================================

LOCAL_DIR = r"C:\Users\paith\OneDrive\Desktop\Misc Online\CA Final Study Material - Python\Personal Use\CA Final May 27 Solved Papers"
FALLBACK_DIR = os.path.join(os.path.expanduser("~"), "Downloads", "CA Final May 27 Solved Papers")

HEADERS = {"User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                          "AppleWebKit/537.36 Chrome/130.0 Safari/537.36")}

# ==================================================
# 2. SHARED CONFIG   <<<  EDIT HERE ONLY  >>>
#    The laptop exe AND the phone page both read this block from GitHub.
#    Links, attempts, subjects, card/button labels, colours and texts live here.
#    (Keep it valid JSON: double quotes, commas between items, no trailing commas.)
#    RTP / PYQ / Suggested Answers : 6 file names per attempt, in subject order.
#    MTP : [series code, 6 question timestamps, 6 answer timestamps] per series.
# ==================================================

CONFIG_JSON = r'''
{
 "app": {
  "title": "CA Final Study Material",
  "subtitle": "All the PDFs that you open are saved locally without overriding effect",
  "signature": "Developed by: Nikhil Paithankar",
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


# ==================================================
# 4. LOCAL FOLDER + OPEN / DOWNLOAD
# ==================================================

_local_dir = None


def get_local_dir():
    """Use LOCAL_DIR; if it cannot be created (other PC / drive), use FALLBACK_DIR."""
    global _local_dir
    if _local_dir:
        return _local_dir
    for folder in (LOCAL_DIR, FALLBACK_DIR):
        try:
            os.makedirs(folder, exist_ok=True)
            _local_dir = folder
            return folder
        except OSError:
            continue
    raise OSError("Could not create a download folder.")


def pdf_filename(type_name, attempt, subject):
    """e.g. 'Nov 2026 - FR - RTP.pdf', 'Nov 2026 - Audit - MTP Series 1 Questions.pdf'"""
    month, year = attempt.split()
    if type_name.startswith("MTP"):
        series, kind = type_name[3:].split()
        label = f"MTP Series {series} {kind}"
    else:
        label = type_name                      # RTP / PYQ / Suggested Answers
    return f"{month[:3]} {year} - {SUBJECT_SHORT.get(subject, subject)} - {label}.pdf"


def local_path_for(type_name, attempt, subject, url=None):
    folder = get_local_dir()
    path = os.path.join(folder, pdf_filename(type_name, attempt, subject))
    # files saved earlier under the ICAI file name are renamed to the new format
    if url and not os.path.exists(path):
        old = os.path.join(folder, os.path.basename(url.split("?")[0]))
        if os.path.isfile(old):
            try:
                os.replace(old, path)
            except OSError:
                pass
    return path


# Last selected attempt and subject, remembered between launches
SETTINGS_FILE = os.path.join(os.path.expanduser("~"), ".ca_final_bos.json")


def load_selection():
    """Return (attempt, subject); defaults if nothing valid has been saved."""
    try:
        with open(SETTINGS_FILE, encoding="utf-8") as f:
            data = json.load(f)
        attempt, subject = data.get("attempt"), data.get("subject")
    except (OSError, ValueError, AttributeError):
        attempt = subject = None
    return (attempt if attempt in ATTEMPTS else DEFAULT_ATTEMPT,
            subject if subject in SUBJECTS else SUBJECTS[0])


def save_selection(attempt, subject):
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump({"attempt": attempt, "subject": subject}, f)
    except OSError:
        pass                                    # not worth interrupting the user


def is_cached(path):
    return os.path.isfile(path) and os.path.getsize(path) > 0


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


def launch_file(path):
    """Open with the default PDF application."""
    if sys.platform == "win32":
        os.startfile(path)
    elif sys.platform == "darwin":
        subprocess.Popen(["open", path])
    else:
        subprocess.Popen(["xdg-open", path])


# ==================================================
# 8. POP-UP WINDOW
# ==================================================

# All shapes (rounded window, cards, 3D buttons, slicer buttons) are drawn with
# Pillow at 4x size and scaled down, so edges are perfectly smooth and never blurry.
try:
    from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageTk
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pillow"])
    from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageTk
import tkinter.font as tkfont


def _enable_dpi_awareness():
    """Stops Windows from bitmap-stretching (blurring) the window on scaled screens."""
    if sys.platform != "win32":
        return
    try:
        import ctypes
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)      # per-monitor
        except Exception:
            ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass


_enable_dpi_awareness()

# Set to False if you prefer a normal window with the Windows title bar.
FRAMELESS = True

BASE_W, BASE_H = 800, 508      # window size at 100% scaling
BASE_SIDEBAR_W = 310
BASE_RADIUS = 20

KEY = "#010203"             # transparent key colour (outside the rounded corners)
SIDEBAR = THEME["sidebar"]
PANEL = THEME["panel"]
CARD_BG = THEME["card_bg"]
CARD_BORDER = THEME["card_border"]
HEAD_BLUE = THEME["head_blue"]
MUTED = THEME["muted"]
WHITE, TXT = THEME["white"], THEME["txt"]

# 3D pill button colours (from CONFIG): top/bottom gradient, outline, bottom edge, glow, text
BTN_STYLES = {k: dict(v, glow=tuple(v["glow"])) for k, v in THEME["buttons"].items()}

# Slicer buttons in the left panel (normal / selected)
SLICER_STYLES = THEME["slicers"]
SLICER_H, SLICER_GAP, SLICER_COLS = 32, 8, 3

SCALE = 1.0
SS = 4                      # supersampling factor for crisp edges
RESAMPLE = getattr(Image, "Resampling", Image).LANCZOS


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


# ---------- Widgets drawn on the canvas ----------
class PillButton:
    """3D pill button: lifts on hover, presses down on click."""

    def __init__(self, app, x, y, w, h, label, kind, command):
        self.cv, self.command = app.canvas, command
        self.app, self.w, self.h, self.kind = app, w, h, kind
        self.saved = False
        self.pressed = False
        self.dy = px(3)
        self.imgs = app.button_photos(w, h, kind)
        st = BTN_STYLES[kind]
        self.item = self.cv.create_image(x - px(BTN_PAD_X), y - px(BTN_PAD_T), anchor="nw",
                                         image=self.imgs["normal"], tags=("ui", "btn"))
        self.text = self.cv.create_text(x + w / 2, y + h / 2, text=label, fill=st["text"],
                                        font=app.f_btn, state="disabled")
        for ev, fn in (("<Enter>", self._enter), ("<Leave>", self._leave),
                       ("<ButtonPress-1>", self._press), ("<ButtonRelease-1>", self._release)):
            self.cv.tag_bind(self.item, ev, fn)

    def _show(self, state):
        self.cv.itemconfig(self.item, image=self.imgs[state])

    def set_saved(self, saved):
        """Dark button = PDF already in the local folder, light = needs a download."""
        if saved == self.saved:
            return
        self.saved = saved
        kind = self.kind + "_saved" if saved else self.kind
        self.imgs = self.app.button_photos(self.w, self.h, kind)
        self.cv.itemconfig(self.text, fill=BTN_STYLES[kind]["text"])
        self._show("normal")

    def _enter(self, _):
        self.cv.config(cursor="hand2")
        if not self.pressed:
            self._show("hover")

    def _leave(self, _):
        self.cv.config(cursor="")
        if self.pressed:
            self.pressed = False
            self.cv.move(self.text, 0, -self.dy)
        self._show("normal")

    def _press(self, _):
        self.pressed = True
        self._show("pressed")
        self.cv.move(self.text, 0, self.dy)

    def _release(self, _):
        if not self.pressed:
            return
        self.pressed = False
        self.cv.move(self.text, 0, -self.dy)
        self._show("hover")
        self.command()


class Slicer:
    """Excel-style slicer: a grid of 3D buttons, exactly one selected."""

    def __init__(self, app, x, y, w, items, var):
        """items = list of (button label, value stored in var)."""
        self.cv, self.var = app.canvas, var
        h, gap, cols = px(SLICER_H), px(SLICER_GAP), SLICER_COLS
        bw = (w - gap * (cols - 1)) // cols
        self.imgs = {(k, s): ImageTk.PhotoImage(make_slicer_image(bw, h, k, s))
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


class App(tk.Tk):

    def __init__(self):
        global SCALE
        super().__init__()
        self._busy = set()          # PDFs currently downloading
        self.title(APP["window_title"])
        self.resizable(False, False)
        SCALE = max(1.0, self.winfo_fpixels("1i") / 96.0)

        self.frameless = FRAMELESS and sys.platform == "win32"
        W, H = px(BASE_W), px(BASE_H)
        r = px(BASE_RADIUS) if self.frameless else 0
        self.W, self.H = W, H
        self._photos = []
        self._btn_cache = {}
        self._dragging = False

        if self.frameless:
            self.overrideredirect(True)
            self.configure(bg=KEY)
            self.wm_attributes("-transparentcolor", KEY)
        else:
            self.configure(bg=PANEL)
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"{W}x{H}+{(sw - W) // 2}+{max(0, (sh - H) // 2)}")

        cv = self.canvas = tk.Canvas(self, width=W, height=H, bd=0, highlightthickness=0,
                                     bg=KEY if self.frameless else PANEL)
        cv.place(x=0, y=0)

        # ---------- fonts (pixel sizes, so they match the artwork exactly) ----------
        F = lambda fam, size, **kw: tkfont.Font(root=self, family=fam, size=-px(size), **kw)
        self.f_title = F("Segoe UI Semibold", 25, weight="bold")
        self.f_sub = F("Segoe UI", 13, slant="italic")
        self.f_label = F("Segoe UI", 11, weight="bold")
        self.f_slicer = F("Segoe UI Semibold", 13)
        self.f_row = F("Segoe UI", 15, weight="bold")
        self.f_btn = F("Segoe UI Semibold", 14)
        self.f_count = F("Segoe UI", 11)

        # ---------- geometry ----------
        SW = px(BASE_SIDEBAR_W)
        pad = px(22)
        inner_w = SW - 2 * pad
        card_x = SW + px(24)
        card_w = W - card_x - px(24)
        card_h, gap = px(94), px(12)

        cards = [(c["title"], [tuple(bt) for bt in c["buttons"]]) for c in CONFIG["cards"]]
        rects = [(card_x, px(44) + i * (card_h + gap), card_w, card_h) for i in range(len(cards))]

        # ---------- background ----------
        self._bg = ImageTk.PhotoImage(make_background(W, H, r, SW, rects))
        cv.create_image(0, 0, anchor="nw", image=self._bg)

        # ---------- sidebar ----------
        y = px(50)
        y = self._lines(pad, y, APP["title"], self.f_title, inner_w,
                        px(27.5), WHITE)
        y = self._lines(pad, y + px(10), APP["subtitle"],
                        self.f_sub, inner_w, px(20), WHITE)
        y += px(10) + px(14)

        attempt, subject = load_selection()
        self.attempt_var = tk.StringVar(value=attempt)
        self.subject_var = tk.StringVar(value=subject)
        for var in (self.attempt_var, self.subject_var):
            var.trace_add("write", lambda *a: save_selection(self.attempt_var.get(),
                                                             self.subject_var.get()))

        # button labels: "0. May 27", "1. Nov 26", ...  and  "1. FR", "2. AFM", ...
        attempt_items = [(f"{i}. {a.split()[0][:3]} {a[-2:]}", a)
                         for i, a in enumerate(ATTEMPTS)]
        subject_items = [(f"{i}. {SUBJECT_SHORT[s]}", s)
                         for i, s in enumerate(SUBJECTS, 1)]

        y = self._spaced(pad, y, "ATTEMPT") + px(8)
        attempt_slicer = Slicer(self, pad, y, inner_w, attempt_items, self.attempt_var)
        y = self._spaced(pad, attempt_slicer.bottom + px(20), "SUBJECT") + px(8)
        self.slicers = [attempt_slicer,
                        Slicer(self, pad, y, inner_w, subject_items, self.subject_var)]

        # >>>>>>>>>>>>>>>>>  SIGNATURE <<<<<<<<<<<<<<<<<
        cv.create_text(pad, H - px(12), anchor="sw", text=APP["signature"],
                       fill=TXT, font=("Segoe UI", 9, "italic"), state="disabled")

        # ---------- cards: title + 3D buttons + PDF counts ----------
        self.counts = COUNTS
        self.pill_buttons = []
        for (cx, cy, cw, ch), (title, buttons) in zip(rects, cards):
            t_lines = wrap_lines(self.f_row, title, px(150))
            lh = px(20)
            top = cy + (ch - len(t_lines) * lh) / 2
            for i, line in enumerate(t_lines):
                cv.create_text(cx + px(14), top + i * lh + lh / 2, anchor="w", text=line,
                               fill=HEAD_BLUE, font=self.f_row, state="disabled")
            ax = cx + px(14) + px(150) + px(14)
            aw = cx + cw - px(14) - ax
            n, bgap = len(buttons), px(10)
            bw = (aw - bgap * (n - 1)) / n
            for i, (label, type_name, kind) in enumerate(buttons):
                bx = ax + i * (bw + bgap)
                by = cy + px(12)
                btn = PillButton(self, int(round(bx)), by, int(round(bw)), px(BTN_H), label, kind,
                                 lambda t=type_name: self.open_selected(t))
                self.pill_buttons.append((btn, type_name))
                cv.create_text(bx + bw / 2, by + px(BTN_H) + px(4) + px(9), anchor="n",
                               text=f"{self.counts.get(type_name, 0)} PDFs", fill=MUTED,
                               font=self.f_count, state="disabled")

        # dark/light button colour follows the selection and the local folder
        self.refresh_buttons()
        self.attempt_var.trace_add("write", lambda *a: self.refresh_buttons())
        self.subject_var.trace_add("write", lambda *a: self.refresh_buttons())

        # ---------- Close (X) button, top right ----------
        close = tk.Label(self, text="\u2715", bg=PANEL, fg="#8A94A6",
                         cursor="hand2", font=F("Segoe UI", 12))

        close.place(x=W - px(14) - px(34), y=px(10),
                    width=px(34), height=px(30))

        close.lift()

        close.bind("<Enter>", lambda e: close.config(
            bg="#E5484D", fg=WHITE))

        close.bind("<Leave>", lambda e: close.config(
            bg=PANEL, fg="#8A94A6"))

        close.bind("<Button-1>", lambda e: self.destroy())

        
        # drag the window by any empty area
        cv.bind("<ButtonPress-1>", self._drag_start, add="+")
        cv.bind("<B1-Motion>", self._drag_move, add="+")
        self.bind("<Escape>", lambda e: self.destroy())
        self.focus_force()
        if self.frameless:
            self.after(80, self._enable_taskbar)

    # ---------- drawing helpers ----------
    def _lines(self, x, y, text, font, max_w, line_h, fill):
        """Word-wrapped text with an exact line height. Returns the bottom y."""
        ls = font.metrics("linespace")
        for i, line in enumerate(wrap_lines(font, text, max_w)):
            self.canvas.create_text(x, y + i * line_h + (line_h - ls) / 2, anchor="nw",
                                    text=line, font=font, fill=fill, state="disabled")
        return y + len(wrap_lines(font, text, max_w)) * line_h

    def _spaced(self, x, y, text):
        """Small bold label with letter-spacing. Returns the bottom y."""
        cx = x
        for ch in text:
            self.canvas.create_text(cx, y, anchor="nw", text=ch, font=self.f_label,
                                    fill=WHITE, state="disabled")
            cx += self.f_label.measure(ch) + px(1.3)
        return y + self.f_label.metrics("linespace")

    def button_photos(self, w, h, kind):
        key = (w, h, kind)
        if key not in self._btn_cache:
            self._btn_cache[key] = {s_: ImageTk.PhotoImage(make_button_image(w, h, kind, s_))
                                    for s_ in ("normal", "hover", "pressed")}
        return self._btn_cache[key]

    # ---------- window behaviour ----------
    def _enable_taskbar(self):
        """Borderless windows get no taskbar button on Windows; add one so the
        window can always be brought back after Chrome opens."""
        try:
            import ctypes
            user32 = ctypes.windll.user32
            hwnd = user32.GetParent(self.winfo_id())
            style = user32.GetWindowLongW(hwnd, -20)           # GWL_EXSTYLE
            style = (style & ~0x00000080) | 0x00040000         # drop TOOLWINDOW, add APPWINDOW
            user32.SetWindowLongW(hwnd, -20, style)
            self.withdraw()
            self.after(10, self.deiconify)
        except Exception:
            pass

    def _bring_front(self):
        """Put this window back on top of Chrome (without keeping it always-on-top)."""
        try:
            self.deiconify()
            self.attributes("-topmost", True)
            self.after(150, lambda: self.attributes("-topmost", False))
        except tk.TclError:
            pass

    def _drag_start(self, e):
        self._dragging = "ui" not in self.canvas.gettags("current")
        self._dx, self._dy = e.x_root - self.winfo_x(), e.y_root - self.winfo_y()

    def _drag_move(self, e):
        if self.frameless and self._dragging:
            self.geometry(f"+{e.x_root - self._dx}+{e.y_root - self._dy}")

    # ---------- button colours ----------
    def refresh_buttons(self):
        attempt, subject = self.attempt_var.get(), self.subject_var.get()
        for btn, type_name in self.pill_buttons:
            url = INDEX.get((type_name, attempt, subject))
            saved = False
            if url:
                try:
                    saved = is_cached(local_path_for(type_name, attempt, subject, url))
                except OSError:
                    pass
            btn.set_saved(saved)

    # ---------- Open the selected PDF ----------
    def open_selected(self, type_name):
        attempt, subject = self.attempt_var.get(), self.subject_var.get()
        url = INDEX.get((type_name, attempt, subject))
        if url is None:
            label = CONFIG["type_labels"].get(type_name, type_name)
            messagebox.showinfo("Not available",
                                f"{label} is not available for\n{subject}\n({attempt}).")
            return
        try:
            path = local_path_for(type_name, attempt, subject, url)
        except OSError as e:
            messagebox.showerror("Error", str(e))
            return

        # 1) already saved on this computer -> open instantly, no internet
        if is_cached(path):
            self.refresh_buttons()
            self._launch(path)
            return

        # 2) first time -> download in the background, then open
        if url in self._busy:
            return                                   # ignore repeat clicks
        self._busy.add(url)
        self.config(cursor="watch")
        result = {}

        def work():
            try:
                download_pdf(url, path)
            except Exception as e:
                result["error"] = e
            result["done"] = True

        threading.Thread(target=work, daemon=True).start()
        self._poll(url, path, result)

    def _poll(self, url, path, result):
        if not result.get("done"):
            self.after(150, self._poll, url, path, result)
            return
        self._busy.discard(url)
        if not self._busy:
            self.config(cursor="")
        if "error" in result:
            messagebox.showerror(
                "Download failed",
                f"Could not download the PDF (internet needed for the first open):\n{result['error']}")
        else:
            self.refresh_buttons()                   # button turns dark: PDF is now saved
            self._launch(path)

    def _launch(self, path):
        try:
            launch_file(path)
            # the PDF viewer grabs the screen when it opens - bring this window back on top
            self.after(1200, self._bring_front)
            self.after(3000, self._bring_front)
        except Exception as e:
            messagebox.showerror("Error", f"Could not open the file:\n{e}")



# ==================================================
# 9. RUN
# ==================================================

def launch_application():
    """Entry point used by the launcher exe (and by running this file directly)."""
    App().mainloop()


if __name__ == "__main__":
    launch_application()
