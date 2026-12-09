# ==================================================
# ICAI CA FINAL DOWNLOADER  (RTP + PYQ + Suggested Answers + MTP)
# ==================================================

import sys
import subprocess
import re
import html
import os
import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin, urlparse, parse_qs

try:
    import requests
    import pandas as pd
    from bs4 import BeautifulSoup
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install",
                           "requests", "beautifulsoup4", "pandas"])
    import requests
    import pandas as pd
    from bs4 import BeautifulSoup

import tkinter as tk
from tkinter import ttk, messagebox, filedialog


# ==================================================
# 1. SETTINGS
# ==================================================

PYQ_URL = "https://www.icai.org/post/question-papers-final-course"
ANS_URL = "https://www.icai.org/post/suggested-answer-final-course"
RTP_URL = "https://boslive.icai.org/education_content_rtp.php?c=Final"

HEADERS = {"User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                          "AppleWebKit/537.36 Chrome/130.0 Safari/537.36")}

ALLOWED_SUBJECTS = {
    "Financial Reporting",
    "Advanced Financial Management",
    "Advanced Auditing, Assurance and Professional Ethics",
    "Direct Tax Laws & International Taxation",
    "Indirect Tax Laws",
    "Integrated Business Solutions",
}

# Online list of extra MTP links. Edit this file on GitHub to update every copy of the exe.
MTP_REMOTE_URL = ("https://raw.githubusercontent.com/"
                  "CA-Nikhil-527/ca-final-links/main/mtp_links.txt")
# Last good copy, used if GitHub cannot be reached
MTP_CACHE = os.path.join(os.path.expanduser("~"), ".ca_final_mtp_links.txt")

DOWNLOAD_DIR = os.path.join(os.path.expanduser("~"), "Downloads", "ICAI_CA_Final")

# Remembers the last selected attempt and subject between launches
SETTINGS_FILE = os.path.join(os.path.expanduser("~"), ".ca_final_selection.json")
DISPLAY_ONLY_ATTEMPTS = ["May 2027"]      # shown as a button even with no links
FAINT_MIX = 0.6                            # how much a button fades when it has no link

MONTHS = {"jan": "January", "feb": "February", "mar": "March", "apr": "April",
          "may": "May", "jun": "June", "jul": "July", "aug": "August",
          "sep": "September", "oct": "October", "nov": "November", "dec": "December"}

MONTH_PATTERN = (
    r"\b(January|February|March|April|May|June|July|August|September|October|November|December|"
    r"Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Oct|Nov|Dec)"
    r"\s*,?\s*(20\d{2})\b"
)

session = requests.Session()
session.headers.update(HEADERS)


# ==================================================
# 2. HELPERS
# ==================================================

def get_attempt(text):
    text = html.unescape(str(text))
    m = re.search(MONTH_PATTERN, text, re.IGNORECASE)
    if not m:
        return None
    return MONTHS[m.group(1)[:3].lower()] + " " + m.group(2)


def clean_name(name):
    name = re.sub(r'[<>:"/\\|?*]', "", name)
    name = re.sub(r"\s+", " ", name)
    return name.strip(" .")


def normalise_subject(text):
    text = html.unescape(str(text))
    text = re.sub(r"^Paper[\s-]*\d+[A-Z]?\s*:\s*", "", text, flags=re.IGNORECASE)
    text = clean_name(text)
    if text.startswith("Integrated Business Solutions"):
        text = "Integrated Business Solutions"
    return text


def valid_icai_url(url):
    host = (urlparse(url).hostname or "").lower()
    return host == "icai.org" or host.endswith(".icai.org")


def get_soup(url, referer=None):
    headers = {"Referer": referer} if referer else {}
    r = session.get(url, headers=headers, timeout=60)
    r.raise_for_status()
    return BeautifulSoup(r.content, "html.parser")


# ==================================================
# 3. PYQ SCRAPER
# ==================================================

def get_attempt_from_link(anchor):
    for node in anchor.find_all_previous(string=True):
        if node.parent.name in ["script", "style", "noscript"]:
            continue
        text = str(node).strip()
        if len(text) > 80:
            continue
        attempt = get_attempt(text)
        if attempt:
            return attempt

    attempt = get_attempt(anchor.get("href", ""))
    if attempt:
        return attempt

    for parent in anchor.parents:
        if parent.name in ["body", "html", "table", "main"]:
            continue
        text = parent.get_text(" ", strip=True)
        m = re.match(r"^\s*" + MONTH_PATTERN, text, re.IGNORECASE)
        if m:
            return get_attempt(m.group(0))
    return None


def scrape_pyq():
    soup = get_soup(PYQ_URL)
    records, seen = [], set()

    for a in soup.find_all("a", href=True):
        href = html.unescape(a["href"]).strip()
        pdf_url = urljoin(PYQ_URL, href)

        if ".pdf" not in urlparse(pdf_url).path.lower():
            continue
        if not valid_icai_url(pdf_url):
            continue

        label = a.get_text(" ", strip=True)
        if "hindi" in (label + " " + href).lower():
            continue

        subject = normalise_subject(
            a.get_text(" ", strip=True) or a.get("title") or a.get("aria-label") or "")
        attempt = get_attempt_from_link(a)

        if not attempt or not subject or pdf_url in seen:
            continue
        seen.add(pdf_url)
        records.append({"Attempt": attempt, "Subject": subject,
                        "PDF Link": pdf_url, "Type": "PYQ"})
    return records


# ==================================================
# 4. SUGGESTED ANSWERS SCRAPER
# ==================================================

def scrape_answers():
    main = get_soup(ANS_URL)
    pages = {}

    for a in main.find_all("a", href=True):
        label = a.get_text(" ", strip=True)
        href = html.unescape(a["href"]).strip()
        full = urljoin(ANS_URL, href)

        if "sugg-ans-final-" not in full.lower():
            continue
        if "hindi" in (label + " " + full).lower():
            continue
        attempt = get_attempt(label) or get_attempt(full)
        if attempt:
            pages[attempt] = full

    records = []
    for attempt, url in pages.items():
        try:
            page = get_soup(url, referer=ANS_URL)
        except Exception:
            continue
        for a in page.find_all("a", href=True):
            label = a.get_text(" ", strip=True)
            m = re.match(r"^\s*Paper\s*[-–]?\s*([1-6])\s*:\s*(.+?)\s*$", label, re.IGNORECASE)
            if not m:
                continue
            link = urljoin(url, html.unescape(a["href"]))
            if not valid_icai_url(link) or not urlparse(link).path.lower().endswith(".pdf"):
                continue
            records.append({"Attempt": attempt, "Subject": normalise_subject(m.group(2)),
                            "PDF Link": link, "Type": "Suggested Answers"})
    return records


# ==================================================
# 5. RTP SCRAPER
# ==================================================

def scrape_rtp():
    main = get_soup(RTP_URL)
    attempts = {}

    def add(href, label=""):
        href = html.unescape(str(href)).strip()
        if "education_content_rtp_list.php" not in href.lower():
            return
        url = urljoin(RTP_URL, href)
        year_value = parse_qs(urlparse(url).query).get("content_year", [""])[0]
        source = year_value or label
        if "hindi" in source.lower() or "hindi" in label.lower():
            return
        attempt = get_attempt(source) or get_attempt(label)
        if attempt:
            attempts[attempt] = url

    for a in main.find_all("a", href=True):
        add(a["href"], a.get_text(" ", strip=True))

    for el in main.find_all(attrs={"onclick": True}):
        onclick = html.unescape(el.get("onclick", ""))
        for h in re.findall(r"""['"]([^'"]*education_content_rtp_list\.php[^'"]*)['"]""",
                            onclick, re.IGNORECASE):
            add(h, onclick)

    for h in re.findall(r"""(?:href\s*=\s*|['"])([^"'<>]*education_content_rtp_list\.php[^"'<>]*)""",
                        str(main), re.IGNORECASE):
        add(h)

    records, seen = [], set()
    for attempt, url in attempts.items():
        page = get_soup(url, referer=RTP_URL)
        for row in page.find_all("tr"):
            cells = row.find_all("td")
            if len(cells) < 2:
                continue
            text = cells[0].get_text(" ", strip=True)
            if not text:
                continue
            subject = normalise_subject(text)
            if subject not in ALLOWED_SUBJECTS:
                continue

            links = cells[-1].find_all("a", href=True) or row.find_all("a", href=True)
            for a in links:
                link = urljoin(url, html.unescape(a["href"]))
                p = urlparse(link)
                host = (p.hostname or "").lower()
                if p.scheme not in ("http", "https"):
                    continue
                if not (host == "boslive.icai.org" or host.endswith(".icai.org")):
                    continue
                if "hindi" in link.lower() or link in seen:
                    continue
                seen.add(link)
                records.append({"Attempt": attempt, "Subject": subject,
                                "PDF Link": link, "Type": "RTP"})
                break
    return records


# ==================================================
# 6. BUILD COMBINED DATAFRAME
# ==================================================

DF_COLUMNS = ["Attempt", "Subject", "PDF Link", "Type"]


# ---------- MTP (Mock Test Papers) ----------
# MTP page needs a login, so the links are stored here directly.
# Each row = (attempt, type, series-code in file name, [6 timestamps in subject order]).
# Subject order is always: FR, AFM, AAPE, DT, IDT, IBS  (paper codes 42..47).
MTP_BASE = "https://boslive.icai.org/mock_test_paper/"

MTP_SUBJECTS = [
    "Financial Reporting",
    "Advanced Financial Management",
    "Advanced Auditing, Assurance and Professional Ethics",
    "Direct Tax Laws & International Taxation",
    "Indirect Tax Laws",
    "Integrated Business Solutions",
]

MTP_BLOCKS = [
    # ---- November 2026 ----
    ("November 2026", "mtp 2 nov 26 questions", 72, [1790159765, 1790240807, 1790427600, 1790677701, 1790856179, 1790856234]),
    ("November 2026", "mtp 2 nov 26 answers",   72, [1790165449, 1790427523, 1790599870, 1790771496, 1791200693, 1791200616]),
    ("November 2026", "mtp 1 nov 26 questions", 73, [1788870669, 1791794531, 1789389263, 1789556095, 1789735211, 1789982840]),
    ("November 2026", "mtp 1 nov 26 answers",   73, [1788957692, 1789129381, 1789537312, 1789646640, 1789982777, 1789992911]),
    # ---- May 2026 ----
    ("May 2026", "mtp 2 may 26 questions", 66, [1774928134, 1775110338, 1775365271, 1775476582, 1775738055, 1775820473]),
    ("May 2026", "mtp 2 may 26 answers",   66, [1775043770, 1775365092, 1775551609, 1778045858, 1775826038, 1776314855]),
    ("May 2026", "mtp 1 may 26 questions", 65, [1773548900, 1773662445, 1774009560, 1774008731, 1774346287, 1774440497]),
    ("May 2026", "mtp 1 may 26 answers",   65, [1773663913, 1776234745, 1774009560, 1778045824, 1774439775, 1774928237]),
    # ---- January 2026 ----
    ("January 2026", "mtp 2 jan 26 questions", 59, [1764764687, 1764910515, 1765175159, 1765193506, 1765974184, 1765542055]),
    ("January 2026", "mtp 2 jan 26 answers",   59, [1764910420, 1765018954, 1765352983, 1765452261, 1765974184, 1765945084]),
    ("January 2026", "mtp 1 jan 26 questions", 60, [1763183983, 1763461783, 1765452869, 1763877905, 1765195307, 1764241551]),
    ("January 2026", "mtp 1 jan 26 answers",   60, [1763461378, 1763638652, 1763878160, 1765880292, 1765195307, 1764490398]),
    # ---- September 2025 ----
    ("September 2025", "mtp 2 sep 25 questions", 54, [1754997945, 1756186362, 1754396464, 1754480404, 1754571478, 1754656738]),
    ("September 2025", "mtp 2 sep 25 answers",   54, [1754997991, 1754395152, 1754975640, 1754571278, 1754653476, 1754975843]),
    ("September 2025", "mtp 1 sep 25 questions", 53, [1752990531, 1753101325, 1753188369, 1753277065, 1755664707, 1753439043]),
    ("September 2025", "mtp 1 sep 25 answers",   53, [1753172660, 1753339237, 1753434169, 1754477371, 1755664822, 1753548175]),
    # ---- May 2025 ----
    ("May 2025", "mtp 2 may 25 questions", 45, [1743597609, 1743739649, 1743938890, 1744028959, 1744189860, 1744375398]),
    ("May 2025", "mtp 2 may 25 answers",   45, [1743739796, 1743938955, 1744114962, 1744435095, 1744435217, 1776265045]),
    ("May 2025", "mtp 1 may 25 questions", 46, [1741518748, 1742270608, 1744348705, 1742537316, 1742537075, 1742466304]),
    ("May 2025", "mtp 1 may 25 answers",   46, [1741872132, 1741872043, 1746185469, 1742537499, 1743675566, 1742880027]),
    # ---- November 2024 ----
    ("November 2024", "mtp 2 nov 24 questions", 38, [1727615952, 1727757572, 1727844102, 1727931683, 1729145589, 1728274859]),
    ("November 2024", "mtp 2 nov 24 answers",   38, [1727757759, 1727929739, 1728043356, 1728106694, 1728275081, 1728304011]),
    ("November 2024", "mtp 1 nov 24 questions", 32, [1727245999, 1730700524, 1726143816, 1726400958, 1726743379, 1726912732]),
    ("November 2024", "mtp 1 nov 24 answers",   32, [1726034062, 1726806565, 1727334335, 1726671786, 1726745732, 1727064720]),
    # ---- May 2024 ----
    ("May 2024", "mtp 2 may 24 questions", 20, [1711719845, 1712116939, 1712235647, 1712590395, 1712664091, 1714382081]),
    ("May 2024", "mtp 2 may 24 answers",   20, [1712751648, 1712571286, 1712590854, 1713009943, 1712895168, 1713164254]),
    ("May 2024", "mtp 1 may 24 questions", 18, [1710952728, 1709640929, 1709813954, 1709994332, 1713949250, 1710413387]),
    ("May 2024", "mtp 1 may 24 answers",   18, [1710997965, 1709814815, 1710055410, 1710333515, 1715748314, 1710738676]),
]


def build_mtp_dataframe():
    """Returns the MTP dataframe (columns: attempt, subject, link, type)."""
    rows = []
    for attempt, mtp_type, code, stamps in MTP_BLOCKS:
        kind = mtp_type.split()[-1].upper()          # QUESTIONS / ANSWERS
        for i, (subject, ts) in enumerate(zip(MTP_SUBJECTS, stamps)):
            link = f"{MTP_BASE}MTP_{code}_{42 + i}_{kind}_{ts}.pdf"
            rows.append((attempt, subject, link, mtp_type))
    return pd.DataFrame(rows, columns=["attempt", "subject", "link", "type"])


MTP_TYPE_RE = re.compile(r"mtp\s*(\d+)\b.*?\b(questions?|answers?)\b", re.IGNORECASE)


def normalise_mtp(mtp_df):
    """Convert the MTP dataframe into the same 4 columns used everywhere else.
    Type becomes: 'MTP1 Questions', 'MTP1 Answers', 'MTP2 Questions', 'MTP2 Answers'."""
    if mtp_df is None or len(mtp_df) == 0:
        return pd.DataFrame(columns=DF_COLUMNS)

    d = mtp_df.copy()
    d.columns = [str(c).strip().lower() for c in d.columns]
    d = d.rename(columns={"attempt": "Attempt", "subject": "Subject",
                          "link": "PDF Link", "pdf link": "PDF Link", "type": "Type"})

    rows = []
    for _, r in d.iterrows():
        m = MTP_TYPE_RE.search(str(r["Type"]))
        if not m:
            continue
        kind = "Questions" if m.group(2).lower().startswith("q") else "Answers"
        rows.append({
            "Attempt": str(r["Attempt"]).strip(),
            "Subject": normalise_subject(r["Subject"]),
            "PDF Link": str(r["PDF Link"]).strip(),
            "Type": f"MTP{int(m.group(1))} {kind}",
        })
    return pd.DataFrame(rows, columns=DF_COLUMNS)


# ---------- Extra MTP links from GitHub ----------
# One link per line:   Attempt | Type | Subject | Link
#                      May 2027 | MTP1 Questions | FR | https://boslive.icai.org/...pdf
SUBJECT_CODES = dict(zip(("fr", "afm", "audit", "dt", "idt", "ibs"), MTP_SUBJECTS))
MTP_TYPES = {t.lower(): t for t in ("MTP1 Questions", "MTP1 Answers",
                                    "MTP2 Questions", "MTP2 Answers")}


def parse_mtp_lines(text):
    """Turns the text file into rows. A wrong line is skipped; the others still load."""
    rows = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) == 4:
            attempt = get_attempt(parts[0])
            mtp_type = MTP_TYPES.get(" ".join(parts[1].lower().split()))
            subject = SUBJECT_CODES.get(parts[2].lower())
            if subject is None and parts[2] in MTP_SUBJECTS:
                subject = parts[2]
            link = parts[3]
            if (attempt and mtp_type and subject and link.startswith("https://")
                    and valid_icai_url(link)):          # only ICAI links are accepted
                rows.append((attempt, subject, link, mtp_type))
                continue
        print("[MTP online] skipped line:", line)
    return pd.DataFrame(rows, columns=DF_COLUMNS)


