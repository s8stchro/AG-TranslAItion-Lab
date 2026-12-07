import re
import subprocess
from pathlib import Path

BASE = Path(__file__).resolve().parent
INDEX_HTML = BASE / "index.html"
EMPTY_HTML = BASE / "ag_translaition_lab_empty.html"
SAMPLE_MD = BASE / "notes" / "sample_notes_template.md"


def verify_one(html_path: Path):
    html = html_path.read_text(encoding="utf-8")
    placeholders = re.findall(r"__(?:EMBEDDED_WORK_MD|LYSIAS|OIKONOMOU|MOUMTZAKIS|BILLA|SMYTH)_[A-Z0-9_]+__", html)
    assert not placeholders, f"{html_path.name}: Unreplaced placeholders: {placeholders}"

    for term in ("Οικονόμ", "Μουμτζάκ", "Μπίλλα", "ebooks.edu.gr"):
        assert term not in html, f"{html_path.name}: Forbidden handbook term found: {term}"

    emojis = [e for e in re.findall(r"[\U0001F300-\U0001FAFF\u2600-\u26FF\u2700-\u270F\u2720-\u27BF]", html) if e != "☰"]
    assert not emojis, f"{html_path.name}: Unexpected emoji(s) found: {set(emojis)}"

    scripts = re.findall(r"<script>([\s\S]*?)</script>", html)
    assert len(scripts) == 1, f"{html_path.name}: Expected 1 script block"
    js_code = scripts[0]

    assert html.count("/*__EMBEDDED_WORK_START__*/") == 1, "START marker must appear exactly once!"
    assert html.count("/*__EMBEDDED_WORK_END__*/") == 1, "END marker must appear exactly once!"

    js_ids = sorted(set(re.findall(r'getElementById\("([^"]+)"\)', js_code)))
    html_ids = set(re.findall(r'id="([^"]+)"', html))
    dynamic_ids = {"btnShowAllMorph", "btnShowAllSyntax", "btnShowFullParaMorph", "btnShowFullParaSyntax", "btnNextAfterSuccess"}
    missing_ids = [i for i in js_ids if i not in html_ids and i not in dynamic_ids]
    assert not missing_ids, f"{html_path.name}: Missing DOM IDs: {missing_ids}"

    tmp_js = BASE / "_test_studio.js"
    head_js = js_code.replace('const PRISTINE_HTML = "<!DOCTYPE html>\\n" + document.documentElement.outerHTML;', "const PRISTINE_HTML = '';")
    head_js = head_js.replace("\ninit();\n", "\n")

    test_harness = head_js + """
// 1. Built-in English sample template (Plato Apology 17a)
const sample = parseNotesMarkdown(SAMPLE_NOTES_TEMPLATE);
if (sample.sections.length !== 1 || sample.totalPeriods !== 1) throw new Error('Sample template parse failed');
if (!sample.editionPlain || !sample.editionPlain.includes('Burnet')) throw new Error('Sample edition missing');
if (!sample.sections[0].units[0].evaluationRubricMd.includes('Reference 2')) throw new Error('Dual reference translations missing in sample');
if (getEmblemLetter(sample.plainTitle) !== 'P') throw new Error('Expected emblem P for Plato');

// 2. Bilingual compatibility test: Greek headings still parse cleanly
const greekMd = `# Πλάτων, *Ἀπολογία Σωκράτους*\\n> Έκδοση: J. Burnet, OCT 1900.\\n\\n## Κεφάλαιο 1\\n\\n### Περίοδος 1.1\\n\\n#### Πρωτότυπο\\nὍτι μὲν ὑμεῖς, ὦ ἄνδρες Ἀθηναῖοι, πεπόνθατε ὑπὸ τῶν ἐμῶν κατηγόρων, οὐκ οἶδα·\\n\\n#### Μορφολογία\\n* **οἶδα**: παρακείμενος με σημασία ενεστώτα · Smyth §794\\n\\n#### Σύνταξη\\n* **Δομή**: κύρια + πλάγια ερωτηματική · Smyth §2663, §1972\\n\\n#### Κριτήρια αξιολόγησης (κρυφό)\\n* **Απαραίτητα**: (1) ορθή απόδοση του οἶδα.\\n`;
const greekParsed = parseNotesMarkdown(greekMd);
if (greekParsed.sections[0].shortLabel !== 'Ch. 1') throw new Error('Expected Ch. 1, got ' + greekParsed.sections[0].shortLabel);
if (getEmblemLetter(greekParsed.plainTitle) !== 'Π') throw new Error('Expected emblem Π');
if (!greekParsed.sections[0].units[0].evaluationRubricMd) throw new Error('Greek rubric parse failed');

// 3. Multi-Smyth Perseus linkifier
const linked = linkifySmythRefs('Smyth §2663, §1972');
if (!linked.includes('smythp=2663') || !linked.includes('smythp=1972')) throw new Error('Multi-Smyth linkify failed: ' + linked);

console.log('OK parser (English template + Greek headings + multi-Smyth linkify) passed!');
"""
    tmp_js.write_text(test_harness, encoding="utf-8")
    try:
        res_chk = subprocess.run(["node", "--check", str(tmp_js)], capture_output=True, text=True)
        if res_chk.returncode != 0:
            raise AssertionError(f"node --check failed: {res_chk.stderr}")
        res_run = subprocess.run(["node", str(tmp_js)], capture_output=True, text=True)
        if res_run.returncode != 0:
            raise AssertionError(f"node runtime test failed: {res_run.stderr}\n{res_run.stdout}")
        print(f"OK {html_path.name} ({html_path.stat().st_size / 1024:.1f} KB, {len(js_ids)} DOM IDs, 0 emojis):")
        for ln in res_run.stdout.strip().splitlines():
            print("  ", ln)
    finally:
        if tmp_js.exists():
            tmp_js.unlink()


def main():
    assert SAMPLE_MD.exists(), f"Missing {SAMPLE_MD}"
    verify_one(INDEX_HTML)
    verify_one(EMPTY_HTML)


if __name__ == "__main__":
    main()
