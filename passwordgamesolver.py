# -------- NEAL.FUN PASSWORD GAME SOLVER -------- #
# ----- RULE 1 TO 36 - WORKS 99% OF THE TIME ---- #
# ----------- A PROJECT BY WILDMONK ------------- #

"use strict"

import importlib.util
import json
import os
import re
import subprocess
import sys
import time
from collections import Counter
from datetime import date

REQUIRED_MODULES = [
    ("requests", "requests"),
    ("playwright", "playwright"),
]


def ensure_dependencies():
    """Check required Python packages (and Playwright Chromium) and install any missing ones."""
    missing = []
    for import_name, pip_name in REQUIRED_MODULES:
        if importlib.util.find_spec(import_name) is None:
            missing.append((import_name, pip_name))

    playwright_installed_now = False
    for import_name, pip_name in missing:
        print(f"[setup] Missing module '{import_name}'. Installing '{pip_name}'...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", pip_name])
        if pip_name == "playwright":
            playwright_installed_now = True

    if playwright_installed_now:
        print("[setup] Installing Playwright Chromium browser...")
        subprocess.check_call([sys.executable, "-m", "playwright", "install", "chromium"])
    elif importlib.util.find_spec("playwright") is not None:
        # Ensure Chromium browser binary exists on first run even if playwright pip package was preinstalled
        try:
            from playwright.sync_api import sync_playwright as _sp
            with _sp() as _p:
                if not os.path.exists(_p.chromium.executable_path):
                    print("[setup] Playwright Chromium browser missing. Installing...")
                    subprocess.check_call([sys.executable, "-m", "playwright", "install", "chromium"])
        except Exception:
            print("[setup] Checking/installing Playwright Chromium browser...")
            subprocess.check_call([sys.executable, "-m", "playwright", "install", "chromium"])


ensure_dependencies()

import requests
from playwright.sync_api import sync_playwright

URL = "https://neal.fun/password-game/"

# Exact periodic table order from neal.fun/password-game/
ELEMENTS = [
    (1, "H"), (2, "He"), (3, "Li"), (4, "Be"), (5, "B"), (6, "C"),
    (7, "N"), (8, "O"), (9, "F"), (10, "Ne"), (11, "Na"), (12, "Mg"),
    (13, "Al"), (14, "Si"), (15, "P"), (16, "S"), (17, "Cl"), (18, "Ar"),
    (19, "K"), (20, "Ca"), (21, "Sc"), (22, "Ti"), (23, "V"), (24, "Cr"),
    (25, "Mn"), (26, "Fe"), (27, "Co"), (28, "Ni"), (29, "Cu"), (30, "Zn"),
    (31, "Ga"), (32, "Ge"), (33, "As"), (34, "Se"), (35, "Br"), (36, "Kr"),
    (37, "Rb"), (38, "Sr"), (39, "Y"), (40, "Zr"), (41, "Nb"), (42, "Mo"),
    (43, "Tc"), (44, "Ru"), (45, "Rh"), (46, "Pd"), (47, "Ag"), (48, "Cd"),
    (49, "In"), (50, "Sn"), (51, "Sb"), (52, "Te"), (53, "I"), (54, "Xe"),
    (55, "Cs"), (56, "Ba"), (57, "La"), (58, "Ce"), (59, "Pr"), (60, "Nd"),
    (61, "Pm"), (62, "Sm"), (63, "Eu"), (64, "Gd"), (65, "Tb"), (66, "Dy"),
    (67, "Ho"), (68, "Er"), (69, "Tm"), (70, "Yb"), (71, "Lu"), (72, "Hf"),
    (73, "Ta"), (74, "W"), (75, "Re"), (76, "Os"), (77, "Ir"), (78, "Pt"),
    (79, "Au"), (80, "Hg"), (81, "Tl"), (82, "Pb"), (83, "Bi"), (84, "Po"),
    (85, "At"), (86, "Rn"), (87, "Fr"), (88, "Ra"), (89, "Ac"), (90, "Th"),
    (91, "Pa"), (92, "U"), (93, "Np"), (94, "Pu"), (95, "Am"), (96, "Cm"),
    (97, "Bk"), (98, "Cf"), (99, "Es"), (100, "Fm"), (101, "Md"), (102, "No"),
    (103, "Lr"), (104, "Rf"), (105, "Db"), (106, "Sg"), (107, "Bh"), (108, "Hs"),
    (109, "Mt"), (110, "Ds"), (111, "Rg"), (112, "Cn"), (113, "Nh"), (114, "Fl"),
    (115, "Mc"), (116, "Lv"), (117, "Ts"), (118, "Og"),
]
ELEMENTS_2 = [(n, s) for n, s in ELEMENTS if len(s) == 2]
ELEMENTS_1 = [(n, s) for n, s in ELEMENTS if len(s) == 1]

ROMAN_RE = re.compile(r"M{0,4}(?:CM|CD|D?C{0,3})(?:XC|XL|L?X{0,3})(?:IX|IV|V?I{0,3})")
ROMAN_LETTERS = set("IVXLCDM")
VOWELS = set("aeiouyAEIOUY")

# Genuine toolbar font sizes offered by the game (14 distinct sizes)
FONT_SIZES = [28, 25, 32, 16, 36, 12, 42, 9, 49, 4, 64, 1, 81, 0]

MOON_PHASES = ["🌑", "🌒", "🌓", "🌔", "🌕", "🌖", "🌗", "🌘"]
WEIGHTLIFTER = "\U0001f3cb\ufe0f\u200d\u2642\ufe0f"  # 🏋️‍♂️
EGG = "🥚"
CHICKEN = "🐔"
BUG = "🐛"
FIRE = "🔥"

MONTH_OPTIONS = [
    "may", "june", "july", "april", "march", "august",
    "january", "february", "september", "october", "november", "december",
]
SPONSOR_OPTIONS = ["shell", "pepsi", "starbucks"]
AFFIRMATION_OPTIONS = ["iamloved", "iamworthy", "iamenough"]
LEAP_YEAR_OPTIONS = ["2000", "400", "2024", "4", "0"]

CHESS_MOVES = [
    "Nf6+", "Qd5+", "Qb8+", "Qd8+", "Qxg6+", "Qxd7+",
    "Qxf8+", "Qd7+", "Qg6+", "Qxh6+", "Qg4+", "Rg1+",
    "Qxh5+", "Ne7", "Qc3+", "Qf5+", "Bf6+", "Qc8+",
    "Re8+", "Rc1+", "Bf4+", "Ne6+", "Qf8+", "Bf5+",
    "Qxc6+", "Qxb8+", "Qxd6+", "Rd8+", "Nd3+", "Rxb6+",
    "Qxf7+", "Qe7+", "Rg8+", "Be3+", "Nh4+", "Qxe6+",
    "Qf6+", "Nb5+", "Qxh7+", "Qxb7+", "Qg1+", "Bh6+",
    "Rxf6+", "h5+", "Nxd7+", "Rxh2+", "Bb5+", "Qh8+",
    "Bh5+", "Qh7+", "Ne5+", "Qxg7+", "Rh8+", "Qxe8+",
    "Rxe8+", "Kh6", "Be1+", "Rxg7+", "Rg7", "Bd6+",
    "Ng6+", "Qh3+", "Qg1+", "Rf6", "Re7+", "Qh6+",
    "Rf6+", "Qf7+", "Bb6+", "Rxg6+", "Rxh3+", "Rxh7+",
    "Nf5+", "Rxf7+", "Rf7+", "f5+", "Qxf2+", "Nf3",
    "Qe8+", "Rxf5+", "Qxh2+", "Rxf8+", "Bf2+", "Qxc3+",
    "Nd4+", "Nf4+", "Qg2+", "Qh2+", "Qh1+", "Nd5+",
    "Rc8+", "g5+", "Rh4+", "Bf7+", "Ne7+", "Nh8+",
    "Rxf1+", "Bxg6+", "Nxf7+", "Re5+", "Rf8+", "Rxe6+",
    "Nxb7+", "Qg8+", "Ra1+", "Bg6+", "Qh5+", "Qxa3+",
    "Rxd8+", "Ng3+", "Bxf3+", "Rh2+", "Bh6", "Qb5+",
    "Rh6", "Rxh6+", "Qe6+", "Rxa7+", "Rg2+", "g4+",
    "Qc6+", "Qc6", "f2+", "Ne2+", "Rh6+", "Ne4+",
    "Ng4", "Qg7+", "Be5+", "Re4+", "Nf7+", "Rf1+",
]

