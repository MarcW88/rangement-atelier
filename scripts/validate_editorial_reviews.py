"""Check that each new or revised Atelier article has a versioned review."""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = "6182ec01072f699548fc2aa9c04c37df6382ea11"
STEPS = (
    "intention",
    "preuves",
    "brief_et_plan",
    "redaction",
    "fact-check",
    "humanizer",
    "general-writing",
    "anti-ai-slop",
    "maillage",
    "seo-et-qa",
    "revue-finale",
)
WORKFLOWS = {
    "guide": "guide-content-workflow",
    "comparison": "comparison-content-workflow",
    "usage": "usage-content-workflow",
    "brand": "brand-content-workflow",
    "model": "brand-content-workflow",
    "deal": "deal-content-workflow",
    "trust": "trust-content-workflow",
    "home": "content-and-copy",
    "hub": "content-and-copy",
    "shop": "content-and-copy",
}


def read_base(path):
    return subprocess.check_output(
        ["git", "show", f"{BASELINE}:{path}"], cwd=ROOT
    )


def article_path(page):
    name = page["article"]
    if not isinstance(name, str) or not name or any(
        not (char.isascii() and (char.isalnum() or char == "-")) for char in name
    ):
        raise ValueError(f"Nom de source éditoriale invalide : {name!r}")
    return f".content/pages/{name}.html"


def fingerprint(route, page, source):
    metadata = json.dumps([route, page], sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(metadata.encode("utf-8") + b"\0" + source).hexdigest()


def errors_for_review(route, page, source_hash):
    stem = page["article"]
    brief = ROOT / ".content" / "briefs" / f"{stem}.md"
    report = ROOT / ".content" / "reviews" / f"{stem}.md"
    receipt = report.with_suffix(".checks.json")
    errors = [f"{p.relative_to(ROOT)} absent ou vide" for p in (brief, report)
              if not p.is_file() or not p.read_text(encoding="utf-8").strip()]
    if not receipt.is_file():
        return errors + [f"{receipt.relative_to(ROOT)} absent"]
    try:
        review = json.loads(receipt.read_text(encoding="utf-8"))
    except (ValueError, OSError) as exc:
        return errors + [f"rapport structuré illisible : {exc}"]
    if not isinstance(review, dict):
        return errors + ["rapport structuré invalide"]
    expected = {
        "url": route,
        "sha256": source_hash,
        "workflow": WORKFLOWS[page["section"]],
        "decision": "READY_FOR_HUMAN_VALIDATION",
    }
    errors.extend(f"{key} attendu : {value}" for key, value in expected.items()
                  if review.get(key) != value)
    steps = review.get("steps", {})
    if not isinstance(steps, dict):
        return errors + ["steps doit contenir les constats par étape"]
    for step in STEPS:
        note = steps.get(step)
        if not isinstance(note, str) or not note.strip():
            errors.append(f"{step} : constat ou correction manquant")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fingerprint", metavar="URL")
    args = parser.parse_args()
    pages = json.loads((ROOT / "atelier-pages.json").read_text(encoding="utf-8"))
    if args.fingerprint:
        page = pages.get(args.fingerprint)
        if not page or "article" not in page:
            parser.error("URL sans source éditoriale")
        print(fingerprint(args.fingerprint, page, (ROOT / article_path(page)).read_bytes()))
        return

    base_pages = json.loads(read_base("atelier-pages.json"))
    failed = False
    checked = 0
    for route, page in pages.items():
        if "article" not in page:
            if page != base_pages.get(route):
                print(f"{route} : source éditoriale manquante dans article")
                failed = True
            continue
        path = article_path(page)
        source = (ROOT / path).read_bytes()
        receipt = ROOT / ".content" / "reviews" / f'{page["article"]}.checks.json'
        if page == base_pages.get(route) and not receipt.exists() and source == read_base(path):
            continue
        checked += 1
        errors = errors_for_review(route, page, fingerprint(route, page, source))
        for error in errors:
            print(f"{route} : {error}")
        failed |= bool(errors)
    print(f"{checked} revue(s) de page nouvelle, révisée ou enregistrée contrôlée(s).")
    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()