def load_remote_mtp():
    """Reads the GitHub file; falls back to the last saved copy."""
    try:
        r = session.get(MTP_REMOTE_URL, timeout=10)
        r.raise_for_status()
        text = r.content.decode("utf-8-sig")
        try:
            with open(MTP_CACHE, "w", encoding="utf-8") as f:
                f.write(text)
        except OSError:
            pass
    except Exception as e:
        print(f"[MTP online] not reachable: {e}")
        try:
            with open(MTP_CACHE, encoding="utf-8") as f:
                text = f.read()
        except (OSError, ValueError):
            text = ""
    return parse_mtp_lines(text)


def build_dataframe():
    # the scrapers run side by side (same scraping logic), so loading is faster
    records = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = [(name, pool.submit(fn)) for name, fn in
                (("RTP", scrape_rtp), ("PYQ", scrape_pyq), ("Suggested Answers", scrape_answers))]
        remote_job = pool.submit(load_remote_mtp)
        for name, job in jobs:
            try:
                records += job.result()
            except Exception as e:
                print(f"[{name}] failed: {e}")
    df = pd.DataFrame(records, columns=DF_COLUMNS)

    # join MTP data: links in this file + links from GitHub (GitHub wins if both have one)
    try:
        mtp = normalise_mtp(build_mtp_dataframe())
        try:
            mtp = pd.concat([mtp, remote_job.result()], ignore_index=True)
            mtp = mtp.drop_duplicates(["Attempt", "Subject", "Type"], keep="last")
        except Exception as e:
            print(f"[MTP online] failed: {e}")
        df = pd.concat([df, mtp], ignore_index=True)
    except Exception as e:
        print(f"[MTP] failed: {e}")

    return df.reset_index(drop=True)