COUNTRIES = [
    "india", "united states", "united kingdom", "canada",
    "australia", "china", "japan", "france", "germany",
    "italy", "spain", "portugal", "brazil", "mexico",
    "russia", "pakistan", "bangladesh", "nepal", "bhutan",
    "sri lanka", "afghanistan", "iran", "iraq", "turkey",
    "saudi arabia", "united arab emirates", "egypt",
    "south africa", "nigeria", "kenya", "new zealand",
    "indonesia", "malaysia", "singapore", "thailand",
    "vietnam", "south korea", "sweden", "norway",
    "finland", "denmark", "switzerland", "austria",
    "belgium", "netherlands", "poland", "ukraine",
    "greece", "ireland", "argentina", "chile",
    "colombia", "peru", "cuba", "jamaica",
]


# --------------------------------------------------
# PURE RULE HELPERS (EXACT MATCH TO GAME LOGIC)
# --------------------------------------------------

def roman_value(token):
    vals = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
    total = 0
    for pair in ("CM", "CD"):
        if pair in token:
            total -= 200
    for pair in ("XC", "XL"):
        if pair in token:
            total -= 20
    for pair in ("IX", "IV"):
        if pair in token:
            total -= 2
    for ch in token:
        total += vals[ch]
    return total


def roman_tokens(text):
    return [m.group(0) for m in ROMAN_RE.finditer(text) if m.group(0)]


def roman_product(text):
    toks = roman_tokens(text)
    if not toks:
        return 0
    prod = 1
    for t in toks:
        prod *= roman_value(t)
    return prod


def roman_can_multiply_to_35(text):
    toks = roman_tokens(text)
    prod = 1
    for t in toks:
        v = roman_value(t)
        if v not in (1, 5, 7, 35):
            return False, prod
        prod *= v
        if prod > 35 or 35 % prod != 0:
            return False, prod
    return True, prod


def roman_filler_for(text):
    ok, prod = roman_can_multiply_to_35(text)
    if not ok:
        return None
    if prod == 1:
        # XXXV = 35 with atomic sum 23 (V only), vs V VII which costs 152!
        return "XXXV"
    if prod == 5:
        return "VII"
    if prod == 7:
        return "V"
    return ""


def atomic_sum(text):
    total = 0
    s = text
    for num, sym in ELEMENTS_2:
        count = s.count(sym)
        if count:
            total += num * count
            s = s.replace(sym, "")
    for num, sym in ELEMENTS_1:
        count = s.count(sym)
        if count:
            total += num * count
            s = s.replace(sym, "")
    return total


def has_two_letter_element(text):
    return any(sym in text for _, sym in ELEMENTS_2)


def digit_sum(text):
    return sum(int(ch) for ch in text if ch.isdigit())


def is_prime(n):
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def make_digits_for_sum(target, exact_len=None):
    if target < 0:
        return None
    if exact_len is None:
        if target == 0:
            return ""
        out = []
        while target > 0:
            d = min(9, target)
            out.append(str(d))
            target -= d
        return "".join(out)

    # Construct exactly `exact_len` digits summing to `target`
    if exact_len < 0 or target > 9 * exact_len:
        return None
    if exact_len == 0:
        return "" if target == 0 else None
    out = []
    rem = target
    for _ in range(exact_len):
        d = min(9, rem)
        out.append(str(d))
        rem -= d
    return "".join(out)


def find_elements_for_sum(target, forbidden_upper, need_two_letter=False, max_elems=6):
    """Find space-separated safe periodic element symbols summing to `target`."""
    if target < 0:
        return None
    if target == 0:
        return "" if not need_two_letter else None

    safe_2 = [
        (n, s) for n, s in ELEMENTS_2
        if n <= target
        and not any(ch in ROMAN_LETTERS for ch in s)
        and not any(ch.upper() in forbidden_upper for ch in s)
    ]
    safe_1 = [
        (n, s) for n, s in ELEMENTS_1
        if n <= target
        and not any(ch in ROMAN_LETTERS for ch in s)
        and not any(ch.upper() in forbidden_upper for ch in s)
    ]
    pool = sorted(safe_2 + safe_1, key=lambda x: (-x[0], -len(x[1])))

    def solve_exact(rem, items):
        # DP for minimum number of elements summing to rem
        dp = [None] * (rem + 1)
        dp[0] = []
        for num, sym in items:
            for val in range(num, rem + 1):
                prev = dp[val - num]
                if prev is not None and len(prev) + 1 <= max_elems:
                    cand = prev + [sym]
                    if dp[val] is None or len(cand) < len(dp[val]):
                        dp[val] = cand
        return dp[rem]

    if need_two_letter:
        for num, sym in safe_2:
            rest = solve_exact(target - num, pool)
            if rest is not None and len(rest) + 1 <= max_elems:
                return " ".join([sym] + rest)
        return None

    res = solve_exact(target, pool)
    return " ".join(res) if res is not None else None


def find_roman_indices(text):
    """Return set of character indices matching the game's Roman numeral regex."""
    indices = set()
    for m in ROMAN_RE.finditer(text):
        tok = m.group(0)
        if tok:
            for i in range(m.start(), m.end()):
                indices.add(i)
    return indices


def split_clusters(text):
    """Keep multi-codepoint emoji clusters (like 🏋️‍♂️) intact as single tokens."""
    clusters = []
    i = 0
    n = len(text)
    while i < n:
        if text.startswith(WEIGHTLIFTER, i):
            clusters.append(WEIGHTLIFTER)
            i += len(WEIGHTLIFTER)
        else:
            clusters.append(text[i])
            i += 1
    return clusters


def build_tiptap_doc(ascii_text, emoji_tail):
    """
    Build a ProseMirror/TipTap JSON document satisfying:
      - Rule 19: All vowels (a,e,i,o,u,y case-insensitive) bold; consonants NOT bold.
      - Rule 26: Twice as many italic chars as bold (all chars italic).
      - Rule 27: >= 30% in Wingdings font (all non-Roman chars in Wingdings).
      - Rule 29: All Roman numerals in Times New Roman.
      - Rule 30: Every digit d has font size d*d px.
      - Rule 31: Every instance of the same letter (case-insensitive) has a different font size.
    Putting all ASCII text before all emojis guarantees Python indices == UTF-16 offsets.
    """
    roman_idx = find_roman_indices(ascii_text)
    used_letter_sizes = {}
    content = []

    def make_node(txt, bold, italic, font_family, font_size):
        marks = []
        if bold:
            marks.append({"type": "bold"})
        if italic:
            marks.append({"type": "italic"})
        marks.append({
            "type": "textStyle",
            "attrs": {
                "fontFamily": font_family,
                "fontSize": f"{font_size}px",
            },
        })
        return {"type": "text", "text": txt, "marks": marks}

    for idx, ch in enumerate(ascii_text):
        is_bold = ch in VOWELS
        is_italic = True
        font_family = "Times New Roman" if idx in roman_idx else "Wingdings"

        if ch.isdigit():
            d = int(ch)
            font_size = d * d
        elif ch.isascii() and ch.isalpha():
            key = ch.lower()
            used = used_letter_sizes.setdefault(key, set())
            chosen = next((sz for sz in FONT_SIZES if sz not in used), None)
            if chosen is None:
                raise ValueError(f"Letter '{key}' appeared more than {len(FONT_SIZES)} times!")
            used.add(chosen)
            font_size = chosen
        else:
            font_size = 28

        content.append(make_node(ch, is_bold, is_italic, font_family, font_size))

    for cluster in split_clusters(emoji_tail):
        content.append(make_node(cluster, False, True, "Wingdings", 28))

    return {
        "type": "doc",
        "content": [
            {
                "type": "paragraph",
                "content": content,
            }
        ],
    }


