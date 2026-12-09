"""Check a notes file (.md) for format problems the Lab would otherwise ignore silently.

Usage:  python check_notes.py notes/my_notes.md [--all]

Errors (exit code 1): headings the Lab does not recognise (their content is dropped), periods without
the Greek text, and repeated headings in one period (the later block replaces the earlier one).
Warnings: missing Morphology / Syntax / Vocabulary, catch-all Smyth sections where a specific
section exists, and Smyth numbers outside the grammar (1-3048). «Οικονόμου §N» citations (school
grammar on ebooks.edu.gr) are checked against its range (1-444) and never treated as Smyth numbers.
"""
import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

# Must stay in sync with NOTE_HEADING_RULES in studio_template.html (verify_studio.py checks this).
FIELD_RULES = [
    ("orig",      ["original", "greek text", "πρωτότυπ", "κείμεν"]),
    ("morph",     ["morpholog", "μορφολογ"]),
    ("syntax",    ["syntax", "syntact", "σύνταξ", "συντακτ"]),
    ("vocab",     ["vocab", "lexic", "semantic", "λεξιλόγ", "σημασιολογ"]),
    ("paradigms", ["paradigm", "inflect", "παραδείγμ", "κλίση", "κλίσης"]),
    ("realia",    ["realia", "historic", "cultur", "commentary", "πραγματολογ", "ιστορικ"]),
    ("rubric",    ["evaluat", "rubric", "criteria", "grading", "κριτήρι", "αξιολόγησ",
                   "reference transl", "indicative transl", "ενδεικτικές μεταφράσ", "ενδεικτική μετάφρασ"]),
    ("stageCue",  ["stage cue", "procedural", "διαδικαστ", "σκηνικ"]),
]

# Catch-all Smyth sections: each has a more specific section that should be cited instead.
CATCH_ALL = {
    240: "3rd declension in general: cite the stem class (§256–§275)",
    247: "dental stems: fine for χάρις-type nouns, otherwise §257",
    356: "voices in general (morphology)",
    417: "-μι verbs: cite §416, §418 or §420",
    419: "-μι verbs: cite §416, §418 or §420",
    588: "1st aorist passive: cite §585 (consonants before θ §587)",
    746: "-νυμι verbs: cite §418",
    1099: "article in general: §1107, §1121, §1154, §1171",
    1289: "genitive in general",
    1295: "genitive with nouns in general: §1331, §1304 …",
    1306: "partitive genitive in general: §1315 or the verb class (§1343–§1356)",
    1341: "genitive with verbs in general: §1343–§1356",
    1450: "dative in general",
    1551: "accusative in general: direct object §1553",
    1636: "prepositions in general: the preposition's own section (§1684–§1700)",
    1703: "active voice in general: §1709, §1711",
    1742: "passive in general: §1746, §1748, §1752; ὑπό + agent §1493",
    1760: "moods in general",
    1850: "tenses in general",
    1967: "infinitive in general: §1972–§2025",
    2039: "participle in general",
    2054: "circumstantial participle in general: §2061–§2070",
    2280: "conditions in general: §2298, §2302, §2323, §2329",
    2589: "indirect discourse in general: §2577, §2615, §2619, §2017, §2018",
    2771: "particles in general: the particle's own section (ἀλλά §2775, γάρ §2803, δέ §2834, οὖν §2955 …)",
}
SMYTH_MAX = 3048
OIKONOMOU_MAX = 444
OIKONOMOU_REF = re.compile(r"Οικονόμου\s*,?\s*§§?\s*(\d+(?:\s*[,–\-]\s*(?:§§?\s*)?\d+)*)")


def classify(heading: str):
    h = heading.strip().lower()
    for field, needles in FIELD_RULES:
        if any(n in h for n in needles):
            return field
    return None


