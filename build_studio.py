import argparse
import json
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent
TEMPLATE = BASE / "studio_template.html"

SMYTH_MORPH_INDEX = """H. W. Smyth, A Greek Grammar for Colleges — Inflection & Phonology (Perseus — cite as Smyth §):
- Phonology & Accent: crasis §62 · elision §70 · enclitics & accentuation §181.
- Noun Declensions: 1st declension §211 · 2nd declension §228 · 3rd declension general §240 (dental stems §247) · irregular nouns §285.
- Adjectives, Participles & Comparison: contract adjectives §290 · participle declension (-nt-) §301 (1st aorist -as, -asa, -an §306) · comparison (-teros/-tatos §313 · irregular comparison §319).
- Pronouns & Adverbs: personal §325 · reflexive §329 · possessive §330 · reciprocal §331 · demonstrative §333 · interrogative/indefinite (τίς/τις) §334 · relative (ὅς, ὅστις) §338 · correlative pronouns §340 · correlative adverbs §346.
- Verbs (-ω conjugation): voices §356 · paradigm tables of λύω / λύομαι §383 · contract verbs (-άω, -έω, -όω) §385 · augment §429 · reduplication §439 · pluperfect §444 · stems in -αυ- §520 · liquid/nasal stems §535 · Doric future §540 · 1st aorist §542 · 2nd aorist §548 · 1st aorist passive §588 · thematic verbs & 2nd aorist §603 · middle endings (-ῃ/-ει) §628 · root 2nd aorists (ἔβην, ἔγνων, ἑάλων, etc.) §687 · perfect middle participle §716 · future middle with passive sense §809.
- Verbs (-μι conjugation & irregular): τίθημι, ἵστημι, δίδωμι §§416–419 · verbs in -νυμι §746 · ἑστήκω/ἑστῶ §763 · εἰμί §768 · εἶμι §773 · ἵημι §777 · φημί §783 (οὔ φημι / φάσκω §787) · οἶδα §794."""

SMYTH_SYNTAX_INDEX = """H. W. Smyth, A Greek Grammar for Colleges — Syntax (Perseus — cite as Smyth §):
- Agreement, Article & Pronouns: neuter plural subject with singular verb §958 · article general §1099 · possessive article §1121 · pronouns §1190.
- Cases & Prepositions: genitive general §1289 · genitive with nouns §1295 · partitive genitive §1306 · partitive genitive with verbs §1341 · genitive with verbs of beginning/touching §1345 · genitive of value/price §1372 · genitive of charge/penalty (forensic verbs) §1375 · genitive of separation §1392 · dative general §1450 · dative of possession §1476 · dative of interest/advantage §1481 · ethical dative §1486 · instrumental dative §1503 · accusative general §1551 · cognate accusative §1563 · accusative of respect §1600 · predicate accusative §1613 · prepositions §1636.
- Voice, Moods & Tenses: active §1703 · middle §1713 · passive §1742 · moods general §1760 · potential optative §1824 · tenses general §1850.
- Infinitive: general §1967 · subject of infinitive (same/different subject) §1972 · infinitive as subject (impersonal verbs) §1984 · complementary/object infinitive §1989 · articular infinitive §2025.
- Participle: general §2039 · attributive §2049 · circumstantial §2054 · future participle of purpose §2065 · genitive absolute §2070 · ὡς + participle (alleged/subjective cause) §2086 · supplementary participle §§2088–2090 (with verbs of knowing/showing §2106).
- Subordinate Clauses & Indirect Discourse: prolepsis §2182 · purpose clauses §2193 · clauses of fearing §2221 · causal clauses §2240 · result clauses §2249 · conditional sentences general §2280 · contrary-to-fact conditions §2302 · temporal clauses §2383 · relative clauses §2488 · attraction of relative §2522 · declarative ὅτι/ὡς clauses §2577 · indirect discourse §2589 · optative of indirect discourse §2619 · indirect questions §2663.
- Negatives, Particles & Figures: negatives οὐ/μή §2688 · particles/conjunctions §2771 · anacoluthon §3004 · litotes §3032 · zeugma §3048."""