def build_solution(
    captcha,
    wordle,
    country,
    moon,
    chess="",
    youtube_id="",
    hex_color="",
    sacrificed=None,
    hatched=False,
    include_strength=False,
    include_affirmation=False,
    include_bugs=False,
    bug_count=5,
    include_length=False,
    require_prime=False,
    time_str="",
):
    """
    Jointly construct ASCII text, emoji tail, TipTap doc, and chosen sacrifice letters
    that simultaneously satisfy all active constraints (Rules 1-36).
    """
    sac_fixed = [ch.upper() for ch in (sacrificed or [])]
    youtube_part = f"youtu.be/{youtube_id}" if youtube_id else ""
    hex_part = hex_color.lower() if hex_color else ""
    chess_part = chess or ""
    time_part = time_str or ""

    fixed_parts = [captcha, wordle, country.lower(), chess_part, youtube_part, hex_part, time_part]
    fixed_joined = " ".join(p for p in fixed_parts if p)

    # Check Roman numerals inside fixed parts first
    roman_fix = roman_filler_for(fixed_joined)
    if roman_fix is None:
        return None

    # Check digit budget inside fixed parts
    fixed_dsum = digit_sum(fixed_joined)
    if fixed_dsum > 25:
        return None

    # Candidate combos for variable word choices (month, sponsor, affirmation)
    aff_list = AFFIRMATION_OPTIONS if include_affirmation else [""]
    fixed_letters = {ch.upper() for ch in fixed_joined if ch.isascii() and ch.isalpha()}
    fixed_letters |= {ch.upper() for ch in roman_fix if ch.isascii() and ch.isalpha()}

    # If letters were already sacrificed, they cannot appear in fixed parts
    if any(ch in fixed_letters for ch in sac_fixed):
        return None

    # Order preference: pick shortest words that minimize repeated letters and leave >=2 letters free
    for month in MONTH_OPTIONS:
        if any(ch.upper() in sac_fixed for ch in month):
            continue
        for sponsor in SPONSOR_OPTIONS:
            if any(ch.upper() in sac_fixed for ch in sponsor):
                continue
            for aff in aff_list:
                if any(ch.upper() in sac_fixed for ch in aff):
                    continue

                base_tokens = [
                    month,
                    sponsor,
                    roman_fix,
                    captcha,
                    wordle,
                    country.lower(),
                    chess_part,
                    aff,
                    youtube_part,
                    hex_part,
                    time_part,
                ]
                base_no_elem = " ".join(t for t in base_tokens if t)

                # Sanity check Roman numerals
                if roman_product(base_no_elem) != 35:
                    continue

                # Determine available sacrifice letters
                used_upper = {ch.upper() for ch in base_no_elem if ch.isascii() and ch.isalpha()}
                if sac_fixed:
                    chosen_sac = sac_fixed
                    if any(ch in used_upper for ch in chosen_sac):
                        continue
                else:
                    # Prefer rare letters that aren't useful in elements
                    preferred_order = list("ZQJXKWGFDBNPYHVMLCRSTAEIOU")
                    avail = [ch for ch in preferred_order if ch not in used_upper]
                    if len(avail) < 2:
                        continue
                    chosen_sac = avail[:2]

                forbidden = set(chosen_sac)

                # Pick leap year fitting digit budget
                for leap in LEAP_YEAR_OPTIONS:
                    leap_dsum = digit_sum(leap)
                    rem_digits = 25 - fixed_dsum - leap_dsum
                    if rem_digits < 0:
                        continue
                    # Atomic number sum calculation (Rule 12 & 18)
                    cur_atomic = atomic_sum(base_no_elem)
                    need_atomic = 200 - cur_atomic
                    if need_atomic < 0:
                        continue
                    need_two = not has_two_letter_element(base_no_elem)
                    elem_part = find_elements_for_sum(
                        need_atomic, forbidden, need_two_letter=need_two
                    )
                    if elem_part is None:
                        continue

                    # Emoji tail (kept after ASCII so UTF-16 positions match Python indices)
                    paul = CHICKEN if hatched else EGG
                    tail_parts = [moon or "", paul]
                    if include_bugs:
                        tail_parts.append(BUG * max(1, min(8, bug_count)))
                    if include_strength:
                        tail_parts.append(WEIGHTLIFTER * 3)
                    emoji_tail = "".join(tail_parts)
                    tail_len = len(split_clusters(emoji_tail))

                    if not include_length:
                        digits_part = make_digits_for_sum(rem_digits)
                        length_part = ""
                        if digits_part is None:
                            continue
                        candidates_dl = [(digits_part, length_part)]
                    else:
                        # Fixed-point solve for Rule 32 (& Rule 33 prime length if requested)
                        base_parts = [
                            "!",
                            leap,
                            month,
                            sponsor,
                            roman_fix,
                            captcha,
                            wordle,
                            country.lower(),
                            chess_part,
                            elem_part,
                            aff,
                            youtube_part,
                            hex_part,
                            time_part,
                        ]
                        base_ascii = " ".join(p for p in base_parts if p)
                        base_total = len(base_ascii) + tail_len
                        candidates_dl = []
                        # Try lengths L around base_total + len(str(L)) + digit filler
                        for target_len in range(base_total + 3, base_total + 45):
                            if require_prime and not is_prime(target_len):
                                continue
                            len_str = str(target_len)
                            len_dsum = digit_sum(len_str)
                            rem_for_filler = rem_digits - len_dsum
                            if rem_for_filler < 0:
                                continue
                            # Account for the separating space before len_str and (if non-empty) digits_part
                            k_with_space = target_len - (base_total + len(len_str) + 2)
                            if k_with_space >= 1:
                                d_part = make_digits_for_sum(rem_for_filler, exact_len=k_with_space)
                                if d_part is not None:
                                    candidates_dl.append((d_part, len_str))
                            elif rem_for_filler == 0 and target_len == base_total + len(len_str) + 1:
                                candidates_dl.append(("", len_str))
                        if not candidates_dl:
                            continue

                    for digits_part, length_part in candidates_dl:
                        ascii_parts = [
                            "!",
                            digits_part,
                            length_part,
                            leap,
                            month,
                            sponsor,
                            roman_fix,
                            captcha,
                            wordle,
                            country.lower(),
                            chess_part,
                            elem_part,
                            aff,
                            youtube_part,
                            hex_part,
                            time_part,
                        ]
                        ascii_text = " ".join(p for p in ascii_parts if p)

                        # Final exact verification of all pure-text rules
                        if include_length:
                            actual_len = len(ascii_text) + tail_len
                            if str(actual_len) not in ascii_text:
                                continue
                            if require_prime and not is_prime(actual_len):
                                continue
                        if digit_sum(ascii_text) != 25:
                            continue
                        if roman_product(ascii_text) != 35:
                            continue
                        if atomic_sum(ascii_text) != 200:
                            continue
                        if not has_two_letter_element(ascii_text):
                            continue
                        final_upper = {ch.upper() for ch in ascii_text if ch.isascii() and ch.isalpha()}
                        if any(ch in final_upper for ch in chosen_sac):
                            continue
                        # Ensure every letter fits inside the 14 toolbar font sizes
                        letter_counts = Counter(
                            ch.lower() for ch in ascii_text if ch.isascii() and ch.isalpha()
                        )
                        if letter_counts and max(letter_counts.values()) > len(FONT_SIZES):
                            continue

                        # Check bold/italic ratio (Rule 26: italic >= 2 * bold)
                        vowel_count = sum(1 for ch in ascii_text if ch in VOWELS)
                        total_clusters = len(ascii_text) + tail_len
                        if total_clusters < 2 * vowel_count:
                            continue

                        doc = build_tiptap_doc(ascii_text, emoji_tail)
                        return {
                            "ascii_text": ascii_text,
                            "emoji_tail": emoji_tail,
                            "password": ascii_text + emoji_tail,
                            "password_length": total_clusters,
                            "doc": doc,
                            "sacrifice": chosen_sac,
                            "month": month,
                            "sponsor": sponsor,
                            "affirmation": aff,
                            "leap_year": leap,
                            "elements": elem_part,
                            "digits": digits_part,
                            "length_token": length_part,
                        }

    return None