def unique_in_order(series):
    return list(dict.fromkeys(series.tolist()))


def attempt_order(attempt):
    """Sort key: (year, month number)."""
    month, year = attempt.split()
    return int(year), list(MONTHS.values()).index(month)


def load_selection():
    """Returns the (attempt, subject) saved on the last run, or (None, None)."""
    try:
        with open(SETTINGS_FILE, encoding="utf-8") as f:
            data = json.load(f)
        return data.get("attempt"), data.get("subject")
    except (OSError, ValueError, AttributeError):
        return None, None


def save_selection(attempt, subject):
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump({"attempt": attempt, "subject": subject}, f)
    except OSError:
        pass


# ==================================================
# 7. DOWNLOAD LOGIC
# ==================================================

import webbrowser

CHROME_PATHS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    os.path.expanduser(r"~\AppData\Local\Google\Chrome\Application\chrome.exe"),
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium-browser",
]


def get_chrome():
    for path in CHROME_PATHS:
        if os.path.exists(path):
            webbrowser.register("chrome-custom", None, webbrowser.BackgroundBrowser(path))
            return webbrowser.get("chrome-custom")
    for name in ("chrome", "google-chrome", "chromium"):
        try:
            return webbrowser.get(name)
        except webbrowser.Error:
            pass
    return webbrowser.get()  # default browser fallback