# Must stay in sync with NOTE_HEADING_RULES / stripHiddenRubrics() in studio_template.html
RUBRIC_NEEDLES = ("evaluat", "rubric", "criteria", "grading", "κριτήρι", "αξιολόγησ")
EARLIER_FIELD_NEEDLES = (
    "original", "greek text", "πρωτότυπ", "κείμεν",
    "morpholog", "μορφολογ",
    "syntax", "syntact", "σύνταξ", "συντακτ",
    "vocab", "lexic", "semantic", "λεξιλόγ", "σημασιολογ",
    "paradigm", "inflect", "παραδείγμ", "κλίση",
    "realia", "historic", "cultur", "commentary", "πραγματολογ", "ιστορικ",
)


def is_rubric_heading(heading: str) -> bool:
    h = heading.strip().lower()
    if any(n in h for n in EARLIER_FIELD_NEEDLES):
        return False
    return any(n in h for n in RUBRIC_NEEDLES)


def strip_hidden_rubrics(md_text: str) -> str:
    """Drop every hidden Evaluation Criteria block (answer-free student package)."""
    out, skip_level = [], 0
    for line in md_text.splitlines():
        m = re.match(r"^(#{1,6})\s+(.+?)\s*$", line)
        if m:
            level = len(m.group(1))
            if skip_level and level <= skip_level:
                skip_level = 0
            if not skip_level and level >= 3 and is_rubric_heading(m.group(2)):
                skip_level = level
                continue
        if not skip_level:
            out.append(line)
    return "\n".join(out)


def safe_json_for_script(obj) -> str:
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def build_html(md_text: str, out_path: Path):
    tpl = TEMPLATE.read_text(encoding="utf-8")
    html = (
        tpl
        .replace("__EMBEDDED_WORK_MD_JSON__", safe_json_for_script(md_text))
        .replace("__SMYTH_MORPH_INDEX_JSON__", safe_json_for_script(SMYTH_MORPH_INDEX))
        .replace("__SMYTH_SYNTAX_INDEX_JSON__", safe_json_for_script(SMYTH_SYNTAX_INDEX))
    )
    out_path.write_text(html, encoding="utf-8")
    print(f"Built {out_path} ({out_path.stat().st_size / 1024:.1f} KB)")


def main():
    parser = argparse.ArgumentParser(
        description="Build standalone Ancient Greek TranslAItion Lab HTML packages."
    )
    parser.add_argument(
        "notes_md",
        nargs="?",
        help="Optional path to a Markdown (.md) notes file to embed in a standalone student HTML.",
    )
    parser.add_argument("-o", "--out", help="Output .html file path.")
    parser.add_argument(
        "--no-answers",
        action="store_true",
        help="Leave out the hidden Evaluation Criteria (reference translations) so they cannot be read from the page source.",
    )
    parser.add_argument(
        "--empty",
        action="store_true",
        help="Build only the blank lab shell with no preloaded text.",
    )
    args = parser.parse_args()

    if args.empty:
        out_p = Path(args.out) if args.out else (BASE / "ag_translaition_lab_empty.html")
        build_html("", out_p)
        return

    if args.notes_md:
        src = Path(args.notes_md)
        md_text = src.read_text(encoding="utf-8")
        if args.no_answers:
            md_text = strip_hidden_rubrics(md_text)
        out_p = Path(args.out) if args.out else (BASE / f"{src.stem}_translaition_lab.html")
        build_html(md_text, out_p)
        return

    # Default public build: index.html (for GitHub Pages) + blank standalone shell
    build_html("", BASE / "index.html")
    build_html("", BASE / "ag_translaition_lab_empty.html")


if __name__ == "__main__":
    main()