# --------------------------------------------------
# DOM RULE DETECTION (FIXED!)
# --------------------------------------------------

def get_all_rule_statuses(page):
    """
    Return dict {rule_number: bool_is_valid} by reading div.rule elements from the DOM.
    Matches the explicit 'Rule N' header inside .rule-top (since failing rules reorder to top).
    """
    raw = page.evaluate("""() => {
        const result = {};
        const rules = document.querySelectorAll("div.rule");
        for (const rule of rules) {
            const top = rule.querySelector(".rule-top");
            if (!top) continue;
            const m = top.innerText.match(/Rule\\s+(\\d+)/i);
            if (!m) continue;
            const num = parseInt(m[1], 10);
            const hasErrorClass = rule.classList.contains("rule-error");
            const hasCheckmark = !!rule.querySelector('img.rule-icon[src*="checkmark.svg"]');
            const hasErrorIcon = !!rule.querySelector('img.rule-icon[src*="error.svg"]');
            result[num] = !hasErrorClass && hasCheckmark && !hasErrorIcon;
        }
        return result;
    }""")
    return {int(k): bool(v) for k, v in raw.items()}


def rule_valid(page, number):
    statuses = get_all_rule_statuses(page)
    return bool(statuses.get(number, False))


def rule_visible(page, number):
    statuses = get_all_rule_statuses(page)
    return number in statuses


def wait_for_rule(page, number, timeout=4.0, poll_ms=100):
    deadline = time.time() + timeout
    while time.time() < deadline:
        if rule_valid(page, number):
            return True
        page.wait_for_timeout(poll_ms)
    return False


def wait_for_rule_visible(page, number, timeout=4.0, poll_ms=100):
    deadline = time.time() + timeout
    while time.time() < deadline:
        if rule_visible(page, number):
            return True
        page.wait_for_timeout(poll_ms)
    return False


def get_game_state(page):
    """Read live session clues & flags from the Password Game Vue instance."""
    return page.evaluate("""() => {
        function findVM() {
            const visited = new Set();
            function search(c, d = 0) {
                if (!c || visited.has(c) || d > 25) return null;
                visited.add(c);
                if (c.$data && c.$data.rules && c.$data.currCaptcha !== undefined) return c;
                for (const ch of (c.$children || [])) {
                    const r = search(ch, d + 1);
                    if (r) return r;
                }
                return null;
            }
            for (const el of document.querySelectorAll("*")) {
                if (el.__vue__) {
                    const r = search(el.__vue__);
                    if (r) return r;
                }
            }
            return null;
        }
        const vm = findVM();
        if (!vm) return null;
        return {
            currCaptcha: vm.currCaptcha || "",
            wordleAnswer: vm.wordleAnswer || "",
            tomorrowWordleAnswer: vm.tomorrowWordleAnswer || "",
            currPlace: vm.currPlace ? vm.currPlace.title : "",
            randomColor: vm.randomColor || "",
            randomYoutubeDuration: vm.randomYoutubeDuration || 0,
            currYoutubeDuration: vm.currYoutubeDuration || 0,
            currYoutubeId: vm.currYoutubeId || "",
            sacrificedLetters: vm.sacraficedLetters || [],
            fireStarted: !!vm.fireStarted,
            eggPlaced: !!vm.eggPlaced,
            paulHatched: !!vm.paulHatched,
            paulEating: !!vm.paulEating,
            paulDied: !!vm.paulDied,
            isComplete: !!vm.isComplete,
            passwordsMatch: !!vm.passwordsMatch,
            password: vm.password || "",
            ruleReached: vm.ruleReached || 0,
        };
    }""")


def get_browser_time_str(page):
    """Exact time string format checked by Rule 35 (12-hour H:MM without leading zero)."""
    return page.evaluate(
        '() => (new Date()).toLocaleString("en-US", {hour: "numeric", minute: "numeric", hour12: true}).split(" ")[0]'
    )


def complete_final_rule(page, final_doc):
    """
    Solve Rule 36 ("Is this your final password?"):
      1. Click the 'Yes' button inside Rule 36 (or call setComplete() if button not matched).
      2. Re-enter the exact rich-text TipTap document to match every char and formatting mark.
    """
    print("\n========== RULE 36: FINAL CONFIRMATION ==========")
    clicked = page.evaluate("""() => {
        const rules = [...document.querySelectorAll("div.rule")];
        const rule = rules.find(r => {
            const top = r.querySelector(".rule-top");
            return top && /Rule\\s+36\\b/i.test(top.innerText);
        });
        if (rule) {
            const btns = [...rule.querySelectorAll("button")];
            const yesBtn = btns.find(b => /^\\s*yes\\s*$/i.test(b.innerText || ""));
            if (yesBtn) {
                yesBtn.click();
                return true;
            }
        }
        // Fallback: any visible Yes button in final-rule UI
        const allBtns = [...document.querySelectorAll("button")];
        const fallbackYes = allBtns.find(b => /^\\s*yes\\s*$/i.test(b.innerText || ""));
        if (fallbackYes) {
            fallbackYes.click();
            return true;
        }
        return false;
    }""")
    if not clicked:
        page.evaluate("""() => {
            const visited = new Set();
            function findVM(c, d = 0) {
                if (!c || visited.has(c) || d > 25) return null;
                visited.add(c);
                if (typeof c.setComplete === "function") return c;
                for (const chld of (c.$children || [])) {
                    const r = findVM(chld, d + 1);
                    if (r) return r;
                }
                return null;
            }
            for (const el of document.querySelectorAll("*")) {
                if (el.__vue__) {
                    const vm = findVM(el.__vue__);
                    if (vm) {
                        vm.setComplete();
                        return true;
                    }
                }
            }
            return false;
        }""")
    print("Clicked 'Yes' button:", clicked)
    page.wait_for_timeout(500)

    # Re-enter the exact same rich-text password document
    set_editor_content(page, final_doc, wait_ms=600)
    st = get_game_state(page)
    matched = bool(st and st.get("passwordsMatch"))
    print("Re-typed password matched:", matched)
    return matched


def set_editor_content(page, text_or_doc, wait_ms=120):
    """
    Set TipTap/ProseMirror content with either plain string or structured JSON doc
    (preserving bold, italic, fontFamily, fontSize marks) and trigger game validation.
    """
    ok = page.evaluate("""(payload) => {
        const visited = new Set();
        function findVM(c, d = 0) {
            if (!c || visited.has(c) || d > 25) return null;
            visited.add(c);
            if (c.$data && c.$data.editor && c.$data.rules) return c;
            for (const ch of (c.$children || [])) {
                const r = findVM(ch, d + 1);
                if (r) return r;
            }
            return null;
        }
        let vm = null;
        for (const el of document.querySelectorAll("*")) {
            if (el.__vue__) {
                vm = findVM(el.__vue__);
                if (vm) break;
            }
        }
        if (!vm || !vm.editor) return false;
        vm.editor.commands.setContent(payload, true);
        if (typeof vm.checkPassword === "function") vm.checkPassword();
        return true;
    }""", text_or_doc)
    if not ok:
        raise RuntimeError("Could not access TipTap editor instance.")
    if wait_ms:
        page.wait_for_timeout(wait_ms)


