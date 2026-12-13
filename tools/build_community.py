#!/usr/bin/env python3
"""Extract Criminal Code community-service terms that are already in hours.

A term is kept only when the line names громадські роботи and the bound is
written in hours. ``від A до B`` stays a range. ``до N`` stays a high end.
The daily caps ``не більш як чотири години на день`` (article 56) and
``не може перевищувати двох годин на день`` (article 100) stay hours: the
day is not counted, and an hour is not turned into a year of imprisonment.

The substitution rate in article 53 and the eight-hour rows of article 72
are conversion rules. They are not terms of this punishment.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CORPUS = ROOT.parent / "source-of-truth"
DEFAULT_SKELETON = ROOT.parent / "skeleton"

CORPUS_COMMIT = "736055ecb1cecf8a1a739a04ae59545ebcbd44fd"
SKELETON_COMMIT = "f9231461bf508e58112e390b3284aa854b1135b7"
SOURCE_SHA256 = "eb134ee0ddcfbbf2c7dc6dbfc50c2d7ab06377df36506bbe954c23a2fa3d8d61"
NREG = "2341-14"
EDITION_DATE = "2026-11-28"
EXPECTED_ARTICLES = 566
DOKID = 82054
FINAL_LINE = 12366
FINAL_HEADING = "## ПРИКІНЦЕВІ ТА ПЕРЕХІДНІ ПОЛОЖЕННЯ"

HEADING_RE = re.compile(r"^###### Стаття\s+(\d+(?:\s*-\s*\d+)*)\.?\s*(.*)$")
SECTION_RE = re.compile(r"^#{1,5}\s+\S")
PART_RE = re.compile(r"^(\d+)\\\.(?:\s|$)")
LINK_RE = re.compile(r"\[([^\]]*)\]\([^)]*\)")

UNITS = {
    "одного": 1,
    "однієї": 1,
    "один": 1,
    "одна": 1,
    "одне": 1,
    "одну": 1,
    "двох": 2,
    "два": 2,
    "дві": 2,
    "трьох": 3,
    "три": 3,
    "чотирьох": 4,
    "чотири": 4,
    "п'яти": 5,
    "п'ять": 5,
    "шести": 6,
    "шість": 6,
    "семи": 7,
    "сім": 7,
    "восьми": 8,
    "вісім": 8,
    "дев'яти": 9,
    "дев'ять": 9,
}
TEENS = {
    "одинадцяти": 11,
    "одинадцять": 11,
    "дванадцяти": 12,
    "дванадцять": 12,
    "тринадцяти": 13,
    "тринадцять": 13,
    "чотирнадцяти": 14,
    "чотирнадцять": 14,
    "п'ятнадцяти": 15,
    "п'ятнадцять": 15,
    "шістнадцяти": 16,
    "шістнадцять": 16,
    "сімнадцяти": 17,
    "сімнадцять": 17,
    "вісімнадцяти": 18,
    "вісімнадцять": 18,
    "дев'ятнадцяти": 19,
    "дев'ятнадцять": 19,
}
TENS = {
    "десяти": 10,
    "десять": 10,
    "двадцяти": 20,
    "двадцять": 20,
    "тридцяти": 30,
    "тридцять": 30,
    "сорока": 40,
    "сорок": 40,
    "п'ятдесяти": 50,
    "п'ятидесяти": 50,
    "п'ятдесят": 50,
    "шістдесяти": 60,
    "шістдесят": 60,
    "сімдесяти": 70,
    "сімдесят": 70,
    "вісімдесяти": 80,
    "вісімдесят": 80,
    "дев'яноста": 90,
    "дев'яносто": 90,
}
HUNDREDS = {
    "ста": 100,
    "сто": 100,
    "двохсот": 200,
    "двісті": 200,
    "трьохсот": 300,
    "триста": 300,
    "чотирьохсот": 400,
    "чотириста": 400,
    "п'ятисот": 500,
    "п'ятсот": 500,
    "шестисот": 600,
    "шістсот": 600,
    "семисот": 700,
    "сімсот": 700,
    "восьмисот": 800,
    "вісімсот": 800,
    "дев'ятисот": 900,
    "дев'ятсот": 900,
}
THOUSANDS = {"тисячі", "тисяч", "тисяча", "тисячу"}
MILLIONS = {"мільйон", "мільйона", "мільйону", "мільйони", "мільйонів", "мільйоном"}
HOUR_WORDS = {"година", "години", "годин", "годину"}
TIME_UNITS = HOUR_WORDS | {"рік", "роки", "років", "року", "місяць", "місяці", "місяців", "місяця", "день", "дні", "днів", "дня"}
MAX_WORDS = 8
COMMUNITY = (
    ("громадськими", "роботами"),
    ("громадські", "роботи"),
    ("громадських", "робіт"),
)

# line, article, part, kind, low, high, per_day, role, low_phrase, high_phrase
EXPECTED = [
    (1365, "56", 2, "range", 60, 240, False, "rule", "шістдесяти", "двохсот сорока"),
    (1365, "56", 2, "maximum", None, 4, True, "rule", None, "чотири"),
    (2970, "100", 1, "range", 30, 120, False, "rule", "тридцяти", "ста двадцяти"),
    (2970, "100", 1, "maximum", None, 2, True, "rule", None, "двох"),
    (3648, "123", None, "range", 150, 240, False, "sanction", "ста п'ятдесяти", "двохсот сорока"),
    (3660, "124", None, "range", 150, 240, False, "sanction", "ста п'ятдесяти", "двохсот сорока"),
    (3672, "125", 1, "maximum", None, 200, False, "sanction", None, "двохсот"),
    (3678, "125", 2, "range", 150, 240, False, "sanction", "ста п'ятдесяти", "двохсот сорока"),
    (3690, "126", 1, "maximum", None, 200, False, "sanction", None, "двохсот"),
    (3708, "126-1", None, "range", 150, 240, False, "sanction", "ста п'ятдесяти", "двохсот сорока"),
    (3750, "128", None, "range", 150, 240, False, "sanction", "ста п'ятдесяти", "двохсот сорока"),
    (3825, "132", None, "maximum", None, 240, False, "sanction", None, "двохсот сорока"),
    (3861, "134", 1, "range", 100, 240, False, "sanction", "ста", "двохсот сорока"),
    (3918, "136", 1, "range", 150, 240, False, "sanction", "ста п'ятдесяти", "двохсот сорока"),
    (3969, "139", 1, "maximum", None, 200, False, "sanction", None, "двохсот"),
    (4092, "145", None, "maximum", None, 240, False, "sanction", None, "двохсот сорока"),
    (4776, "164", 1, "range", 80, 120, False, "sanction", "вісімдесяти", "ста двадцяти"),
    (4782, "164", 2, "range", 120, 240, False, "sanction", "ста двадцяти", "двохсот сорока"),
    (4797, "165", 1, "range", 80, 120, False, "sanction", "вісімдесяти", "ста двадцяти"),
    (4803, "165", 2, "range", 120, 240, False, "sanction", "ста двадцяти", "двохсот сорока"),
    (4836, "168", 1, "maximum", None, 240, False, "sanction", None, "двохсот сорока"),
    (4941, "174", None, "range", 120, 240, False, "sanction", "ста двадцяти", "двохсот сорока"),
    (5025, "178", None, "range", 60, 240, False, "sanction", "шістдесяти", "двохсот сорока"),
    (5037, "179", None, "range", 60, 240, False, "sanction", "шістдесяти", "двохсот сорока"),
    (5049, "180", 1, "range", 120, 240, False, "sanction", "ста двадцяти", "двохсот сорока"),
    (5148, "185", 1, "range", 80, 240, False, "sanction", "вісімдесяти", "двохсот сорока"),
    (5196, "186", 1, "range", 120, 240, False, "sanction", "ста двадцяти", "двохсот сорока"),
    (5316, "190", 1, "range", 200, 240, False, "sanction", "двохсот", "двохсот сорока"),
    (5388, "192", 1, "maximum", None, 240, False, "sanction", None, "двохсот сорока"),
    (5409, "193", 1, "maximum", None, 240, False, "sanction", None, "двохсот сорока"),
    (5421, "194", 1, "range", 120, 240, False, "sanction", "ста двадцяти", "двохсот сорока"),
    (5463, "195", None, "range", 60, 120, False, "sanction", "шістдесяти", "ста двадцяти"),
    (5487, "197", None, "range", 120, 240, False, "sanction", "ста двадцяти", "двохсот сорока"),
    (6849, "247", None, "range", 120, 200, False, "sanction", "ста двадцяти", "двохсот"),
    (6861, "248", 1, "range", 160, 240, False, "sanction", "ста шістдесяти", "двохсот сорока"),
    (7455, "263", 2, "range", 120, 240, False, "sanction", "ста двадцяти", "двохсот сорока"),
    (8931, "319", 1, "range", 160, 240, False, "sanction", "ста шістдесяти", "двохсот сорока"),
    (9786, "354", 1, "maximum", None, 100, False, "sanction", None, "ста"),
    (9792, "354", 2, "range", 100, 200, False, "sanction", "ста", "двохсот"),
    (9798, "354", 3, "range", 100, 200, False, "sanction", "ста", "двохсот"),
    (9804, "354", 4, "range", 160, 240, False, "sanction", "ста шістдесяти", "двохсот сорока"),
    (9951, "360", 1, "maximum", None, 120, False, "sanction", None, "ста двадцяти"),
    (10290, "366-2", 1, "range", 150, 240, False, "sanction", "ста п'ятдесяти", "двохсот сорока"),
    (10296, "366-2", 2, "range", 150, 240, False, "sanction", "ста п'ятдесяти", "двохсот сорока"),
    (10311, "366-3", None, "range", 150, 240, False, "sanction", "ста п'ятдесяти", "двохсот сорока"),
    (10401, "368-3", 1, "range", 100, 200, False, "sanction", "ста", "двохсот"),
    (10437, "368-4", 1, "range", 100, 200, False, "sanction", "ста", "двохсот"),
]
ABSENT = (1215, 1251, 1296, 1776, 1794, 1824, 2058, 2244, 2934, 2961)


class ParseError(ValueError):
    pass


def parse_key(raw: str) -> tuple[int, ...]:
    parts = tuple(int(piece) for piece in re.split(r"\s*-\s*", raw) if piece)
    if not parts or len(parts) > 3 or any(part <= 0 for part in parts):
        raise ParseError(f"article key: {raw}")
    return parts


def code_of(key: tuple[int, ...]) -> int:
    a = key[0]
    b = key[1] if len(key) > 1 else 0
    c = key[2] if len(key) > 2 else 0
    if b >= 100 or c >= 100:
        raise ParseError(f"article key does not fit the code: {key}")
    return a * 10000 + b * 100 + c


def article_label(key: tuple[int, ...]) -> str:
    return "-".join(str(part) for part in key)


def soften(line: str) -> str:
    text = (
        line.replace("\u2019", "'")
        .replace("\u2018", "'")
        .replace("\u02bc", "'")
        .replace("`", "'")
    )
    text = LINK_RE.sub(r"\1", text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = text.replace("\\", "")
    text = text.lower()
    text = re.sub(r"[^0-9a-zа-яіїєґ',\s]", " ", text)
    text = re.sub(r"(?<!\d),|,(?!\d)", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def parse_small(tokens: list[str]) -> int | None:
    if not tokens:
        return 0
    total = 0
    if tokens[0] in HUNDREDS:
        total += HUNDREDS[tokens[0]]
        tokens = tokens[1:]
    if not tokens:
        return total
    if len(tokens) > 2:
        return None
    if len(tokens) == 1:
        word = tokens[0]
        for table in (TEENS, TENS, UNITS):
            if word in table:
                return total + table[word]
        return None
    if tokens[0] in TENS and tokens[1] in UNITS:
        return total + TENS[tokens[0]] + UNITS[tokens[1]]
    return None


def parse_integer(tokens: list[str]) -> int | None:
    if any(token in THOUSANDS or token in MILLIONS for token in tokens):
        return None
    if not tokens:
        return None
    return parse_small(tokens)


def parse_number(tokens: list[str]) -> tuple[int, int] | None:
    if not tokens or any(re.search(r"\d", token) and not re.fullmatch(r"\d+", token) for token in tokens):
        return None
    if len(tokens) == 1 and re.fullmatch(r"\d+", tokens[0]):
        value = int(tokens[0])
        return (value, 1) if value > 0 else None
    if any(re.search(r"\d", token) for token in tokens):
        return None
    value = parse_integer(tokens)
    if value is None or value <= 0:
        return None
    return (value, 1)


def is_stop(token: str) -> bool:
    return token in TIME_UNITS or token in {"до", "від", "на", "строк", "або", "і", "ніж", "як", "за", "чи", "але"}


def read_number(tokens: list[str], start: int, end: int) -> tuple[tuple[int, int], int, str] | None:
    best: tuple[tuple[int, int], int, str] | None = None
    limit = min(MAX_WORDS, end - start)
    for length in range(1, limit + 1):
        chunk = tokens[start : start + length]
        if any(is_stop(token) for token in chunk):
            break
        frac = parse_number(chunk)
        if frac is not None:
            best = (frac, start + length, " ".join(chunk))
    return best


def read_unit(tokens: list[str], index: int, end: int) -> tuple[str | None, int]:
    if index < end and index < len(tokens):
        token = tokens[index]
        if token in HOUR_WORDS:
            return "hour", index + 1
        if token in TIME_UNITS:
            return "other", index + 1
    return None, index


def finish_one(tokens: list[str], index: int, end: int, kind: str) -> tuple[dict, int] | None:
    found = read_number(tokens, index, end)
    if found is None:
        return None
    frac, cursor, phrase = found
    unit, cursor = read_unit(tokens, cursor, end)
    if unit is None:
        return None
    record = {"kind": kind, "high": frac, "highPhrase": phrase, "unit": unit}
    if kind != "maximum":
        record["low"] = frac
        record["lowPhrase"] = phrase
    return record, cursor


def finish_range(tokens: list[str], index: int, end: int) -> tuple[dict, int] | None:
    low_found = read_number(tokens, index, end)
    if low_found is None:
        return None
    low, cursor, low_phrase = low_found
    unit1, cursor = read_unit(tokens, cursor, end)
    if cursor >= end or tokens[cursor] != "до":
        return None
    high_found = read_number(tokens, cursor + 1, end)
    if high_found is None:
        return None
    high, cursor, high_phrase = high_found
    unit2, cursor = read_unit(tokens, cursor, end)
    if unit2 is None:
        return None
    return (
        {
            "kind": "range",
            "low": low,
            "high": high,
            "lowPhrase": low_phrase,
            "highPhrase": high_phrase,
            "unit": unit2,
            "lowUnit": unit1,
        },
        cursor,
    )


def parse_tail(tokens: list[str], index: int, end: int) -> tuple[dict, int] | None:
    if index >= end:
        return None
    if tokens[index : index + 2] in (["не", "більше"], ["не", "більш"]):
        cursor = index + 2
        if cursor < end and tokens[cursor] in {"як", "ніж"}:
            cursor += 1
        return finish_one(tokens, cursor, end, "maximum")
    if tokens[index] == "до":
        return finish_one(tokens, index + 1, end, "maximum")
    if tokens[index] == "від":
        return finish_range(tokens, index + 1, end)
    if tokens[index] in {"понад", "більше", "більшим"}:
        return finish_one(tokens, index + 1, end, "minimum")
    return finish_one(tokens, index, end, "fixed")


def accept_hour(record: dict, tokens: list[str], nxt: int, end: int) -> tuple[dict | None, int]:
    if record["unit"] != "hour":
        return None, nxt
    if record["kind"] == "range" and record.get("lowUnit") not in {None, "hour"}:
        raise ParseError(f"mixed units in {record['lowPhrase']} / {record['highPhrase']}")
    if record["kind"] not in {"range", "maximum"}:
        raise ParseError(f"unexpected hour kind {record['kind']}: {record['highPhrase']}")
    phrases = record.get("lowPhrase", ""), record["highPhrase"]
    if any(token in THOUSANDS or token in MILLIONS for phrase in phrases for token in phrase.split()):
        raise ParseError(f"hour phrase is scaled: {phrases}")
    if nxt + 1 < end and tokens[nxt : nxt + 2] == ["на", "день"]:
        if record["kind"] != "maximum":
            raise ParseError(f"per-day range: {record['highPhrase']}")
        record["perDay"] = True
        nxt += 2
    else:
        record["perDay"] = False
    return record, nxt


def try_take(tokens: list[str], index: int, end: int) -> tuple[dict | None, int] | None:
    if tokens[index : index + 2] in (["на", "строк"], ["строком", "на"]):
        parsed = parse_tail(tokens, index + 2, end)
        if parsed is None:
            raise ParseError(f"на строк without a duration: {' '.join(tokens[index:end][:10])}")
        record, nxt = parsed
        if nxt <= index or nxt > end:
            raise ParseError(f"duration cursor {index}:{nxt} outside {end}")
        return accept_hour(record, tokens, nxt, end)
    cap_at = None
    if tokens[index : index + 3] in (
        ["не", "може", "перевищувати"],
        ["не", "повинен", "перевищувати"],
        ["не", "повинна", "перевищувати"],
    ):
        cap_at = index + 3
    elif tokens[index : index + 2] in (["не", "більш"], ["не", "більше"]):
        cap_at = index + 2
        if cap_at < end and tokens[cap_at] in {"як", "ніж"}:
            cap_at += 1
    if cap_at is None:
        return None
    parsed = finish_one(tokens, cap_at, end, "maximum")
    if parsed is None:
        return None
    record, nxt = parsed
    if nxt > end:
        return None
    return accept_hour(record, tokens, nxt, end)


def find_community(tokens: list[str]) -> list[tuple[int, int]]:
    found = []
    index = 0
    while index < len(tokens):
        matched = None
        for seq in COMMUNITY:
            if tuple(tokens[index : index + len(seq)]) == seq:
                matched = (index, index + len(seq))
                break
        if matched is None:
            index += 1
            continue
        found.append(matched)
        index = matched[1]
    return found


def is_rate_hour(tokens: list[str], index: int) -> bool:
    if tokens[index] not in HOUR_WORDS:
        return False
    start_at = None
    for length in range(1, min(MAX_WORDS, index) + 1):
        start = index - length
        chunk = tokens[start:index]
        if any(is_stop(token) for token in chunk):
            break
        if parse_number(chunk) is not None:
            start_at = start
    if start_at is None or start_at < 2:
        return False
    return tokens[start_at - 2 : start_at] == ["із", "розрахунку"]


def role_of(tokens: list[str]) -> str:
    if "карається" in tokens or "караються" in tokens:
        return "sanction"
    return "rule"


def records_from_tokens(tokens: list[str], article: dict, line_no: int) -> list[dict]:
    anchors = find_community(tokens)
    if not anchors:
        return []
    role = role_of(tokens)
    found = []
    for anchor_index, (_start, end) in enumerate(anchors):
        region_end = anchors[anchor_index + 1][0] if anchor_index + 1 < len(anchors) else len(tokens)
        spans: list[tuple[int, int]] = []
        index = end
        while index < region_end:
            taken = try_take(tokens, index, region_end)
            if taken is None:
                index += 1
                continue
            record, nxt = taken
            if nxt <= index:
                raise ParseError("duration cursor did not move")
            if record is not None:
                spans.append((index, nxt))
                item = {
                    "article": article["article"],
                    "key": list(article["key"]),
                    "code": article["code"],
                    "headingOrdinal": article["headingOrdinal"],
                    "part": article["part"],
                    "line": line_no,
                    "kind": record["kind"],
                    "role": role,
                    "perDay": record["perDay"],
                    "excluded": article["excluded"],
                    "pos": index,
                    "high": record["high"],
                    "highPhrase": record["highPhrase"],
                }
                if record["kind"] == "range":
                    item["low"] = record["low"]
                    item["lowPhrase"] = record["lowPhrase"]
                found.append(item)
            index = nxt
        for hour_at in range(end, region_end):
            if tokens[hour_at] not in HOUR_WORDS:
                continue
            if any(span_start <= hour_at < span_end for span_start, span_end in spans):
                continue
            if is_rate_hour(tokens, hour_at):
                continue
            raise ParseError(f"unparsed hour: {' '.join(tokens[max(0, hour_at - 6) : hour_at + 2])}")
    return found


def walk(lines: list[str]) -> dict:
    records: list[dict] = []
    article: dict | None = None
    seen: dict[tuple[int, ...], int] = defaultdict(int)
    headings = 0
    struck = False
    saw_final = False
    for line_no, line in enumerate(lines, 1):
        if line_no == FINAL_LINE:
            if line != FINAL_HEADING:
                raise ParseError(f"final heading moved: {line!r}")
            saw_final = True
        opening = "/\\*" in line
        closing = "\\*/" in line
        if line.lstrip().startswith(">"):
            if closing:
                struck = False
            continue
        heading = HEADING_RE.match(line)
        if heading:
            key = parse_key(heading.group(1))
            headings += 1
            seen[key] += 1
            article = {
                "article": article_label(key),
                "key": key,
                "code": code_of(key),
                "headingOrdinal": seen[key],
                "part": None,
                "excluded": "виключено" in heading.group(2).lower(),
            }
            struck = (struck or opening) and not closing
            continue
        if SECTION_RE.match(line):
            article = None
            struck = (struck or opening) and not closing
            continue
        inside = struck or opening
        struck = (struck or opening) and not closing
        if inside or article is None:
            continue
        part = PART_RE.match(line)
        if part:
            article["part"] = int(part.group(1))
        soft = soften(line)
        if not soft:
            continue
        try:
            records.extend(records_from_tokens(soft.split(), article, line_no))
        except ParseError as exc:
            raise ParseError(f"line {line_no} article {article['article']}: {exc}") from exc
    if not saw_final:
        raise ParseError("final heading missing")
    if headings != EXPECTED_ARTICLES:
        raise ParseError(f"heading count {headings} != {EXPECTED_ARTICLES}")
    grouped: dict[tuple[int, int], list[dict]] = defaultdict(list)
    for record in records:
        grouped[(record["code"], record["headingOrdinal"])].append(record)
    for group in grouped.values():
        group.sort(key=lambda item: (item["line"], item["pos"]))
        for index, record in enumerate(group, 1):
            record["index"] = index
    return {"records": records, "headings": headings}


def git_head(path: Path) -> str:
    result = subprocess.run(
        ["git", "-C", str(path), "rev-parse", "HEAD"],
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def skeleton_groups(skeleton: Path) -> dict[int, list[dict]]:
    data = json.loads((skeleton / "data" / "skeleton.json").read_text(encoding="utf-8"))
    act = next(item for item in data["acts"] if item["slug"] == NREG)
    if act["lean"] != "criminal":
        raise ParseError("skeleton lean name changed")
    if len(act["articles"]) != EXPECTED_ARTICLES:
        raise ParseError("skeleton article count changed")
    groups: dict[int, list[dict]] = defaultdict(list)
    for article in act["articles"]:
        groups[article["code"]].append(article)
    return groups


def check_against_skeleton(records: list[dict], groups: dict[int, list[dict]]) -> None:
    for record in records:
        group = groups.get(record["code"])
        if not group:
            raise ParseError(f"line {record['line']}: code {record['code']} is not a criminal-code article")
        ordinal = record["headingOrdinal"]
        if ordinal < 1 or ordinal > len(group):
            raise ParseError(f"line {record['line']}: heading ordinal {ordinal} for {record['code']}")
        article = group[ordinal - 1]
        if article["key"] != record["key"] or article["excluded"] != record["excluded"]:
            raise ParseError(f"line {record['line']}: article {record['article']} does not match the skeleton")


def hour_dict(frac: tuple[int, int]) -> dict:
    num, den = frac
    if den <= 0 or num <= 0 or math.gcd(num, den) != 1:
        raise ParseError(f"hour is not a positive reduced rational: {frac}")
    return {"num": num, "den": den, "unit": "hour"}


def export_record(record: dict) -> dict:
    out = {
        "article": record["article"],
        "key": record["key"],
        "code": record["code"],
        "headingOrdinal": record["headingOrdinal"],
        "part": record["part"],
        "index": record["index"],
        "line": record["line"],
        "kind": record["kind"],
        "role": record["role"],
        "perDay": record["perDay"],
        "excluded": record["excluded"],
        "high": hour_dict(record["high"]),
        "highPhrase": record["highPhrase"],
    }
    if record["kind"] == "range":
        out["low"] = hour_dict(record["low"])
        out["lowPhrase"] = record["lowPhrase"]
    return out


def signature(record: dict) -> tuple:
    low = record["low"]["num"] if record["kind"] == "range" else None
    low_phrase = record.get("lowPhrase")
    return (
        record["line"],
        record["article"],
        record["part"],
        record["kind"],
        low,
        record["high"]["num"],
        record["perDay"],
        record["role"],
        low_phrase,
        record["highPhrase"],
    )


def counts_of(records: list[dict]) -> dict[str, int]:
    return {
        "range": sum(1 for record in records if record["kind"] == "range"),
        "sentenceMaximum": sum(1 for record in records if record["kind"] == "maximum" and not record["perDay"]),
        "dailyMaximum": sum(1 for record in records if record["perDay"]),
        "rule": sum(1 for record in records if record["role"] == "rule"),
        "sanction": sum(1 for record in records if record["role"] == "sanction"),
    }


def check_corpus(records: list[dict]) -> None:
    got = [signature(record) for record in records]
    if got != EXPECTED:
        raise ParseError(f"records differ\n got {got}\n expected {EXPECTED}")
    counts = counts_of(records)
    if counts != {
        "range": 35,
        "sentenceMaximum": 10,
        "dailyMaximum": 2,
        "rule": 4,
        "sanction": 43,
    }:
        raise ParseError(f"counts {counts}")
    seen_index: dict[str, list[int]] = defaultdict(list)
    for record in records:
        if record["line"] >= FINAL_LINE:
            raise ParseError("final provisions stayed under the last article")
        if record["line"] in ABSENT:
            raise ParseError(f"line {record['line']} is not a community-service term")
        if record["headingOrdinal"] != 1 or record["excluded"]:
            raise ParseError(f"line {record['line']}: heading {record['headingOrdinal']} excluded {record['excluded']}")
        if record["code"] != code_of(tuple(record["key"])):
            raise ParseError(f"line {record['line']}: code {record['code']}")
        if record["high"]["den"] != 1 or record["high"]["unit"] != "hour":
            raise ParseError(f"line {record['line']}: high {record['high']}")
        if record["kind"] == "range":
            if record["perDay"] or record["low"]["num"] > record["high"]["num"]:
                raise ParseError(f"line {record['line']}: range {record['low']} {record['high']}")
        elif record["kind"] != "maximum":
            raise ParseError(f"line {record['line']}: kind {record['kind']}")
        seen_index[record["article"]].append(record["index"])
    for article, indexes in seen_index.items():
        if indexes != list(range(1, len(indexes) + 1)):
            raise ParseError(f"article {article}: indexes {indexes}")
    for line_no in ABSENT:
        if any(record["line"] == line_no for record in records):
            raise ParseError(f"line {line_no} entered the slice")


def lean_bool(value: bool) -> str:
    return "true" if value else "false"


def lean_part(value: int | None) -> str:
    return "0" if value is None else str(value)


def emit_bound(record: dict) -> str:
    fields = [
        f"code := {record['code']}",
        f"headingOrdinal := {record['headingOrdinal']}",
        f"part := {lean_part(record['part'])}",
        f"index := {record['index']}",
        f"line := {record['line']}",
        f"low := {{ num := {record['low']['num']}, den := {record['low']['den']} }}",
        f"high := {{ num := {record['high']['num']}, den := {record['high']['den']} }}",
        f"excluded := {lean_bool(record['excluded'])}",
    ]
    return "  { " + ", ".join(fields) + " },"


def emit_cap(record: dict) -> str:
    fields = [
        f"code := {record['code']}",
        f"headingOrdinal := {record['headingOrdinal']}",
        f"part := {lean_part(record['part'])}",
        f"index := {record['index']}",
        f"line := {record['line']}",
        f"high := {{ num := {record['high']['num']}, den := {record['high']['den']} }}",
        f"perDay := {lean_bool(record['perDay'])}",
        f"excluded := {lean_bool(record['excluded'])}",
    ]
    return "  { " + ", ".join(fields) + " },"


def emit_list(name: str, element: str, rows: list[str]) -> list[str]:
    if not rows:
        return [f"def {name} : List {element} := []", ""]
    return [f"def {name} : List {element} := [", *rows, "]", ""]


def emit_lean(data: dict) -> str:
    records = data["records"]
    ranges = [record for record in records if record["kind"] == "range"]
    sentences = [record for record in records if record["kind"] == "maximum" and not record["perDay"]]
    daily = [record for record in records if record["perDay"]]
    counts = data["counts"]
    lines = [
        "import CriminalCommunity.Basic",
        "",
        "set_option maxHeartbeats 0",
        "set_option maxRecDepth 20000",
        "",
        "namespace CriminalCommunity.Generated",
        "",
        "open CriminalCommunity",
        "",
        f"/- Corpus commit `{data['corpusCommit']}`. -/",
        "",
    ]
    lines += emit_list("hourBounds", "HourBound", [emit_bound(record) for record in ranges])
    lines += emit_list("sentenceCaps", "HourCap", [emit_cap(record) for record in sentences])
    lines += emit_list("dailyCaps", "HourCap", [emit_cap(record) for record in daily])
    lines += [
        "theorem bounds_ok : boundsOk hourBounds = true := by decide",
        "theorem sentence_caps_ok : sentenceCapsOk sentenceCaps = true := by decide",
        "theorem daily_caps_ok : dailyCapsOk dailyCaps = true := by decide",
        "",
        f"theorem range_count : hourBounds.length = {counts['range']} := rfl",
        f"theorem sentence_cap_count : sentenceCaps.length = {counts['sentenceMaximum']} := rfl",
        f"theorem daily_cap_count : dailyCaps.length = {counts['dailyMaximum']} := rfl",
        "",
        "theorem daily_cap_is_below_every_sentence_low :",
        "    dailyCaps.all (fun cap => hourBounds.all (fun bound => Hour.le cap.high bound.low)) = true := by",
        "  decide",
        "",
        "end CriminalCommunity.Generated",
        "",
    ]
    return "\n".join(lines)


def self_test() -> None:
    def parse(text: str, label: str = "56", part: int | None = 2) -> list[dict]:
        key = parse_key(label)
        article = {
            "article": label,
            "key": key,
            "code": code_of(key),
            "headingOrdinal": 1,
            "part": part,
            "excluded": False,
        }
        return records_from_tokens(soften(text).split(), article, 1)

    general = parse(
        "2\\. Громадські роботи встановлюються на строк від шістдесяти до двохсот сорока годин "
        "і відбуваються не більш як чотири години на день."
    )
    if [(item["kind"], item["high"][0], item["perDay"]) for item in general] != [
        ("range", 240, False),
        ("maximum", 4, True),
    ] or general[0]["low"] != (60, 1):
        raise ParseError(f"article 56 {general}")
    juvenile = parse(
        "1\\. Громадські роботи можуть бути призначені неповнолітньому у віці від 16 до 18 років "
        "на строк від тридцяти до ста двадцяти годин і полягають у виконанні неповнолітнім робіт "
        "у вільний від навчання чи основної роботи час. Тривалість виконання даного виду покарання "
        "не може перевищувати двох годин на день.",
        "100",
        1,
    )
    if [(item["kind"], item.get("low", (None,))[0], item["high"][0], item["perDay"]) for item in juvenile] != [
        ("range", 30, 120, False),
        ("maximum", None, 2, True),
    ]:
        raise ParseError(f"article 100 {juvenile}")
    sanction = parse(
        "карається громадськими роботами на строк від ста п'ятдесяти до двохсот сорока годин "
        "або виправними роботами на строк до двох років, або позбавленням волі на той самий строк.",
        "123",
        None,
    )
    if len(sanction) != 1 or sanction[0]["role"] != "sanction" or sanction[0]["low"] != (150, 1):
        raise ParseError(f"sanction {sanction}")
    cap = parse(
        "карається громадськими роботами на строк до двохсот годин, або виправними роботами на строк до одного року.",
        "125",
        1,
    )
    if len(cap) != 1 or cap[0]["kind"] != "maximum" or cap[0]["high"] != (200, 1) or cap[0]["perDay"]:
        raise ParseError(f"cap {cap}")
    for phrase in (
        "г) вісім годин громадських робіт;",
        "4) одному дню обмеження волі або арешту відповідають вісім годин громадських робіт;",
        "із розрахунку одна година громадських робіт за один неоподатковуваний мінімум, але на строк не більше двох років.",
        "не пізніше 24 годин після набрання законної сили",
    ):
        if parse(phrase):
            raise ParseError(f"unexpected term in {phrase}")
    if code_of((56,)) != 560000 or code_of((100,)) != 1000000 or code_of((366, 2)) != 3660200:
        raise ParseError("code_of")
    if parse_number(["ста", "двадцяти"]) != (120, 1) or parse_number(["ста", "шістдесяти"]) != (160, 1):
        raise ParseError("compound hundreds")


def build(corpus: Path, skeleton: Path) -> dict:
    self_test()
    if git_head(corpus) != CORPUS_COMMIT:
        raise SystemExit("source-of-truth HEAD is not the pinned commit")
    if git_head(skeleton) != SKELETON_COMMIT:
        raise SystemExit("skeleton HEAD is not the pinned commit")
    act = corpus / "acts" / NREG
    source_hash = sha256(act / "source.htm")
    meta = json.loads((act / "meta.json").read_text(encoding="utf-8"))
    if source_hash != SOURCE_SHA256 or meta["sha256"] != SOURCE_SHA256:
        raise SystemExit("Criminal Code source.htm hash does not match the pin")
    if meta["nreg"] != NREG or meta["edition_date"] != EDITION_DATE:
        raise SystemExit("Criminal Code meta.json does not match the pin")
    if meta["dokid"] != DOKID or meta["registration_number"] != "2341-III":
        raise SystemExit("Criminal Code registration does not match the pin")
    if meta["source_filename"] != "d82054.htm":
        raise SystemExit("Criminal Code source filename does not match the pin")
    text_path = act / "text.md"
    lines = text_path.read_text(encoding="utf-8").splitlines()
    parsed = walk(lines)
    records = [export_record(record) for record in parsed["records"]]
    check_against_skeleton(records, skeleton_groups(skeleton))
    check_corpus(records)
    return {
        "corpusCommit": CORPUS_COMMIT,
        "skeletonCommit": SKELETON_COMMIT,
        "nreg": NREG,
        "editionDate": EDITION_DATE,
        "sourceSha256": SOURCE_SHA256,
        "textSha256": sha256(text_path),
        "articleCount": parsed["headings"],
        "records": records,
        "counts": counts_of(records),
    }


def write_outputs(data: dict) -> None:
    data_path = ROOT / "data" / "community.json"
    lean_path = ROOT / "CriminalCommunity" / "Generated.lean"
    data_path.parent.mkdir(parents=True, exist_ok=True)
    lean_path.parent.mkdir(parents=True, exist_ok=True)
    data_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lean_path.write_text(emit_lean(data), encoding="utf-8")


def main() -> None:
    corpus = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_CORPUS
    skeleton = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_SKELETON
    data = build(corpus, skeleton)
    write_outputs(data)
    print(data["counts"])
    for record in data["records"]:
        low = record["low"]["num"] if record["kind"] == "range" else "-"
        print(
            f"L{record['line']} art {record['article']} p{record['part']} "
            f"#{record['index']} {record['role']} {record['kind']} {low}..{record['high']['num']} "
            f"perDay={record['perDay']}"
        )


if __name__ == "__main__":
    main()
