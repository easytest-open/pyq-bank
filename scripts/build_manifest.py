#!/usr/bin/env python3
"""Validate EasyTest Open PYQ Bank data files and build manifest.json.

Usage:
  python scripts/build_manifest.py          # Validate and write manifest.json
  python scripts/build_manifest.py --check  # Validate and verify manifest.json is up to date
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
CHAPTERS_INDEX = DATA_DIR / "chapters.json"
FLASHCARDS_FILE = ROOT / "flashcards" / "starter_decks.json"
MANIFEST_FILE = ROOT / "manifest.json"

ALLOWED_EXAMS = {"neet_ug", "jee_main", "kcet", "comedk", "mht_cet"}
ALLOWED_SUBJECTS = {"Physics", "Chemistry", "Mathematics", "Biology"}
ALLOWED_TYPES = {"SINGLE_MCQ", "NUMERICAL", "MATCH_FOLLOWING"}
ALLOWED_DIFFS = {"EASY", "MODERATE", "TOUGH"}

UNSAFE_SVG_RE = re.compile(
    r"(<script\b|<foreignObject\b|\bon[a-z]+\s*=|javascript:|<image\b[^>]*href\s*=\s*['\"]https?:)",
    re.IGNORECASE,
)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def validate_svg(svg: str, ctx: str, errors: list[str]) -> None:
    if not svg:
        return
    stripped = svg.strip()
    if not stripped.startswith("<svg") or not stripped.endswith("</svg>"):
        errors.append(f"{ctx}: diagramSvg must start with <svg and end with </svg>")
        return
    if UNSAFE_SVG_RE.search(stripped):
        errors.append(f"{ctx}: diagramSvg contains forbidden/unsafe content")


def main() -> int:
    check_only = "--check" in sys.argv
    errors: list[str] = []

    if not CHAPTERS_INDEX.exists():
        errors.append(f"Missing {CHAPTERS_INDEX.relative_to(ROOT)}")
        print("\n".join(errors), file=sys.stderr)
        return 1

    chapters_index = json.loads(CHAPTERS_INDEX.read_text(encoding="utf-8"))
    chapter_map: dict[str, dict] = {}
    for ch in chapters_index:
        cid = ch.get("id", "")
        if not cid or cid in chapter_map:
            errors.append(f"chapters.json: invalid or duplicate chapter id '{cid}'")
            continue
        if ch.get("examId") not in ALLOWED_EXAMS:
            errors.append(f"chapters.json [{cid}]: invalid examId '{ch.get('examId')}'")
        if ch.get("subject") not in ALLOWED_SUBJECTS:
            errors.append(f"chapters.json [{cid}]: invalid subject '{ch.get('subject')}'")
        chapter_map[cid] = ch

    seen_qids: set[str] = set()
    chapter_entries: list[dict] = []
    total_questions = 0

    for path in sorted(DATA_DIR.rglob("*.json")):
        if path == CHAPTERS_INDEX:
            continue
        rel = path.relative_to(ROOT).as_posix()
        try:
            items = json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"{rel}: invalid JSON ({exc})")
            continue
        if not isinstance(items, list) or not items:
            errors.append(f"{rel}: expected non-empty JSON array")
            continue

        file_cids: set[str] = set()
        years: list[int] = []
        topic_counts: dict[str, int] = {}
        diff_counts = {"EASY": 0, "MODERATE": 0, "TOUGH": 0}
        svg_count = 0

        for idx, q in enumerate(items, start=1):
            ctx = f"{rel}#{idx}"
            qid = q.get("id", "")
            if not qid or qid in seen_qids:
                errors.append(f"{ctx}: missing or duplicate question id '{qid}'")
                continue
            seen_qids.add(qid)

            cid = q.get("chapterId", "")
            if cid not in chapter_map:
                errors.append(f"{ctx} ({qid}): unknown chapterId '{cid}' (not in data/chapters.json)")
            file_cids.add(cid)

            if q.get("examId") not in ALLOWED_EXAMS:
                errors.append(f"{ctx} ({qid}): invalid examId '{q.get('examId')}'")
            if q.get("subject") not in ALLOWED_SUBJECTS:
                errors.append(f"{ctx} ({qid}): invalid subject '{q.get('subject')}'")
            qtype = q.get("questionType")
            if qtype not in ALLOWED_TYPES:
                errors.append(f"{ctx} ({qid}): invalid questionType '{qtype}'")
            diff = q.get("difficulty")
            if diff not in ALLOWED_DIFFS:
                errors.append(f"{ctx} ({qid}): invalid difficulty '{diff}'")
            else:
                diff_counts[diff] += 1

            year = q.get("year")
            if not isinstance(year, int) or year < 1988 or year > 2035:
                errors.append(f"{ctx} ({qid}): year out of range 1988..2035 ({year!r})")
            else:
                years.append(year)

            if not str(q.get("prompt", "")).strip():
                errors.append(f"{ctx} ({qid}): empty prompt")

            has_svg = False
            if q.get("diagramSvg"):
                validate_svg(str(q["diagramSvg"]), f"{ctx} ({qid})", errors)
                has_svg = True

            opts = q.get("options") or []
            if qtype in ("SINGLE_MCQ", "MATCH_FOLLOWING"):
                if len(opts) < 2:
                    errors.append(f"{ctx} ({qid}): expected >=2 options")
                opt_keys = {str(o.get("key", "")).strip() for o in opts}
                ans = str(q.get("correctAnswer", "")).strip()
                if ans not in opt_keys:
                    errors.append(f"{ctx} ({qid}): correctAnswer '{ans}' not in options {sorted(opt_keys)}")
                for o in opts:
                    if o.get("diagramSvg"):
                        validate_svg(str(o["diagramSvg"]), f"{ctx} ({qid}) opt {o.get('key')}", errors)
                        has_svg = True
            elif not str(q.get("correctAnswer", "")).strip():
                errors.append(f"{ctx} ({qid}): missing numerical correctAnswer")

            if has_svg:
                svg_count += 1

            topic = str(q.get("topic") or "General")
            topic_counts[topic] = topic_counts.get(topic, 0) + 1

        if len(file_cids) != 1:
            errors.append(f"{rel}: expected exactly 1 chapterId per file, got {sorted(file_cids)}")
            continue

        cid = next(iter(file_cids))
        ch_meta = chapter_map[cid]
        chapter_entries.append(
            {
                "chapterId": cid,
                "examId": ch_meta["examId"],
                "subject": ch_meta["subject"],
                "classLevel": ch_meta["classLevel"],
                "name": ch_meta["name"],
                "path": rel,
                "sha256": sha256_file(path),
                "questionCount": len(items),
                "yearMin": min(years) if years else None,
                "yearMax": max(years) if years else None,
                "svgCount": svg_count,
                "difficultyCounts": diff_counts,
                "sizeBytes": path.stat().st_size,
            }
        )
        total_questions += len(items)

    # Validate flashcards
    fc_hash = ""
    fc_deck_count = 0
    fc_card_count = 0
    if FLASHCARDS_FILE.exists():
        fc_data = json.loads(FLASHCARDS_FILE.read_text(encoding="utf-8"))
        decks = fc_data.get("decks", [])
        cards = fc_data.get("cards", [])
        deck_ids: set[str] = set()
        for d in decks:
            did = d.get("id", "")
            if not did or did in deck_ids:
                errors.append(f"flashcards: invalid or duplicate deck id '{did}'")
            deck_ids.add(did)
        card_ids: set[str] = set()
        for c in cards:
            cid = c.get("id", "")
            if not cid or cid in card_ids:
                errors.append(f"flashcards: invalid or duplicate card id '{cid}'")
            card_ids.add(cid)
            if c.get("deckId") not in deck_ids:
                errors.append(f"flashcards ({cid}): unknown deckId '{c.get('deckId')}'")
        fc_hash = sha256_file(FLASHCARDS_FILE)
        fc_deck_count = len(decks)
        fc_card_count = len(cards)
    else:
        errors.append(f"Missing {FLASHCARDS_FILE.relative_to(ROOT)}")

    if errors:
        print(f"VALIDATION FAILED ({len(errors)} errors):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    chapter_entries.sort(key=lambda e: (e["examId"], e["subject"], chapter_map[e["chapterId"]].get("orderIdx", 999)))

    manifest = {
        "schemaVersion": 1,
        "repo": "easytest-open/pyq-bank",
        "chaptersIndexPath": "data/chapters.json",
        "chaptersIndexSha256": sha256_file(CHAPTERS_INDEX),
        "chaptersIndexCount": len(chapters_index),
        "flashcardsPath": "flashcards/starter_decks.json",
        "flashcardsSha256": fc_hash,
        "flashcardsDeckCount": fc_deck_count,
        "flashcardsCardCount": fc_card_count,
        "totalQuestions": total_questions,
        "chapters": chapter_entries,
    }

    rendered = json.dumps(manifest, indent=2, ensure_ascii=False) + "\n"
    if check_only:
        if not MANIFEST_FILE.exists() or MANIFEST_FILE.read_text(encoding="utf-8") != rendered:
            print("ERROR: manifest.json is out of date. Run: python scripts/build_manifest.py", file=sys.stderr)
            return 1
        print(f"OK: {len(chapter_entries)} chapter files ({total_questions} Qs), {len(chapters_index)} indexed chapters, {fc_deck_count} decks ({fc_card_count} cards). manifest.json up to date.")
        return 0

    MANIFEST_FILE.write_text(rendered, encoding="utf-8")
    print(f"WROTE manifest.json: {len(chapter_entries)} chapter files ({total_questions} Qs), {len(chapters_index)} indexed chapters, {fc_deck_count} decks ({fc_card_count} cards).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