def apply_solution(page, sol, wait_ms=250):
    set_editor_content(page, sol["doc"], wait_ms=wait_ms)


# --------------------------------------------------
# RULE 10: CAPTCHA & RULE 28: COLOR REFRESH
# --------------------------------------------------

def get_clean_captcha(page, max_tries=120):
    for _ in range(max_tries):
        state = get_game_state(page)
        captcha = state.get("currCaptcha", "") if state else ""
        if captcha and not any(ch.isdigit() for ch in captcha):
            ok, _ = roman_can_multiply_to_35(captcha)
            if ok:
                return captcha
        refreshed = page.evaluate("""() => {
            const visited = new Set();
            function search(c, d = 0) {
                if (!c || visited.has(c) || d > 25) return false;
                visited.add(c);
                if (typeof c.refreshCaptcha === "function") {
                    c.refreshCaptcha();
                    return true;
                }
                for (const ch of (c.$children || [])) {
                    if (search(ch, d + 1)) return true;
                }
                return false;
            }
            for (const el of document.querySelectorAll("*")) {
                if (el.__vue__ && search(el.__vue__)) return true;
            }
            return false;
        }""")
        if not refreshed:
            btn = page.locator(".captcha-refresh")
            if btn.count():
                btn.first.click()
            else:
                raise RuntimeError("CAPTCHA refresh control not found.")
        page.wait_for_timeout(150)
    raise RuntimeError("Could not obtain a clean CAPTCHA (no digits, valid Roman numerals).")


def refresh_color_if_needed(page, max_digit_sum=10, max_tries=50):
    for _ in range(max_tries):
        state = get_game_state(page)
        color = state.get("randomColor", "") if state else ""
        if color and digit_sum(color) <= max_digit_sum:
            return color.lower()
        page.evaluate("""() => {
            const visited = new Set();
            function search(c, d = 0) {
                if (!c || visited.has(c) || d > 25) return false;
                visited.add(c);
                if (typeof c.refreshColor === "function") {
                    c.refreshColor();
                    return true;
                }
                for (const ch of (c.$children || [])) {
                    if (search(ch, d + 1)) return true;
                }
                return false;
            }
            for (const el of document.querySelectorAll("*")) {
                if (el.__vue__ && search(el.__vue__)) return true;
            }
            return false;
        }""")
        page.wait_for_timeout(100)
    return get_game_state(page).get("randomColor", "").lower()


# --------------------------------------------------
# RULE 11: WORDLE
# --------------------------------------------------

def capture_wordle(responses, page):
    for response in responses:
        if response["status"] != 200:
            continue
        try:
            answer = json.loads(response["body"]).get("answer")
            if isinstance(answer, str) and len(answer) == 5:
                return answer.lower()
        except Exception:
            pass
    state = get_game_state(page)
    if state and state.get("wordleAnswer"):
        return state["wordleAnswer"].lower()
    return None


# --------------------------------------------------
# RULE 13: MOON PHASE
# --------------------------------------------------

def solve_moon(page, captcha, wordle):
    print("\n========== RULE 13: MOON ==========")
    for moon in MOON_PHASES:
        set_editor_content(page, f"!5552 2024 may shell V VII {captcha} {wordle} Fe {moon}", wait_ms=100)
        if rule_valid(page, 13):
            print("Rule 13 accepted:", moon)
            return moon
        print("Rejected:", moon)
    return None


# --------------------------------------------------
# RULE 14: COUNTRY (FIXED DOM CHECK + FALLBACK)
# --------------------------------------------------

def read_wrong_countries(page):
    return page.evaluate("""(countries) => {
        const rules = [...document.querySelectorAll("div.rule")];
        const rule = rules.find(r => {
            const top = r.querySelector(".rule-top");
            return top && /Rule\\s+14\\b/i.test(top.innerText);
        });
        if (!rule) return [];

        const wrong = [];
        for (const country of countries) {
            for (const node of rule.querySelectorAll("*")) {
                if (node.children.length !== 0) continue;
                if ((node.textContent || "").trim().toLowerCase() !== country) continue;

                let parent = node.parentElement;
                let depth = 0;
                while (parent && parent !== rule && depth < 6) {
                    if (parent.querySelector('img.rule-icon[src*="error.svg"]')) {
                        wrong.push(country);
                        break;
                    }
                    parent = parent.parentElement;
                    depth++;
                }
            }
        }
        return [...new Set(wrong)];
    }""", COUNTRIES)


def solve_country(page, captcha, wordle, moon):
    print("\n========== RULE 14: COUNTRY ==========")
    state = get_game_state(page)
    if state and state.get("currPlace"):
        candidate = state["currPlace"]
        set_editor_content(
            page,
            f"!5552 2024 may shell V VII {captcha} {wordle} Fe {candidate.lower()} {moon}",
            wait_ms=150,
        )
        if rule_valid(page, 14):
            print("Rule 14 accepted:", candidate)
            return candidate

    # Fallback: elimination using DOM error icons on Rule 14
    remaining = COUNTRIES.copy()
    for attempt in range(1, len(COUNTRIES) + 1):
        joined = " ".join(remaining)
        set_editor_content(
            page,
            f"!5552 2024 may shell V VII {captcha} {wordle} Fe {joined} {moon}",
            wait_ms=200,
        )
        if rule_valid(page, 14):
            print("Rule 14 accepted (elimination):", remaining)
            return remaining[0] if len(remaining) == 1 else joined
        wrong = read_wrong_countries(page)
        if not wrong:
            break
        remaining = [c for c in remaining if c not in wrong]
        print(f"Attempt {attempt}: removed {len(wrong)}, remaining {len(remaining)}")
    return None


# --------------------------------------------------
# RULE 16: CHESS
# --------------------------------------------------

def solve_chess(page, captcha, wordle, moon, country):
    print("\n========== RULE 16: CHESS ==========")
    base = f"!5552 2024 may shell V VII {captcha} {wordle} Fe {country.lower()}"
    for index, move in enumerate(CHESS_MOVES, 1):
        set_editor_content(page, f"{base} {move} {moon}", wait_ms=60)
        if rule_valid(page, 16):
            print(f"Rule 16 accepted ({index}/{len(CHESS_MOVES)}):", move)
            return move
        if index % 25 == 0:
            print(f"Tested {index}/{len(CHESS_MOVES)} moves...")
    return None


# --------------------------------------------------
# RULE 24: YOUTUBE VIDEO SEARCH
# --------------------------------------------------