def open_in_chrome(url):
    get_chrome().open_new_tab(url)


# Names used for the suggested file name in the "Save as" box (Download mode)
DOWNLOAD_LABELS = {"RTP": "RTP", "PYQ": "Question Paper",
                   "Suggested Answers": "Suggested Answers",
                   "MTP1 Questions": "MTP Series 1 Questions",
                   "MTP1 Answers": "MTP Series 1 Answers",
                   "MTP2 Questions": "MTP Series 2 Questions",
                   "MTP2 Answers": "MTP Series 2 Answers"}


def save_pdf(url, path):
    """Downloads a PDF to `path`. Raises an error if the server does not send a PDF."""
    tmp = path + ".part"
    try:
        with session.get(url, stream=True, timeout=60) as r:
            r.raise_for_status()
            chunks = r.iter_content(65536)
            head = b""
            for chunk in chunks:
                head += chunk
                if len(head) >= 5:
                    break
            if not head.startswith(b"%PDF"):
                raise ValueError("The server did not return a PDF file.")
            with open(tmp, "wb") as f:
                f.write(head)
                for chunk in chunks:
                    if chunk:
                        f.write(chunk)
        os.replace(tmp, path)
    except Exception:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise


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

BASE_W, BASE_H = 760, 580      # window size at 100% scaling
BASE_SIDEBAR_W = 270
BASE_RADIUS = 20

KEY = "#010203"             # transparent key colour (outside the rounded corners)
SIDEBAR = "#1E3A8A"
PANEL = "#F4F6FA"
CARD_BG = "#FFFFFF"
CARD_BORDER = "#D5DCE8"
DD_FILL = "#1D2F6E"
DD_BORDER = "#5B7BE0"
DD_BORDER_ON = "#8FA8F0"
HEAD_BLUE = "#1D4ED8"
MUTED = "#5B6678"
WHITE, TXT = "#FFFFFF", "#F1F5F9"
TG_ACTIVE, TG_ACTIVE_TEXT = "#E8EEFF", "#1E3A8A"      # Open / Download switch

