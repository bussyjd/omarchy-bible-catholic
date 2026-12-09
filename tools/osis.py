#!/usr/bin/env python3
"""Turn one OSIS fragment into the panel's verse shape.

The words are kept as the module wrote them. Tags are structure: notes and
cross references inside notes are dropped (as tools/usfm.py drops ``\\f`` and
``\\x``), character styles become spans, and line or paragraph marks become
the same marks the USFM reader records. Nothing here rewrites, modernizes or
re-versifies the words.
"""
from __future__ import annotations

import re
from html import unescape

from usfm import normalize

TAG = re.compile(r"<(/?)([A-Za-z0-9:_-]+)([^>]*)(/?)>", re.S)
ATTR = re.compile(r'([A-Za-z0-9:_-]+)="([^"]*)"')
PREVERSE = re.compile(
    r'<div\b[^>]*\btype="x-milestone"[^>]*\bsubType="x-preverse"[^>]*\bsID="[^"]*"[^>]*/?>',
    re.I,
)
FOOTNOTE_MARK = re.compile(r"\[\d+\]\s*$")

STYLE_CHRIST = 0
STYLE_ADD = 1
STYLE_DIVINE = 2
STYLE_ITALIC = 3
STYLE_BOLD = 5
# A few module records escape a broken closing tag into the verse text
# ("&lt;/ref&gt;"). It is markup, not a word; the surrounding words stay.
BROKEN_TAG = re.compile(r"</?ref\b[^>]*>", re.I)


def _unescape(chunk: str) -> str:
    return BROKEN_TAG.sub("", unescape(chunk))


def attrs(raw: str) -> dict[str, str]:
    return {key: value for key, value in ATTR.findall(raw)}


def content_segments(raw: str) -> list[str]:
    """Split on OSIS preverse milestones and drop segments with no words.

    Those milestones are verse boundaries. Some module records keep several
    of them inside one indexed verse; splitting recovers the boundaries the
    markup already has, without changing the words.
    """
    parts = PREVERSE.split(raw or "")
    return [part for part in parts if parse_fragment(part)[0]]


def parse_fragment(raw: str) -> tuple[str, list, list]:
    """One verse (or one milestone segment) to ``(text, marks, spans)``."""
    if not raw:
        return "", [], []
    parts: list[str] = []
    marks: list[list] = []
    spans: list[list] = []
    open_spans: dict[int, list[int]] = {}
    skip_note = 0
    in_title = False
    title_parts: list[str] = []
    title_kind = 7
    title_level = 1
    index = 0

    def at() -> int:
        return sum(len(part) for part in parts)

    while index < len(raw):
        if raw[index] != "<":
            end = raw.find("<", index)
            if end < 0:
                end = len(raw)
            chunk = _unescape(raw[index:end])
            if skip_note:
                pass
            elif in_title:
                title_parts.append(chunk)
            else:
                parts.append(chunk)
            index = end
            continue
        match = TAG.match(raw, index)
        if not match:
            if not skip_note and not in_title:
                parts.append(_unescape("<"))
            index += 1
            continue
        index = match.end()
        closing = match.group(1) == "/"
        name = match.group(2).lower()
        attr = attrs(match.group(3))
        empty = match.group(4) == "/"

        if name == "note":
            if closing:
                skip_note = max(0, skip_note - 1)
            elif not empty:
                skip_note += 1
            continue
        if skip_note:
            continue

        if name == "title":
            if closing:
                payload = normalize("".join(title_parts))[0]
                payload = FOOTNOTE_MARK.sub("", payload).strip()
                title_parts = []
                in_title = False
                if payload:
                    marks.append([at(), title_kind, title_level, payload])
            elif not empty:
                in_title = True
                title_parts = []
                kind = (attr.get("type") or "").lower()
                if kind == "psalm":
                    title_kind, title_level = 9, 2
                elif "sub" in kind:
                    title_kind, title_level = 7, 2
                else:
                    title_kind, title_level = 7, 1
            continue
        if in_title:
            continue

        if not closing and not empty and name in {"div", "p", "l"}:
            type_ = (attr.get("type") or "").lower()
            if name == "l" and attr.get("sID"):
                level = int(attr["level"]) if str(attr.get("level", "")).isdigit() else 1
                marks.append([at(), 2, level, ""])
            elif name == "p" or type_ in {"x-p", "paragraph", "x-paragraph"}:
                if name == "p" or attr.get("sID"):
                    if at():
                        marks.append([at(), 0, 0, ""])
            continue

        style = _style(name, attr)
        if style is None or empty:
            continue
        if closing:
            stack = open_spans.get(style) or []
            if stack:
                spans[stack.pop()][1] = at()
        else:
            spans.append([at(), at(), style])
            open_spans.setdefault(style, []).append(len(spans) - 1)

    body = "".join(parts)
    for stack in open_spans.values():
        for span_index in stack:
            spans[span_index][1] = len(body)
    return _finish(body, marks, spans)


