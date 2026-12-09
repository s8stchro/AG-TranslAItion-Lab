import argparse
import json
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent
TEMPLATE = BASE / "studio_template.html"

SMYTH_MORPH_INDEX = """H. W. Smyth, A Greek Grammar for Colleges — Inflection & Phonology (Perseus — cite as Smyth §):
Always cite the most specific section below that fits the form.
- Phonology & Accent: crasis §62 · elision §70 · enclitics §181.
- 1st & 2nd Declension: 1st declension (ᾱ-stems) §211 · 1st-declension masculines (-ᾱς, -ης) §222 · 2nd declension (nouns) §228.
- 3rd Declension: palatal/labial stems (φύλαξ) §256 · dental stems (ἐλπίς, χάρις, παῖς) §257 · neuter τ-stems (σῶμα) §258 · liquid/nasal stems (ῥήτωρ, ἀγών) §259 · πατήρ, ἀνήρ §262 · σ-stems (γένος, τεῖχος) §263 · proper names in -ης (Σωκράτης) §264 · -κλῆς, δέος §265 · ι/υ-stems (πόλις, ἄστυ) §268 · -εύς, ναῦς §275 · irregular nouns §285.
- Adjectives & Participles: -ος adjectives (ἀγαθός, ἄξιος) §287 · contract adjectives §290 · -ης adjectives (ἀληθής) §292 · -ων adjectives & comparatives §293 · ἡδύς §297 · πᾶς §299 · participles (-ντ-) §301 (-ᾱς, -ᾱσα, -αν §306) · μέγας, πολύς §311 · comparison -τερος/-τατος §313 (ο > ω §314) · irregular comparison §319 · numerals §347 · εἷς, οὐδείς §349.
- Pronouns: personal §325 · reflexive §329 · possessive §330 · reciprocal §331 · demonstrative §333 · τίς/τις §334 · ἄλλος §335 · ἕτερος, ἕκαστος §337 · relative ὅς §338 · ὅστις §339 · correlative pronouns §340.
- Adverbs: origin §341 · other endings §344 · comparison §345 · correlative adverbs §346.
- Verbs (-ω conjugation): paradigms of λύω/λύομαι §383 · contract verbs §385 (-αω with η: χρῶμαι, ζῶ §394) · syllabic augment §429 (εἰ- §431) · temporal augment §435 · augment in compounds §450 · reduplication §439 (consonant §440, vowel §442) · pluperfect §444 · Attic reduplication §446 · liquid future §535 · Attic future §538 · Doric future §540 · 1st aorist §542 · liquid aorist §544 · 2nd aorist §548 · 1st aorist passive §585 (consonants before θ §587) · future passive §589 · middle endings -ῃ/-ει §628 · root 2nd aorists (ἔβην, ἔγνων, ἑάλων) §687 · perfect middle participle §716 · future middle with passive sense §809 · passive deponents §811.
- Verbs (-μι conjugation & irregular): τίθημι, ἵστημι, δίδωμι §416 · -νυμι verbs §418 · ἵστημι synopsis §420 · κ-aorists (ἔθηκα, ἔδωκα) §755 · ἑστήκω §763 · εἰμί §768 · εἶμι §773 · ἵημι §777 · φημί §783 (οὔ φημι, φάσκω §787) · κεῖμαι §791 · χρή §793 · οἶδα §794."""