# 3D pill button colours: gradient top/bottom, outline, solid bottom edge, soft glow, text
BTN_STYLES = {
    "q": dict(top="#FFF4E8", bottom="#FFD6AD", border="#F59E4B", edge="#D9773A",
              glow=(154, 52, 18), text="#9A3412"),
    "a": dict(top="#EAFDF0", bottom="#B9EFC8", border="#4FC97F", edge="#2E9E5B",
              glow=(22, 101, 52), text="#166534"),
}

# Excel-style slicer buttons (same selected / unselected design as CA Final BoS).
SLICER_STYLES = {
    "off": dict(top="#FFFFFF", bottom="#D6DEEF", border="#A9B8DA", edge="#7F91BD",
                text="#1E3A8A"),
    "on": dict(top="#FFE27A", bottom="#F5B301", border="#D99A00", edge="#9C6B00",
               text="#3B2600"),
}
SLICER_H, SLICER_GAP, SLICER_COLS = 32, 8, 3

SUBJECT_SHORT = {
    "Financial Reporting": "FR",
    "Advanced Financial Management": "AFM",
    "Advanced Auditing, Assurance and Professional Ethics": "Audit",
    "Direct Tax Laws & International Taxation": "DT",
    "Indirect Tax Laws": "IDT",
    "Integrated Business Solutions": "IBS",
}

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


def fade_style(st, t=FAINT_MIX):
    """Same button style, blended towards white (used when no link exists)."""
    f = lambda c, k: "#%02x%02x%02x" % mix(hex_rgb(c), (255, 255, 255), k)
    out = dict(st)
    for key in ("top", "bottom", "border", "edge"):
        out[key] = f(st[key], t)
    out["text"] = f(st["text"], 0.5)
    return out


def rr_mask(size, box, radius):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle([box[0], box[1], box[2] - 1, box[3] - 1],
                                        radius=max(0, radius), fill=255)
    return m


BTN_PAD_X, BTN_PAD_T, BTN_PAD_B = 12, 2, 18      # room around a button for its shadow
BTN_H = 42


def make_button_image(w, h, kind, state, faint=False):
    """3D pill button (gradient, bright top edge, solid bottom edge, soft shadow)."""
    st = BTN_STYLES[kind]
    if faint:
        st = fade_style(st)
    S = SS
    padx, padt, padb = px(BTN_PAD_X), px(BTN_PAD_T), px(BTN_PAD_B)
    iw, ih = w + 2 * padx, h + padt + padb
    big = (iw * S, ih * S)
    pressed = state == "pressed"
    dy = px(3) if pressed else 0
    hard = px(1) if pressed else px(4)
    soft_dy = px(3) if pressed else px(7)
    soft_a = {"normal": .28, "hover": .34, "pressed": .16}[state]
    if faint:
        soft_a *= 0.35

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


def make_toggle_image(w, h, active):
    """Open / Download switch: rounded track with a highlighted half."""
    S = SS
    big = (w * S, h * S)
    bw, inset = px(2), px(4)
    out = Image.new("RGBA", big, hex_rgb(DD_BORDER) + (255,))
    out.putalpha(rr_mask(big, (0, 0, w * S, h * S), h * S / 2))
    fill = Image.new("RGBA", big, hex_rgb(DD_FILL) + (255,))
    fill.putalpha(rr_mask(big, (bw * S, bw * S, (w - bw) * S, (h - bw) * S), (h / 2 - bw) * S))
    out = Image.alpha_composite(out, fill)
    x0, x1 = (inset, w / 2) if active == "open" else (w / 2, w - inset)
    seg = Image.new("RGBA", big, hex_rgb(TG_ACTIVE) + (255,))
    seg.putalpha(rr_mask(big, (x0 * S, inset * S, x1 * S, (h - inset) * S), (h - 2 * inset) * S / 2))
    out = Image.alpha_composite(out, seg)
    return out.resize((w, h), RESAMPLE)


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

    out = layer((0, 0, 0), box(depth + px(2)).point(lambda v: int(v * .30)))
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
        self.pressed = False
        self.dy = px(3)
        self.imgs = app.button_photos(w, h, kind)
        self.faint_imgs = app.button_photos(w, h, kind, faint=True)
        self.faint, self.kind, self.type_name = False, kind, None
        st = BTN_STYLES[kind]
        self.item = self.cv.create_image(x - px(BTN_PAD_X), y - px(BTN_PAD_T), anchor="nw",
                                         image=self.imgs["normal"], tags=("ui", "btn"))
        self.text = self.cv.create_text(x + w / 2, y + h / 2, text=label, fill=st["text"],
                                        font=app.f_btn, state="disabled")
        # Download mode: "Open ..." becomes "Download ..." and a download icon appears
        self.font = app.f_btn
        self.label_open = label
        self.label_dl = label.replace("Open", "Download", 1)
        self.cx, self.cy = x + w / 2, y + h / 2
        self.icon_w, self.icon_gap = px(13), px(7)
        self.icon = [self.cv.create_line(0, 0, 0, 0, fill=st["text"], width=max(2, px(2)),
                                         capstyle="round", joinstyle="round", state="hidden")
                     for _ in range(3)]
        for ev, fn in (("<Enter>", self._enter), ("<Leave>", self._leave),
                       ("<ButtonPress-1>", self._press), ("<ButtonRelease-1>", self._release)):
            self.cv.tag_bind(self.item, ev, fn)

    def _show(self, state):
        imgs = self.faint_imgs if self.faint else self.imgs
        self.cv.itemconfig(self.item, image=imgs[state])

    def set_faint(self, on):
        """Fade the button when no link exists for the current attempt + subject."""
        if on == self.faint:
            return
        self.faint = on
        st = fade_style(BTN_STYLES[self.kind]) if on else BTN_STYLES[self.kind]
        self.cv.itemconfig(self.text, fill=st["text"])
        for it in self.icon:
            self.cv.itemconfig(it, fill=st["text"])
        self._show("normal")

    def _enter(self, _):
        self.cv.config(cursor="hand2")
        if not self.pressed:
            self._show("hover")

    def _leave(self, _):
        self.cv.config(cursor="")
        if self.pressed:
            self.pressed = False
            self._shift(-self.dy)
        self._show("normal")

    def _press(self, _):
        self.pressed = True
        self._show("pressed")
        self._shift(self.dy)

    def _release(self, _):
        if not self.pressed:
            return
        self.pressed = False
        self._shift(-self.dy)
        self._show("hover")
        self.command()

    def _shift(self, dy):
        self.cv.move(self.text, 0, dy)
        for it in self.icon:
            self.cv.move(it, 0, dy)

    def set_download(self, on):
        """Switch between the normal label and the download label with its icon."""
        if on:
            total = self.icon_w + self.icon_gap + self.font.measure(self.label_dl)
            left = self.cx - total / 2
            self.cv.itemconfig(self.text, text=self.label_dl, anchor="w")
            self.cv.coords(self.text, left + self.icon_w + self.icon_gap, self.cy)
            s, top = self.icon_w, self.cy - self.icon_w / 2
            mid = left + s / 2
            shaft, head, tray = self.icon
            self.cv.coords(shaft, mid, top, mid, top + s * 0.66)
            self.cv.coords(head, mid - s * 0.30, top + s * 0.38, mid, top + s * 0.68,
                           mid + s * 0.30, top + s * 0.38)
            self.cv.coords(tray, left, top + s * 0.72, left, top + s, left + s, top + s,
                           left + s, top + s * 0.72)
            for it in self.icon:
                self.cv.itemconfig(it, state="disabled")
        else:
            self.cv.itemconfig(self.text, text=self.label_open, anchor="center")
            self.cv.coords(self.text, self.cx, self.cy)
            for it in self.icon:
                self.cv.itemconfig(it, state="hidden")