def _style(name: str, attr: dict[str, str]) -> int | None:
    if name == "transchange":
        return STYLE_ADD
    if name == "divinename":
        return STYLE_DIVINE
    if name == "hi":
        kind = (attr.get("type") or "").lower()
        if kind in {"bold", "b"}:
            return STYLE_BOLD
        return STYLE_ITALIC
    if name in {"w", "q"} and (attr.get("who") or "").lower() in {"jesus", "christ"}:
        return STYLE_CHRIST
    return None


def _finish(body: str, marks: list, spans: list) -> tuple[str, list, list]:
    text, mapping = normalize(body)
    if not text:
        return "", [], []

    def map_at(offset: int) -> int:
        if offset < 0:
            return 0
        if offset >= len(mapping):
            return mapping[-1]
        return mapping[offset]

    kept_marks = [[map_at(offset), kind, level, payload] for offset, kind, level, payload in marks]
    kept_spans = []
    for start, end, style in spans:
        start, end = map_at(start), map_at(max(start, end))
        if end > start:
            kept_spans.append([start, end, style])
    return text, kept_marks, kept_spans


def merge_segments(segments: list[str]) -> tuple[str, list, list]:
    """Join milestone segments the index stored in one verse.

    A paragraph mark sits between them so the reader can break there. The
    words of each segment are not edited.
    """
    text = ""
    marks: list[list] = []
    spans: list[list] = []
    for segment in segments:
        part, part_marks, part_spans = parse_fragment(segment)
        if not part:
            continue
        if text:
            text += " "
            marks.append([len(text), 0, 0, ""])
        base = len(text)
        text += part
        for mark in part_marks:
            marks.append([mark[0] + base, mark[1], mark[2], mark[3]])
        for span in part_spans:
            spans.append([span[0] + base, span[1] + base, span[2]])
    return text, marks, spans


def book_title(raw: str) -> tuple[str, str]:
    """``(name, abbreviation)`` from the module's own book-heading title."""
    for match in re.finditer(r"<title\b([^>]*)>(.*?)</title>", raw or "", re.S | re.I):
        attr = attrs(match.group(1))
        if (attr.get("type") or "").lower() not in {"", "main"}:
            continue
        inner = re.sub(r"<[^>]+>", "", match.group(2))
        name = FOOTNOTE_MARK.sub("", normalize(unescape(inner))[0]).strip()
        short = (attr.get("short") or "").strip()
        if name:
            return name, short or name
    return "", ""


def heading_marks(raw: str) -> list[list]:
    """Section titles in a chapter-heading record, as heading marks at offset 0."""
    marks = []
    for match in re.finditer(r"<title\b([^>]*)>(.*?)</title>", raw or "", re.S | re.I):
        attr = attrs(match.group(1))
        inner = re.sub(r"<note\b[^>]*>.*?</note>", "", match.group(2), flags=re.S | re.I)
        inner = re.sub(r"<[^>]+>", "", inner)
        payload = FOOTNOTE_MARK.sub("", normalize(unescape(inner))[0]).strip()
        if not payload:
            continue
        kind = (attr.get("type") or "").lower()
        if kind == "psalm":
            marks.append([0, 9, 2, payload])
        else:
            level = 2 if "sub" in kind else 1
            marks.append([0, 7, level, payload])
    return marks