def check(md_text: str):
    """Return (errors, warnings, stats). Each finding is (line_no, location, message)."""
    errors, warnings = [], []
    stats = {"sections": 0, "periods": 0, "no_rubric": 0}
    section = period = None
    fields = {}          # field -> first line number, for the current period
    period_line = 0

    def close_period():
        if period is None:
            return
        loc = period
        if "orig" not in fields:
            errors.append((period_line, loc, "no Greek text heading (Πρωτότυπο / Original Text): the Lab skips this period"))
        for f, label in (("morph", "Μορφολογία / Morphology"), ("syntax", "Σύνταξη / Syntax"), ("vocab", "Λεξιλόγιο / Vocabulary")):
            if f not in fields:
                warnings.append((period_line, loc, f"no {label} block"))
        if "rubric" not in fields:
            stats["no_rubric"] += 1

    for ln, line in enumerate(md_text.splitlines(), 1):
        m = re.match(r"^(#{2,4})\s+(.+?)\s*$", line)
        if m:
            level, title = len(m.group(1)), m.group(2)
            if level == 2:
                close_period()
                section, period, fields = title, None, {}
                stats["sections"] += 1
            elif level == 3:
                close_period()
                period, fields, period_line = title, {}, ln
                stats["periods"] += 1
            else:  # level 4: a notes block inside a period
                loc = period or section or "(before the first period)"
                field = classify(title)
                if field is None:
                    errors.append((ln, loc, f"unrecognised heading «{title}»: the Lab ignores this block"))
                elif field != "rubric" and field in fields:
                    errors.append((ln, loc, f"second «{title}» block (line {fields[field]} has one already): only the last is kept"))
                else:
                    fields.setdefault(field, ln)
            continue
        loc = period or section or "(header)"
        # «Οικονόμου §N» cites the school grammar (§1–444), not Smyth: check its range, then drop it.
        for m in OIKONOMOU_REF.finditer(line):
            for num in re.findall(r"\d+", m.group(1)):
                if not 1 <= int(num) <= OIKONOMOU_MAX:
                    warnings.append((ln, loc, f"Οικονόμου §{num} is outside the grammar (1–{OIKONOMOU_MAX})"))
        line = OIKONOMOU_REF.sub("", line)
        for num in re.findall(r"§§?\s*(\d+)", line):
            n = int(num)
            if n < 1 or n > SMYTH_MAX:
                warnings.append((ln, loc, f"§{n} is outside Smyth (1–{SMYTH_MAX})"))
            elif n in CATCH_ALL:
                warnings.append((ln, loc, f"§{n} is a catch-all section — {CATCH_ALL[n]}"))
    close_period()
    return errors, warnings, stats


def report(findings, title, show_all, limit=15):
    if not findings:
        return
    print(f"\n{title} ({len(findings)}):")
    catch = defaultdict(int)
    shown = 0
    for ln, loc, msg in findings:
        if msg.startswith("§") and "catch-all" in msg and not show_all:
            catch[msg] += 1
            continue
        if show_all or shown < limit:
            print(f"  line {ln} [{loc}]: {msg}")
        shown += 1
    if shown > limit and not show_all:
        print(f"  … {shown - limit} more (use --all to list every line)")
    if catch:
        print("  Catch-all Smyth sections (count — use --all for every line):")
        for msg, count in sorted(catch.items(), key=lambda x: -x[1]):
            print(f"    {count:4d} × {msg}")


def main():
    ap = argparse.ArgumentParser(description="Check a notes file for format problems.")
    ap.add_argument("notes_md")
    ap.add_argument("--all", action="store_true", help="list every finding instead of a summary")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    text = Path(args.notes_md).read_text(encoding="utf-8")
    errors, warnings, stats = check(text)
    print(f"{args.notes_md}: {stats['sections']} sections, {stats['periods']} periods"
          f" ({stats['no_rubric']} without hidden criteria)")
    report(errors, "Errors", args.all)
    report(warnings, "Warnings", args.all)
    print(f"\n{len(errors)} error(s), {len(warnings)} warning(s).")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