class Slicer:
    """Excel-style grid of 3D buttons; exactly one value is selected."""

    def __init__(self, app, x, y, w, items, var):
        """items = list of (button label, value stored in var)."""
        self.cv, self.var = app.canvas, var
        h, gap, cols = px(SLICER_H), px(SLICER_GAP), SLICER_COLS
        bw = (w - gap * (cols - 1)) // cols
        self.imgs = {
            (kind, state): ImageTk.PhotoImage(make_slicer_image(bw, h, kind, state))
            for kind in SLICER_STYLES
            for state in ("normal", "hover", "pressed")
        }
        self.buttons = {}  # value -> (image item, text item, text centre)
        self.hover = self.pressed = None

        for i, (label, value) in enumerate(items):
            row, col = divmod(i, cols)
            bx, by = x + col * (bw + gap), y + row * (h + gap + px(2))
            item = self.cv.create_image(bx, by, anchor="nw", tags=("ui", "slicer"))
            centre = (bx + bw / 2, by + h / 2)
            text = self.cv.create_text(*centre, text=label, font=app.f_slicer,
                                       state="disabled")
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
        self.var.set(value)



class ToggleSwitch:
    """Open / Download switch. Click a side to choose it."""

    def __init__(self, app, x, y, w, h, var, command):
        self.cv, self.var, self.command = app.canvas, var, command
        self.x, self.w = x, w
        self.imgs = {k: ImageTk.PhotoImage(make_toggle_image(w, h, k)) for k in ("open", "download")}
        self.item = self.cv.create_image(x, y, anchor="nw", image=self.imgs[var.get()],
                                         tags=("ui", "tgl"))
        self.texts = {k: self.cv.create_text(x + w * f, y + h / 2, text=t, font=app.f_toggle,
                                             state="disabled")
                      for k, t, f in (("open", "View", .25), ("download", "Download", .75))}
        self._paint()
        self.cv.tag_bind(self.item, "<Enter>", lambda e: self.cv.config(cursor="hand2"))
        self.cv.tag_bind(self.item, "<Leave>", lambda e: self.cv.config(cursor=""))
        self.cv.tag_bind(self.item, "<Button-1>", self._click)

    def _paint(self):
        mode = self.var.get()
        self.cv.itemconfig(self.item, image=self.imgs[mode])
        for k, item in self.texts.items():
            self.cv.itemconfig(item, fill=TG_ACTIVE_TEXT if k == mode else TXT)

    def _click(self, e):
        mode = "open" if e.x < self.x + self.w / 2 else "download"
        if mode != self.var.get():
            self.var.set(mode)
            self._paint()
            self.command(mode)