SMYTH_SYNTAX_INDEX = """H. W. Smyth, A Greek Grammar for Colleges — Syntax (Perseus — cite as Smyth §):
Always cite the most specific section below that fits the construction.
- Agreement & Article: neuter plural subject with singular verb §958 · ὁ μέν … ὁ δέ §1107 · article as possessive §1121 · attributive position §1154 · predicate position (οὗτος, ἐκεῖνος, ἀμφότεροι) §1171.
- Pronouns: possessive pronoun with article §1182 · direct reflexive §1218 · indirect reflexive §1225 · οὗτος/ἐκεῖνος §1240 · τις with adjectives/numerals §1268.
- Genitive: predicate genitive of characteristic §1304 · partitive with comparatives/superlatives §1315 · objective genitive §1331 · verbs of sharing §1343 · touching/beginning §1345 · desiring §1349 · reaching/obtaining §1350 · remembering/caring §1356 · price/value §1372 · judicial action §1375 · accusing (κατα- compounds) §1385 · separation §1392 · with adjectives: value §1424 · accountability (αἴτιος) §1425 · separation §1427 · comparison §1431 · ὑπό + agent §1493 · genitive absolute §2070.
- Dative: benefit/harm/anger §1461 · obey/trust/command §1464 · impersonals (δεῖ, μέτεστι) §1467 · indirect object §1469 · possessor §1476 · ethical §1486 · agent (perfect passive, -τέος) §1488 · person judging (δοκεῖ μοι) §1496 · with adjectives §1499 (ὁ αὐτός §1500) · instrument/means §1503 · χρῆσθαι §1509 · cause §1517 · association §1523 · accompanying circumstance/manner §1527 · with compound verbs §1545.
- Accusative: direct object §1553 · cognate §1564 · neuter internal object §1573 · respect §1600 · degree (μέγα, πολύ) §1609 · πρῶτον, τὸ νῦν §1611 · predicate accusative §1613 · two accusatives (do/say to) §1622 · two accusatives (ask, deprive, teach) §1628.
- Prepositions: ἀπό §1684 · διά §1685 · εἰς §1686 · ἐν §1687 · ἐκ §1688 · ἐπί §1689 · κατά §1690 · μετά §1691 · παρά §1692 · περί §1693 · πρός §1695 · ὑπέρ §1697 · ὑπό §1698 · improper prepositions (ἕνεκα, πλήν) §1700.
- Voice: intransitive active §1709 · causative active §1711 · direct middle §1717 · indirect middle §1719 · ποιεῖσθαι + noun §1722 · causative middle §1725 · impersonal passive §1746 · retained accusative §1748 · πάσχω etc. as passive §1752.
- Moods & Tenses: past potential indicative §1784 · ἐβουλόμην ἄν §1789 · hortatory subjunctive §1797 · prohibitive subjunctive §1800 · potential optative §1824 · infinitive/participle with ἄν §1845 · imperative aspect §1864 · hoping/promising + infinitive §1868 · present of general truth §1877 · ἥκω, οἴχομαι §1886 · conative imperfect §1895 · aorist §1923 · ingressive aorist §1924 · perfect with present meaning §1946 · μέλλω §1959.
- Infinitive: subject in accusative §1972 · same subject omitted §1973 · personal δοκῶ §1983 · as subject (impersonals) §1984 · object infinitive §1989 · verbs of will (κελεύω, ἀξιόω) §1991 · ability/necessity §2000 · with adjectives/nouns §2001 · purpose §2008 · verbs of saying §2017 · verbs of thinking §2018 · articular infinitive §2025.
- Participle: attributive §2049 · circumstantial of time §2061 · manner §2062 · means §2063 · cause §2064 · purpose (future) §2065 · concession §2066 (καίπερ, ὅμως §2082) · condition §2067 · attendant circumstance §2068 · ὡς + participle §2086 · ὥσπερ + participle §2087 · supplementary §2088 · τυγχάνω, λανθάνω, φθάνω §2096 · beginning/ceasing §2098 · knowing/showing §2106 · δῆλός εἰμι §2107 · perception §2110.
- Subordinate Clauses: prolepsis §2182 · final clauses §2193 (mood after primary/secondary tense §2196) · ὅπως + future after verbs of effort §2211 · fearing §2221 · causal §2240 · εἰ after verbs of emotion §2247 · result §2249 (ὥστε + infinitive §2260 · ὥστε + indicative §2274) · simple conditions §2298 · unreal conditions §2302 · more vivid future §2323 · less vivid future §2329 · εἰ μή "except" §2346 · temporal §2383 · comparative (ὡς, ὥσπερ) §2463 · relative §2488 · connecting relative §2490 · attraction §2522 · causal relative §2555 · conditional relative §2565.
- Indirect Discourse & Questions: ὅτι/ὡς clauses §2577 · indicative or optative after secondary tense §2615 · subordinate verbs after secondary tense §2619 · questions expecting yes/no §2651 · alternative questions §2656 · indirect questions §2663.
- Negatives: οὐ/μή §2688 · adherescent οὐ (οὔ φημι) §2692 · in subordinate clauses §2705 · with infinitive §2711 · with participles §2728 · accumulated negatives §2761.
- Particles: ἀλλά §2775 · γάρ §2803 · δέ §2834 · δή §2843 · καίτοι §2893 · μέν §2895 (solitarium §2896) · μέντοι §2917 · νῦν δέ §2924 · οὐδέ §2930 · οὔτε … οὔτε §2942 · οὖν §2955 · τε … καί §2974 · τοίνυν §2987.
- Figures: anacoluthon §3004 · asyndeton §3016 · litotes §3032 · polysyndeton §3043 · zeugma §3048."""


# Must stay in sync with NOTE_HEADING_RULES / stripHiddenRubrics() in studio_template.html
RUBRIC_NEEDLES = ("evaluat", "rubric", "criteria", "grading", "κριτήρι", "αξιολόγησ",
                  "reference transl", "indicative transl", "ενδεικτικές μεταφράσ", "ενδεικτική μετάφρασ")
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
        .replace("__OIKONOMOU_INDEX_JSON__", safe_json_for_script(
            json.loads((BASE / "oikonomou_index.json").read_text(encoding="utf-8"))))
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
