#!/usr/bin/env python3
"""ad-angle-mill — ten ads, and every claim is a sentence from the page."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REQUIRED = 10
VISIBLE_DEFAULT = 125
GUARDED = ("best", "guaranteed", "miracle", "cure", "risk-free", "number one", "#1")


def fold(text: str) -> str:
    return text.casefold().replace("’", "'").replace("`", "'")


def bare(text: str) -> str:
    return re.sub(r"\s+", " ", fold(text).strip(" .!?")).strip()


def page_sentences(page: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+", page.strip())
    cleaned = []
    for part in parts:
        sentence = bare(part)
        if sentence:
            cleaned.append(sentence)
    return cleaned


def is_page_sentence(claim: str, page: str) -> bool:
    return bare(claim) in page_sentences(page)


def numerals(text: str) -> list[str]:
    return re.findall(r"\d+(?:\.\d+)?", text)


def has_guard(text: str, phrase: str) -> bool:
    if phrase.startswith("#"):
        return phrase in fold(text)
    return re.search(rf"\b{re.escape(phrase)}\b", fold(text)) is not None


def check(packet: dict) -> dict:
    page = packet.get("page")
    angles = packet.get("angles")
    if not isinstance(page, str) or len(page.strip()) < 20:
        raise ValueError("page text required")
    if not isinstance(angles, list):
        raise ValueError("angles required")
    limit = packet.get("visible_limit", VISIBLE_DEFAULT)
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError("visible_limit must be a positive number of characters")
    violations: list[str] = []
    if len(angles) != REQUIRED:
        violations.append("expected 10 angles")
    page_numbers = set(numerals(page))
    kept = []
    rejected = []
    seen_hooks: set[str] = set()
    for index, angle in enumerate(angles, start=1):
        reasons: list[str] = []
        if not isinstance(angle, dict):
            rejected.append({"index": index, "reasons": ["angle must be an object"]})
            violations.append(f"angle {index} must be an object")
            continue
        hook = str(angle.get("hook", "")).strip()
        proof = str(angle.get("proof", "")).strip()
        objection = str(angle.get("objection", "")).strip()
        primary = str(angle.get("primary", "")).strip()
        claims = angle.get("claims")
        if not hook:
            reasons.append("hook required")
        elif fold(hook) in seen_hooks:
            reasons.append("duplicate hook")
        if not objection:
            reasons.append("objection required")
        if not primary:
            reasons.append("primary required")
        elif len(primary) > limit:
            reasons.append("primary is over the visible limit")
        if not proof or not is_page_sentence(proof, page):
            reasons.append("proof is not a sentence from the page")
        if not isinstance(claims, list) or not claims:
            reasons.append("claim is not a sentence from the page")
        else:
            for claim in claims:
                if not isinstance(claim, str) or not is_page_sentence(claim, page):
                    reasons.append("claim is not a sentence from the page")
                    break
        for field in (hook, objection, primary):
            for number in numerals(field):
                if number not in page_numbers:
                    reasons.append("ad adds a number that is not on the page")
                    break
        for field in (hook, objection, primary):
            for phrase in GUARDED:
                if has_guard(field, phrase) and not has_guard(page, phrase):
                    reasons.append("ad adds a promise that is not on the page")
                    break
        if hook:
            seen_hooks.add(fold(hook))
        if reasons:
            rejected.append({"index": index, "reasons": reasons})
            violations.extend(f"angle {index}: {reason}" for reason in reasons)
            continue
        kept.append({
            "hook": hook,
            "proof": proof,
            "objection": objection,
            "primary": primary,
            "claims": claims,
            "primary_chars": len(primary),
        })
    passed = not violations and len(kept) == REQUIRED
    return {
        "pass": passed,
        "visible_limit": limit,
        "angles": kept,
        "rejected": rejected,
        "violations": [] if passed else violations or ["expected 10 angles"],
    }


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) != 2 or argv[0] != "check":
        payload = {"pass": False, "violations": ["usage: angles.py check <angles.json>"]}
        json.dump(payload, sys.stdout, indent=2)
        sys.stdout.write("\n")
        return 2
    path = Path(argv[1])
    try:
        packet = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        payload = {"pass": False, "violations": [f"could not read {path.name}: {exc}"]}
        json.dump(payload, sys.stdout, indent=2)
        sys.stdout.write("\n")
        return 2
    if not isinstance(packet, dict):
        payload = {"pass": False, "violations": ["expected a JSON object"]}
        json.dump(payload, sys.stdout, indent=2)
        sys.stdout.write("\n")
        return 2
    try:
        result = check(packet)
    except ValueError as exc:
        result = {"pass": False, "violations": [str(exc)]}
        json.dump(result, sys.stdout, indent=2)
        sys.stdout.write("\n")
        return 1
    json.dump(result, sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