def find_youtube_candidates(target_seconds, max_digit_sum=18, max_atomic_sum=150, forbidden_upper=None):
    """Search YouTube for videos with duration within ±1s of target_seconds."""
    forbidden_upper = forbidden_upper or set()
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "en-US,en;q=0.9",
    }
    queries = []
    for d in (target_seconds, target_seconds - 1, target_seconds + 1):
        m, s = divmod(d, 60)
        queries.extend([
            f'"{m}:{s:02d}"',
            f"{m} minute {s} second",
            f"{m} minutes {s} seconds",
            f"{m}:{s:02d} silence",
            f"{m}:{s:02d} black screen",
            f'"{m}m{s}s"',
            f"{m} min {s} sec",
            f'"{m}:{s:02d}" timer',
            f'"{m}:{s:02d}" audio',
        ])

    found = {}

    def walk(obj):
        if isinstance(obj, dict):
            if "videoRenderer" in obj:
                vr = obj["videoRenderer"]
                vid = vr.get("videoId")
                lt = vr.get("lengthText", {}).get("simpleText", "")
                if vid and lt and ":" in lt:
                    parts = lt.split(":")
                    if all(p.isdigit() for p in parts):
                        if len(parts) == 2:
                            dur = int(parts[0]) * 60 + int(parts[1])
                        elif len(parts) == 3:
                            dur = int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
                        else:
                            dur = -1
                        if abs(dur - target_seconds) <= 1:
                            found[vid] = dur
            for v in obj.values():
                walk(v)
        elif isinstance(obj, list):
            for item in obj:
                walk(item)

    def good_candidates():
        out = []
        for vid, dur in found.items():
            ok, prod = roman_can_multiply_to_35(vid)
            dsum = digit_sum(vid)
            asum = atomic_sum(vid)
            # Include Roman filler cost when checking atomic budget
            rfill = roman_filler_for(vid) or ""
            total_asum = atomic_sum(vid + " " + rfill)
            has_forb = any(ch.upper() in forbidden_upper for ch in vid if ch.isascii() and ch.isalpha())
            if ok and dsum <= max_digit_sum and total_asum <= max_atomic_sum and not has_forb:
                # Prioritize low digit sum (critical for Rules 5 + 32 + 33 + 35), then exact duration, low atomic sum
                out.append((dsum, abs(dur - target_seconds), prod != 1, total_asum, vid, dur))
        out.sort()
        return [(vid, dur) for _, _, _, _, vid, dur in out]

    for q in queries:
        try:
            r = requests.get(
                "https://www.youtube.com/results",
                params={"search_query": q},
                headers=headers,
                timeout=12,
            )
            m_data = re.search(r"var ytInitialData = ({.*?});</script>", r.text)
            if not m_data:
                continue
            walk(json.loads(m_data.group(1)))
            if len(good_candidates()) >= 8:
                break
        except Exception:
            continue

    return good_candidates()


# --------------------------------------------------
# RULE 25: SACRIFICE 2 LETTERS
# --------------------------------------------------

def perform_sacrifice(page, letters):
    """Select and sacrifice the 2 chosen letters in Rule 25 UI (with VM fallback)."""
    print("Sacrificing letters:", letters)
    for letter in letters:
        # Click the actual letter tile inside Rule 25 if present
        clicked = page.evaluate("""(ch) => {
            const rules = [...document.querySelectorAll("div.rule")];
            const rule = rules.find(r => {
                const top = r.querySelector(".rule-top");
                return top && /Rule\\s+25\\b/i.test(top.innerText);
            });
            if (!rule) return false;
            const btns = [...rule.querySelectorAll("button, .sacrafice-btn, .letter")];
            const target = btns.find(b => (b.innerText || "").trim().toUpperCase() === ch);
            if (target) {
                target.click();
                return true;
            }
            return false;
        }""", letter)
        if not clicked:
            # Fallback to component method
            page.evaluate("""(ch) => {
                const visited = new Set();
                function findVM(c, d = 0) {
                    if (!c || visited.has(c) || d > 25) return null;
                    visited.add(c);
                    if (typeof c.sacrafice === "function") return c;
                    for (const chld of (c.$children || [])) {
                        const r = findVM(chld, d + 1);
                        if (r) return r;
                    }
                    return null;
                }
                for (const el of document.querySelectorAll("*")) {
                    if (el.__vue__) {
                        const vm = findVM(el.__vue__);
                        if (vm) {
                            vm.sacrafice(ch);
                            return true;
                        }
                    }
                }
                return false;
            }""", letter)
        page.wait_for_timeout(100)

    # Click confirm/sacrifice button if shown
    page.evaluate("""() => {
        const rules = [...document.querySelectorAll("div.rule")];
        const rule = rules.find(r => {
            const top = r.querySelector(".rule-top");
            return top && /Rule\\s+25\\b/i.test(top.innerText);
        });
        if (!rule) return false;
        const btns = [...rule.querySelectorAll("button")];
        const confirm = btns.find(b => /sacrafice|sacrifice/i.test(b.innerText || ""));
        if (confirm) {
            confirm.click();
            return true;
        }
        return false;
    }""")
    page.wait_for_timeout(250)


# --------------------------------------------------
# STATUS REPORTING
# --------------------------------------------------

def print_rule_report(page, max_rule=32):
    statuses = get_all_rule_statuses(page)
    passed = [n for n in range(1, max_rule + 1) if statuses.get(n) is True]
    failed = [n for n in range(1, max_rule + 1) if statuses.get(n) is False]
    missing = [n for n in range(1, max_rule + 1) if n not in statuses]
    print(f"\n========== RULES 1-{max_rule} STATUS ==========")
    print(f"Passed ({len(passed)}/{max_rule}): {passed}")
    if failed:
        print(f"Failed ({len(failed)}): {failed}")
    if missing:
        print(f"Not yet revealed ({len(missing)}): {missing}")
    return len(passed) == max_rule


# --------------------------------------------------
# SOLVER & TERMINAL UI
# --------------------------------------------------

ABOUT_TEXT = """
===========================================================
----------------NEAL.FUN PASSWORD GAME SOLVER--------------
===========================================================
----- MADE BY WILDMONK, 31 DECEMBER 2026 - FIRST COPY -----
-----------------------DOCUMENTATION-----------------------
___________________________________________________________

How does this work?.....
- Launches Chromium via Playwright and opens https://neal.fun/password-game/.
- Detects every rule's live pass/fail state directly from the page DOM (Rule 1 to Rule 36).
- Solves dynamic clues: CAPTCHA (Rule 10), Wordle (Rule 11), Moon phase (Rule 13),
  Country (Rule 14), Chess move (Rule 16), YouTube duration video (Rule 24),
  and hex color (Rule 28).
- Jointly balances Rules 5 (digit sum = 25), 9 (Roman numerals multiply to 35),
  15 (leap year), 18 (atomic numbers = 200), 25 (sacrificed letters),
  32 (password length), 33 (prime length), and 35 (current time).
- Applies TipTap rich-text marks for Rules 19, 26, 27, 29, 30, and 31.
- Keeps Paul safe and fed (Rules 17 & 23) and extinguishes fire (Rule 20).
- Clicks 'Yes' on Rule 36 and re-enters the exact formatted password.

If it doesn't works or gets crash (may occur 1% of the time), run the program
again after closing it.

More details....
- Required modules (requests, playwright, and Chromium) are checked and
  automatically installed on startup if missing.
- Type 'help' to view all available commands.
- Use 'run' to leave the browser open after completion, or 'run -c [seconds]'
  to close the browser automatically after a short wait (default: 10s).
"""

HELP_TEXT = """
Valid commands:
  help               Show this list of valid commands
  run                Run the Password Game solver (keeps browser open)
  run -c [seconds]   Run the solver and close the browser after waiting (default: 10s)
  about              Show program info and documentation
  clear              Clear the terminal screen
  exit / quit        Exit the solver terminal
"""