class App(tk.Tk):

    def __init__(self, df):
        global SCALE
        super().__init__()
        self.df = df
        self.title("CA Final - Study Material Downloader")
        self.resizable(False, False)
        SCALE = max(1.0, self.winfo_fpixels("1i") / 96.0)

        self.frameless = FRAMELESS and sys.platform == "win32"
        # window grows if new attempts need an extra row of buttons
        extra_rows = max(0, -(-len(set(df["Attempt"]) | set(DISPLAY_ONLY_ATTEMPTS)) // SLICER_COLS) - 3)
        W, H = px(BASE_W), px(BASE_H + extra_rows * (SLICER_H + SLICER_GAP + 2))
        r = px(BASE_RADIUS) if self.frameless else 0
        self.W, self.H = W, H
        self._photos = []
        self._btn_cache = {}
        self._dragging = False
        self.pill_buttons = []
        self._downloading = False
        self._dl_result = None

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
        self.f_toggle = F("Segoe UI Semibold", 13)

        # ---------- geometry ----------
        SW = px(BASE_SIDEBAR_W)
        pad = px(22)
        inner_w = SW - 2 * pad
        card_x = SW + px(24)
        card_w = W - card_x - px(24)
        card_h, gap = px(94), px(12)

        cards = [
            ("Revision Test Papers", [("Open RTP", "RTP", "q")]),
            ("MTP Series I", [("Questions", "MTP1 Questions", "q"),
                              ("Answers", "MTP1 Answers", "a")]),
            ("MTP Series II", [("Questions", "MTP2 Questions", "q"),
                               ("Answers", "MTP2 Answers", "a")]),
            ("Previous Year Papers", [("Questions", "PYQ", "q"),
                                      ("Answers", "Suggested Answers", "a")]),
        ]
        rects = [(card_x, px(64) + i * (card_h + gap), card_w, card_h) for i in range(len(cards))]

        # ---------- background ----------
        self._bg = ImageTk.PhotoImage(make_background(W, H, r, SW, rects))
        cv.create_image(0, 0, anchor="nw", image=self._bg)

        # ---------- sidebar ----------
        y = px(50)
        y = self._lines(pad, y, "CA Final Study Material", self.f_title, inner_w,
                        px(27.5), WHITE)
        y = self._lines(pad, y + px(10), "Select Attempt --> Select Subject --> View/Download the PDF in one click.",
                        self.f_sub, inner_w, px(20), WHITE)
        y += px(10) + px(14)

        # May 2027 (and any other display-only attempt) is listed even without links
        attempts = sorted(set(unique_in_order(df["Attempt"])) | set(DISPLAY_ONLY_ATTEMPTS),
                          key=attempt_order, reverse=True)
        subjects = unique_in_order(df["Subject"])
        with_data = set(df["Attempt"])
        saved_attempt, saved_subject = load_selection()
        default_attempt = next(a for a in attempts if a in with_data)   # latest attempt that has links
        self.attempt_var = tk.StringVar(value=saved_attempt if saved_attempt in attempts else default_attempt)
        self.subject_var = tk.StringVar(value=saved_subject if saved_subject in subjects else subjects[0])

        # Attempt and subject selectors: 3D slicer buttons, matching CA Final BoS.
        attempt_items = [(f"{a.split()[0][:3]} {a[-2:]}", a)
                         for a in attempts]
        subject_items = [(f"{i}. {SUBJECT_SHORT.get(s, s)}", s)
                         for i, s in enumerate(subjects, 1)]

        y = self._spaced(pad, y, "ATTEMPT") + px(8)
        attempt_slicer = Slicer(self, pad, y, inner_w, attempt_items, self.attempt_var)
        y = self._spaced(pad, attempt_slicer.bottom + px(20), "SUBJECT") + px(8)
        subject_slicer = Slicer(self, pad, y, inner_w, subject_items, self.subject_var)
        self.slicers = [attempt_slicer, subject_slicer]

        # ---------- Open / Download toggle (unchanged) ----------
        self.mode_var = tk.StringVar(value="open")
        y = self._spaced(pad, subject_slicer.bottom + px(10), "MODE") + px(10)
        ToggleSwitch(self, pad, y, inner_w, px(38), self.mode_var, self.set_mode)
        self.status_id = cv.create_text(pad, y + px(38) + px(10), anchor="nw", text="",
                                        fill="#BFD0FF", font=self.f_count, state="disabled")


        # >>>>>>>>>>>>>>>>>  SIGNATURE <<<<<<<<<<<<<<<<<
        cv.create_text(pad, H - px(21), anchor="sw", text="©2026-27 Nikhil Paithankar",
                       fill=TXT, font=("Segoe UI", 9, "italic"), state="disabled")

        # >>>>>>>>>>>>>>>>>  SOURCE LINE (bottom centre of the white panel) <<<<<<<<<<<<<<<<<
        cv.create_text(SW + (W - SW) / 2, H - px(21), anchor="s",
                       text="Source: ICAI (icai.org / boslive.icai.org)",
                       fill=MUTED, font=("Segoe UI", 9, "italic"), state="disabled")

        # ---------- cards: title + 3D buttons + PDF counts ----------
        self.counts = df["Type"].value_counts()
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
                self.pill_buttons.append(
                    PillButton(self, int(round(bx)), by, int(round(bw)), px(BTN_H), label, kind,
                               lambda t=type_name: self.open_selected(t)))
                self.pill_buttons[-1].type_name = type_name
                cv.create_text(bx + bw / 2, by + px(BTN_H) + px(4) + px(9), anchor="n",
                               text=f"{self.counts.get(type_name, 0)} PDFs", fill=MUTED,
                               font=self.f_count, state="disabled")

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

        # remember the selection, and fade buttons that have no link for it
        self.available = set(zip(df["Type"], df["Attempt"], df["Subject"]))
        self.attempt_var.trace_add("write", self._on_selection)
        self.subject_var.trace_add("write", self._on_selection)
        self._on_selection()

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

    def button_photos(self, w, h, kind, faint=False):
        key = (w, h, kind, faint)
        if key not in self._btn_cache:
            self._btn_cache[key] = {s_: ImageTk.PhotoImage(make_button_image(w, h, kind, s_, faint))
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

    # ---------- Selection: save it + fade buttons with no link ----------
    def _on_selection(self, *_):
        attempt, subject = self.attempt_var.get(), self.subject_var.get()
        save_selection(attempt, subject)
        for b in self.pill_buttons:
            b.set_faint((b.type_name, attempt, subject) not in self.available)

    # ---------- Open the selected PDF ----------
    def open_selected(self, type_name):
        attempt, subject = self.attempt_var.get(), self.subject_var.get()
        match = self.df[(self.df["Type"] == type_name) &
                        (self.df["Attempt"] == attempt) &
                        (self.df["Subject"] == subject)]
        if match.empty:
            label = {"RTP": "RTP", "PYQ": "Question Paper",
                     "Suggested Answers": "Suggested Answer",
                     "MTP1 Questions": "MTP Series 1 Question Paper",
                     "MTP1 Answers": "MTP Series 1 Answer",
                     "MTP2 Questions": "MTP Series 2 Question Paper",
                     "MTP2 Answers": "MTP Series 2 Answer"}.get(type_name, type_name)
            messagebox.showinfo("Not available",
                                f"{label} is not available for\n{subject}\n({attempt}).")
            return
        if self.mode_var.get() == "download":
            self.download_pdf(match.iloc[0]["PDF Link"], attempt, subject, type_name)
            return
        try:
            open_in_chrome(match.iloc[0]["PDF Link"])
            # Chrome grabs the screen when it opens - bring this window back on top
            self.after(1200, self._bring_front)
            self.after(3000, self._bring_front)
        except Exception as e:
            messagebox.showerror("Error", f"Could not open the link:\n{e}")

    # ---------- Open / Download mode ----------
    def set_mode(self, mode):
        for b in self.pill_buttons:
            b.set_download(mode == "download")

    def download_pdf(self, url, attempt, subject, type_name):
        """Asks where to save the PDF, then downloads it in the background."""
        if self._downloading:
            return
        name = clean_name(f"{attempt} - {subject} - "
                          f"{DOWNLOAD_LABELS.get(type_name, type_name)}") + ".pdf"
        path = filedialog.asksaveasfilename(
            parent=self, title="Save PDF", defaultextension=".pdf", initialfile=name,
            initialdir=os.path.dirname(DOWNLOAD_DIR), filetypes=[("PDF files", "*.pdf")])
        if not path:
            return                                   # cancelled
        self._downloading = True
        self.canvas.itemconfig(self.status_id, text="Downloading\u2026")
        t = threading.Thread(target=self._download_worker, args=(url, path), daemon=True)
        t.start()
        self._poll_download(t)

    def _download_worker(self, url, path):
        try:
            save_pdf(url, path)
            self._dl_result = (path, None)
        except Exception as e:
            self._dl_result = (path, e)

    def _poll_download(self, t):
        if t.is_alive():
            self.after(150, self._poll_download, t)
            return
        path, error = self._dl_result
        self._downloading = False
        self.canvas.itemconfig(self.status_id, text="")
        if error is None:
            messagebox.showinfo("Download complete", f"Saved to:\n{path}")
        else:
            messagebox.showerror("Download failed", f"Could not download the PDF:\n{error}")


# ==================================================
# 9. RUN
# ==================================================

class StartupSplash:
    """Compact loading window styled to match the main app's blue sidebar."""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Loading ⌛")
        self.root.resizable(False, False)

        # Match the exact navy used by the main application's left sidebar.
        self.bg = SIDEBAR
        self.root.configure(bg=self.bg)

        width, height = 360, 190
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        self.root.geometry(
            f"{width}x{height}+{(sw - width) // 2}+{(sh - height) // 2}"
        )

        tk.Label(
            self.root,
            text="Loading ⌛",
            font=("Segoe UI", 15, "bold"),
            fg=WHITE,
            bg=self.bg,
        ).pack(pady=(19, 8))

        tk.Label(
            self.root,
            text="Please Wait... We are Collecting Data from ICAI",
            font=("Segoe UI", 9),
            fg="#E6EEFF",
            bg=self.bg,
            wraplength=320,
            justify="center",
        ).pack(pady=(0, 7), padx=16)

        self.timer_label = tk.Label(
            self.root,
            text="00:00",
            font=("Segoe UI", 20, "bold"),
            fg="#BFDBFE",
            bg=self.bg,
        )
        self.timer_label.pack(pady=(2, 0))

        self.started_at = time.monotonic()

    def update_timer(self):
        elapsed = int(time.monotonic() - self.started_at)
        minutes, seconds = divmod(elapsed, 60)
        self.timer_label.config(text=f"{minutes:02d}:{seconds:02d}")

    def close(self):
        self.root.destroy()


def launch_application():
    print("Fetching data from ICAI...")
    splash = StartupSplash()
    result = {}

    def fetch_data():
        try:
            result["data"] = build_dataframe()
        except Exception as exc:
            result["error"] = exc

    worker = threading.Thread(target=fetch_data, daemon=True)
    worker.start()

    def check_loading():
        splash.update_timer()
        if worker.is_alive():
            splash.root.after(200, check_loading)
            return

        splash.close()

        if "error" in result:
            messagebox.showerror(
                "Unable to load study material",
                f"An error occurred while fetching ICAI data:\n{result['error']}"
            )
            return

        df = result.get("data")
        if df is None or df.empty:
            print("No data found.")
            messagebox.showwarning(
                "No data found",
                "No study material could be loaded. Please check your internet connection and try again."
            )
            return

        print(df.to_string(index=False))
        print("\nTotal links:", len(df))
        print(df["Type"].value_counts().to_string())
        App(df).mainloop()

    splash.root.after(200, check_loading)
    splash.root.mainloop()


if __name__ == "__main__":
    launch_application()