def solve_game(close_after=False, close_delay=10):
    start_time = time.perf_counter()
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        responses = []

        def on_response(response):
            if "wordle" in response.url.lower():
                try:
                    responses.append({
                        "status": response.status,
                        "body": response.text(),
                    })
                except Exception:
                    pass

        page.on("response", on_response)

        print("Opening Password Game...")
        page.goto(URL, wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(3500)

        wordle = capture_wordle(responses, page)
        if not wordle:
            print("Wordle answer not captured.")
            page.pause()
            return
        print("Wordle:", wordle)

        captcha = get_clean_captcha(page)
        print("CAPTCHA (no digits, valid Roman):", captcha)

        # Seed editor to unlock Rules 1-13
        set_editor_content(
            page,
            f"!5552 2024 may shell V VII {captcha} {wordle} Fe",
            wait_ms=400,
        )

        # RULE 13: MOON
        moon = solve_moon(page, captcha, wordle)
        if not moon:
            print("Rule 13 was not confirmed. Stopping.")
            page.pause()
            return

        # RULE 14: COUNTRY
        country = solve_country(page, captcha, wordle, moon)
        if not country:
            print("Rule 14 was not confirmed. Stopping.")
            page.pause()
            return

        # Wait briefly for Rules 15-16 to appear
        wait_for_rule_visible(page, 16, timeout=3.0)

        # RULE 16: CHESS
        chess = solve_chess(page, captcha, wordle, moon, country)
        if not chess:
            print("Rule 16 was not confirmed. Stopping.")
            page.pause()
            return

        # Wait for Rules 17-20 to reveal; keep Paul safe & apply full formatted doc!
        print("\n========== RULES 17-23: PAUL, ELEMENTS, VOWELS, FIRE, STRENGTH, AFFIRMATION ==========")
        sol = build_solution(
            captcha=captcha,
            wordle=wordle,
            country=country,
            moon=moon,
            chess=chess,
            hatched=False,
            include_strength=True,
            include_affirmation=True,
            include_bugs=False,
        )
        if not sol:
            raise RuntimeError("Could not construct initial solution for Rules 1-22.")

        apply_solution(page, sol, wait_ms=500)

        # Wait for fire (Rule 20) to trigger and put it out cleanly, and for Paul to hatch (Rule 23)
        hatched = False
        fire_seen = False
        for _ in range(40):
            state = get_game_state(page)
            if state["paulDied"]:
                raise RuntimeError("Paul died unexpectedly!")
            if state["fireStarted"] or FIRE in state["password"]:
                fire_seen = True
                print("Extinguishing fire!")
            if state["paulHatched"]:
                hatched = True
            sol = build_solution(
                captcha=captcha,
                wordle=wordle,
                country=country,
                moon=moon,
                chess=chess,
                hatched=hatched,
                include_strength=True,
                include_affirmation=True,
                include_bugs=hatched,
                bug_count=5,
            )
            if sol:
                apply_solution(page, sol, wait_ms=300)
            if rule_visible(page, 24) and (not fire_seen or rule_valid(page, 20)):
                break
            page.wait_for_timeout(500)

        # RULE 24: YOUTUBE URL
        print("\n========== RULE 24: YOUTUBE VIDEO ==========")
        state = get_game_state(page)
        target_dur = state["randomYoutubeDuration"]
        time_str = get_browser_time_str(page)
        time_dsum = digit_sum(time_str)
        # Budget digits for Rule 35 (time) + Rule 16 (chess) + Rule 28 (hex) + Rule 32 (length)
        max_color_dsum = max(0, min(10, 25 - time_dsum - digit_sum(chess)))
        hex_color = refresh_color_if_needed(page, max_digit_sum=max_color_dsum)
        print(f"Target YouTube duration: {target_dur}s ({target_dur // 60}:{target_dur % 60:02d})")
        print(f"Target hex color (Rule 28): {hex_color}")
        print(f"Current time (Rule 35): {time_str} (digit sum={time_dsum})")

        # Reserve comfortable room for time_str and a 3-digit prime length (e.g. 113 / 131 has sum 5)
        max_yt_dsum = max(0, 25 - digit_sum(hex_color) - digit_sum(chess) - time_dsum - 5)
        max_yt_asum = max(0, 198 - atomic_sum(captcha + " " + chess))
        candidates = find_youtube_candidates(
            target_dur,
            max_digit_sum=max_yt_dsum,
            max_atomic_sum=max_yt_asum,
        )
        if not candidates:
            # Retry with a smaller length budget (e.g. 101 has sum 2)
            max_yt_dsum = max(0, 25 - digit_sum(hex_color) - digit_sum(chess) - time_dsum - 2)
            candidates = find_youtube_candidates(
                target_dur,
                max_digit_sum=max_yt_dsum,
                max_atomic_sum=max_yt_asum,
            )
        if not candidates:
            # Final fallback: ignore time budget (Rule 28 refresh / minute change can recover)
            max_yt_dsum = max(0, 25 - digit_sum(hex_color) - digit_sum(chess))
            candidates = find_youtube_candidates(
                target_dur,
                max_digit_sum=max_yt_dsum,
                max_atomic_sum=max_yt_asum,
            )
        print(f"Found {len(candidates)} YouTube candidates.")

        chosen_yt = None
        chosen_sol = None
        for vid, dur in candidates:
            state = get_game_state(page)
            hatched = state["paulHatched"]
            cand_sol = build_solution(
                captcha=captcha,
                wordle=wordle,
                country=country,
                moon=moon,
                chess=chess,
                youtube_id=vid,
                hex_color=hex_color,
                hatched=hatched,
                include_strength=True,
                include_affirmation=True,
                include_bugs=hatched,
                bug_count=5,
            )
            if not cand_sol:
                print(f"Skipping {vid} ({dur}s): constraints incompatible.")
                continue

            print(f"Testing YouTube video: youtu.be/{vid} ({dur}s)")
            apply_solution(page, cand_sol, wait_ms=400)
            # YouTube iframe API takes a couple seconds to report duration
            if wait_for_rule(page, 24, timeout=6.0, poll_ms=250):
                print(f"Rule 24 accepted: youtu.be/{vid}")
                chosen_yt = vid
                chosen_sol = cand_sol
                break
            else:
                st = get_game_state(page)
                print(f"  Rejected (reported duration={st['currYoutubeDuration']}s)")

        if not chosen_yt or not chosen_sol:
            print("Could not find a valid embeddable YouTube video for Rule 24.")
            print_rule_report(page)
            page.pause()
            return

        # RULE 25-35: SACRIFICE, FORMATTING, LENGTH, PRIME LENGTH, SKIP, TIME
        print("\n========== RULE 25-35: SACRIFICE, FORMATTING, LENGTH, PRIME & TIME ==========")
        wait_for_rule_visible(page, 25, timeout=4.0)
        state = get_game_state(page)
        if len(state["sacrificedLetters"]) < 2:
            perform_sacrifice(page, chosen_sol["sacrifice"])

        state = get_game_state(page)
        sac = state["sacrificedLetters"] or chosen_sol["sacrifice"]
        hatched = state["paulHatched"]
        time_str = get_browser_time_str(page)

        def build_final(cur_hatched, cur_time, cur_hex):
            return build_solution(
                captcha=captcha,
                wordle=wordle,
                country=country,
                moon=moon,
                chess=chess,
                youtube_id=chosen_yt,
                hex_color=cur_hex,
                sacrificed=sac,
                hatched=cur_hatched,
                include_strength=True,
                include_affirmation=True,
                include_bugs=cur_hatched,
                bug_count=5,
                include_length=True,
                require_prime=True,
                time_str=cur_time,
            )

        final_sol = build_final(hatched, time_str, hex_color)
        if not final_sol:
            # 1) Progressively tighten hex color digit sum (down to 0)
            cur_cdsum = digit_sum(hex_color)
            for max_cdsum in range(cur_cdsum - 1, -1, -1):
                hex_color = refresh_color_if_needed(page, max_digit_sum=max_cdsum, max_tries=120)
                final_sol = build_final(hatched, time_str, hex_color)
                if final_sol:
                    break

        if not final_sol:
            # 2) Try other YouTube candidates with lower digit sum that still avoid sacrificed letters
            print(
                f"Digit budget too tight for time={time_str} (sum={digit_sum(time_str)}), "
                f"hex={hex_color} (sum={digit_sum(hex_color)}), yt={chosen_yt} (sum={digit_sum(chosen_yt)}). "
                "Trying lower digit-sum YouTube videos..."
            )
            alt_candidates = [
                (vid, dur) for vid, dur in candidates
                if vid != chosen_yt and digit_sum(vid) < digit_sum(chosen_yt)
            ]
            if not alt_candidates:
                alt_candidates = find_youtube_candidates(
                    target_dur,
                    max_digit_sum=max(0, digit_sum(chosen_yt) - 1),
                    max_atomic_sum=max_yt_asum,
                    forbidden_upper=set(sac),
                )
            for vid, dur in alt_candidates:
                state = get_game_state(page)
                hatched = state["paulHatched"]
                time_str = get_browser_time_str(page)
                cand_sol = build_solution(
                    captcha=captcha,
                    wordle=wordle,
                    country=country,
                    moon=moon,
                    chess=chess,
                    youtube_id=vid,
                    hex_color=hex_color,
                    sacrificed=sac,
                    hatched=hatched,
                    include_strength=True,
                    include_affirmation=True,
                    include_bugs=hatched,
                    bug_count=5,
                    include_length=True,
                    require_prime=True,
                    time_str=time_str,
                )
                if not cand_sol:
                    continue
                print(f"  Testing lower-digit YT: youtu.be/{vid} ({dur}s, dsum={digit_sum(vid)})")
                apply_solution(page, cand_sol, wait_ms=400)
                if wait_for_rule(page, 24, timeout=7.0, poll_ms=250):
                    chosen_yt = vid
                    final_sol = cand_sol
                    print(f"  Switched YT to {vid}")
                    break

        if not final_sol:
            # 3) Wait for next minute rollover (e.g. 4:49 sum=17 -> 4:50 sum=9) while keeping Paul alive
            print(
                f"Waiting for browser clock to roll over from {time_str} (sum={digit_sum(time_str)}) "
                "so digits fit Rules 5 + 32 + 33 + 35..."
            )
            wait_deadline = time.time() + 180
            last_time = time_str
            while time.time() < wait_deadline:
                page.wait_for_timeout(3000)
                st = get_game_state(page)
                if not st or st["paulDied"]:
                    raise RuntimeError("Paul died while waiting for a lower digit-sum minute.")
                # Keep Paul fed and fire extinguished during the wait
                if st["paulHatched"] and (st["password"].count(BUG) < 3 or FIRE in st["password"]):
                    keep_sol = build_solution(
                        captcha=captcha,
                        wordle=wordle,
                        country=country,
                        moon=moon,
                        chess=chess,
                        youtube_id=chosen_yt,
                        hex_color=hex_color,
                        sacrificed=sac,
                        hatched=True,
                        include_strength=True,
                        include_affirmation=True,
                        include_bugs=True,
                        bug_count=5,
                    )
                    if keep_sol:
                        apply_solution(page, keep_sol, wait_ms=200)
                cur_time = get_browser_time_str(page)
                if cur_time != last_time:
                    last_time = cur_time
                    time_str = cur_time
                    hatched = st["paulHatched"]
                    print(f"Clock rolled over to {time_str} (sum={digit_sum(time_str)})")
                    final_sol = build_final(hatched, time_str, hex_color)
                    if not final_sol and digit_sum(hex_color) > 0:
                        hex_color = refresh_color_if_needed(page, max_digit_sum=0, max_tries=120)
                        final_sol = build_final(hatched, time_str, hex_color)
                    if final_sol:
                        break

        if not final_sol:
            raise RuntimeError(f"Could not build final solution (time={time_str}, hex={hex_color}, yt={chosen_yt}).")

        apply_solution(page, final_sol, wait_ms=800)

        # Wait for Rules 26-35 to all turn green & keep Paul fed / fire out / time fresh
        rules_35_passed = False
        for _ in range(15):
            state = get_game_state(page)
            if state["paulDied"]:
                print("ERROR: Paul died!")
                break
            cur_time = get_browser_time_str(page)
            need_rebuild = (
                (FIRE in state["password"])
                or (state["paulHatched"] and not hatched)
                or (state["paulHatched"] and state["password"].count(BUG) < 3)
                or (cur_time != time_str)
            )
            if need_rebuild:
                hatched = state["paulHatched"]
                time_str = cur_time
                cand = build_final(hatched, time_str, hex_color)
                if cand:
                    final_sol = cand
                    apply_solution(page, final_sol, wait_ms=400)
            if print_rule_report(page, max_rule=35):
                print("\nALL 35 RULES PASSED!")
                rules_35_passed = True
                break
            page.wait_for_timeout(500)

        print("Final password:", final_sol["password"])
        print("Password length (prime, Rule 32/33):", final_sol["password_length"])
        print("Time (Rule 35):", time_str)
        print("Sacrificed:", sac)
        print("YouTube:", f"https://youtu.be/{chosen_yt}")
        print("Hex color:", hex_color)

        # RULE 36: Press 'Yes' and re-type the exact rich-text password
        if rules_35_passed:
            wait_for_rule_visible(page, 36, timeout=4.0)
            complete_final_rule(page, final_sol["doc"])
            print_rule_report(page, max_rule=36)

        total_elapsed = time.perf_counter() - start_time
        mins, secs = divmod(total_elapsed, 60)
        if mins >= 1:
            print(f"\nTotal time taken to solve whole game: {int(mins)}m {secs:.2f}s ({total_elapsed:.2f} seconds)")
        else:
            print(f"\nTotal time taken to solve whole game: {total_elapsed:.2f} seconds")

        if close_after:
            delay = max(0, int(close_delay))
            print(f"Password solved! Closing browser in {delay} second(s)...")
            try:
                for remaining in range(delay, 0, -1):
                    if page.is_closed() or not browser.is_connected():
                        break
                    print(f"Closing in {remaining}s...", end="\r", flush=True)
                    page.wait_for_timeout(1000)
                print(" " * 30, end="\r", flush=True)
            except KeyboardInterrupt:
                print("\nWait interrupted. Closing browser now.")
            finally:
                try:
                    if browser.is_connected():
                        browser.close()
                except Exception:
                    pass
                print("Browser closed.")
        else:
            print("Browser will stay open. Close the browser window or press Ctrl+C to exit.")
            try:
                while not page.is_closed() and browser.is_connected():
                    page.wait_for_timeout(1000)
            except KeyboardInterrupt:
                pass
            except Exception:
                pass


def main():
    terminal()


def terminal():
    print("Type 'help' for valid commands.")

    while True:
        try:
            raw = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting.")
            break

        if not raw:
            continue

        parts = raw.split()
        cmd = parts[0].lower()

        if cmd == "help":
            print(HELP_TEXT)
        elif cmd == "about":
            print(ABOUT_TEXT)
        elif cmd in ("clear", "cls"):
            os.system("cls" if os.name == "nt" else "clear")
        elif cmd in ("exit", "quit"):
            print("Goodbye.")
            break
        elif cmd == "run":
            if len(parts) == 1:
                try:
                    solve_game(close_after=False)
                except KeyboardInterrupt:
                    print("\nRun cancelled.")
                except Exception as exc:
                    print(f"\nError: {exc}")
                    print("Type 'run' to try again or 'about' for details.")
            elif parts[1] == "-c":
                delay = 10
                if len(parts) >= 3:
                    if parts[2].isdigit():
                        delay = int(parts[2])
                    else:
                        print("Usage: run -c [seconds]   (seconds must be a non-negative integer)")
                        continue
                if len(parts) > 3:
                    print("Usage: run -c [seconds]")
                    continue
                try:
                    solve_game(close_after=True, close_delay=delay)
                except KeyboardInterrupt:
                    print("\nRun cancelled.")
                except Exception as exc:
                    print(f"\nError: {exc}")
                    print("Type 'run -c' to try again or 'about' for details.")
            else:
                print(f"Unknown option for 'run': {' '.join(parts[1:])}")
                print("Type 'help' for valid commands.")
        else:
            print(f"Unknown command: '{raw}'. Type 'help' for valid commands.")


if __name__ == "__main__":
    print("======================================================")
    print("|| -------- NEAL.FUN PASSWORD GAME SOLVER --------- ||")
    print("|| -------------- MADE BY WILDMONK ---------------- ||")
    print("|| ------------ WORKS 99% OF THE TIME ------------- ||")
    print("======================================================")
    print("")
    terminal()
