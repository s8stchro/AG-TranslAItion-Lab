# Ancient Greek TranslAItion Lab

[![License: MIT](https://img.shields.io/badge/Code_License-MIT-1c1c1c.svg)](LICENSE)
[![Docs: CC BY 4.0](https://img.shields.io/badge/Docs_License-CC_BY_4.0-525250.svg)](https://creativecommons.org/licenses/by/4.0/)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24939329.svg)](https://doi.org/10.5281/zenodo.24939329)

A standalone, zero-backend, single-file web application for university **Ancient Greek translation seminars**. It requires **no server, no database, and no software installation**—everything runs locally in any modern browser.

- **Live Web App (GitHub Pages):** [https://s8stchro.github.io/AG-TranslAItion-Lab/](https://s8stchro.github.io/AG-TranslAItion-Lab/)
- **Offline Single-File Shell:** [`ag_translaition_lab_empty.html`](ag_translaition_lab_empty.html)
- **Sample Notes Template (Lysias 12.1, notes in Modern Greek):** [`notes/sample_notes_template.md`](notes/sample_notes_template.md)

---

## Core Pedagogical Design

1. **Period-by-period workflow with continuous context:** Long paragraphs are divided into manageable periods or clauses, while a **Full Text** reading view and an inline **Section context** toggle preserve the continuity of the original Greek.
2. **Two-level scaffolding (Morphology & Syntax):**
   - **Level 1 · Hint (AI + Smyth § / Οικονόμου §):** Concise, non-spoiler guidance grounded in the instructor's notes; morphology hints add the Οικονόμου paragraph next to Smyth whenever the notes give one. Hints and evaluation feedback can be switched between **English and Modern Greek** with the **AI: EN / AI: ΕΛ** button in the top bar. For **Syntax Level 1**, hints show **syntactic attachment/dependency only** (*"main verb"*, *"coordinating conjunction"*, *"connects to X"*), deliberately withholding syntactic labels (*subject*, *genitive absolute*, *causal participle*, etc.) so students discover the construction themselves.
   - **Level 2 · Full Analysis (Offline, Instant):** Displays the instructor's complete verified analysis with clickable links to **H. W. Smyth, *A Greek Grammar for Colleges*** (Perseus Digital Library), to the Greek school grammar **«Γραμματική της Αρχαίας Ελληνικής Γλώσσας (Γυμνασίου - Λυκείου)»** ([ebooks.edu.gr](https://ebooks.edu.gr/ebooks/v/html/8547/2340/Grammatiki-Archaias-Ellinikis_Gymnasiou-Lykeiou_html-apli/), cited as `Οικονόμου §N`) and to **LSJ** (Logeion), without consuming AI quota.
3. **Three-tier translation evaluation:**
   - **Accurate (`accurate`)**: faithful in wording, syntax, tense/aspect, and nuance (including natural, idiomatic renderings).
   - **Generally correct (`generally_correct`)**: captures the overall meaning accurately with 1–2 subtle precision issues (e.g., verb register, conjunction nuance, imperfect vs. aorist aspect), each flagged with an ultra-concise hint.
   - **Needs revision (`needs_revision`)**: substantive error of syntax, morphology, mood/tense, core meaning, or omission.
   - Before choosing a tier, the evaluator performs an **internal, hidden word-by-word audit (`lexical_check`)** inside the same single API call (zero extra latency or cost), checking every semantically loaded word and conjunction while respecting natural target-language case adaptations and paraphrases.
4. **One-click packaging for classes:** Instructors load any `.md` notes file in the browser and click **Export HTML** to download a clean, self-contained `<work>_translaition_lab.html` file containing *only* that text (no API key or personal history), ready to distribute via LMS/e-class or email. **Export HTML (no answers)** produces a `<work>_translaition_lab_student.html` without the hidden evaluation criteria (see [Hidden criteria are not secret](#hidden-criteria-are-not-secret)).
5. **No backend, bring-your-own key:** Students supply their own free-tier **Google AI Studio (Gemini) API key** (default model: **`gemini-4-hydrogen`**, Free Tier). There is no app server: the key, drafts, attempt history and progress are stored only in the user's own browser (`localStorage`). **However, whenever a student requests a Level 1 hint or an evaluation, the Greek period, the instructor's notes for it, and the student's translation are sent to Google's Gemini API** (see [Privacy & data protection](#privacy--data-protection)).

---

## Table of Contents
1. [Part A — Instructor Guide: What Files to Prepare & How](#part-a--instructor-guide-what-files-to-prepare--how)
   - [1. Recommended Source Material to Gather First](#1-recommended-source-material-to-gather-first)
   - [2. Evaluation Settings (A/B Toggle)](#2-evaluation-settings-ab-toggle)
   - [3. Exact Markdown (`.md`) Structure](#3-exact-markdown-md-structure)
   - [4. Authoring Best Practices & LLM-Assisted Preparation](#4-authoring-best-practices--llm-assisted-preparation)
   - [5. Testing & Packaging a Standalone Student File](#5-testing--packaging-a-standalone-student-file)
   - [6. Copyright Note for Course Distribution vs. Public Repositories](#6-copyright-note-for-course-distribution-vs-public-repositories)
2. [Part B — Student Guide](#part-b--student-guide)
3. [Project Structure & CLI Tools](#project-structure--cli-tools)
4. [Citation & License](#citation--license)

---

## Part A — Instructor Guide: What Files to Prepare & How

This public repository intentionally ships **without** a copyrighted third-party text or translation corpus. Instead, it provides the complete studio engine, a one-period starter template (Lysias, *Against Eratosthenes* 12.1, with notes in Modern Greek: [`notes/sample_notes_template.md`](notes/sample_notes_template.md)), and the methodology below so instructors can prepare notes for **any Ancient Greek author or seminar text** (prose, oratory, historiography, philosophy, or drama).

### 1. Recommended Source Material to Gather First

Before drafting your `.md` notes file for a text, gather the following **four preparatory ingredients** locally:

| Ingredient | Why It Matters | Where to Source It |
|---|---|---|
| **1. Clean polytonic Greek text + edition citation** | Ensures exact word-token matching when students click words in the reader and displays proper scholarly attribution (`> Edition: ...`) across the UI and exports. | Critical edition used in your course, or public-domain / open texts (e.g., Perseus / First1KGreek / Open Greek and Latin). |
| **2. Two distinct reference translations** *(kept hidden from students)* | Give the AI evaluator examples of acceptable renderings, explicitly marked as *indicative, not the only correct translations* (see [Evaluation Settings](#2-evaluation-settings-ab-toggle) below). | Two published translations representing different styles (e.g., one closer to Greek syntax + one freer/idiomatic), or two instructor-authored renderings. |
| **3. Core grammatical & lexical notes (Smyth § + optional Οικονόμου § + LSJ)** | Powers instant offline **Level 2** analysis, supplies verified Perseus `Smyth §` links so the AI never guesses paragraph numbers, and resolves context-dependent vocabulary traps (e.g., legal/forensic terms, false friends). | Instructor lecture notes, H. W. Smyth ([Perseus](https://www.perseus.tufts.edu/hopper/text?doc=Perseus:text:1999.04.0007)), and LSJ ([Logeion](https://logeion.uchicago.edu/)). |
| **4. Segmentation plan (prose periods or verse units)** | The unit students translate is always the one *you* define with a `###` heading in the notes. Breaking long Greek paragraphs into 1–3 period/clause units keeps students focused on manageable syntactic spans. In verse, group the two or three lines that form a close syntactic unity into one unit, so they are read and translated together. | Prose: split at major punctuation (`.`, `;`, or high stops `·` where a self-contained clause ends). Verse: split where a sense unit ends, never mid-construction. |

---

### 2. Evaluation Settings (A/B Toggle)

Under **API Key → Use philological notes in evaluation (A/B testing)** (enabled by default) you choose what the AI evaluator receives with each student translation:

| Setting | What the evaluator receives |
|---|---|
| **On** (default) | The Greek period (plus the rest of the section as context), the period's **Morphology**, **Syntax**, **Vocabulary** and **Historical / Realia** notes, the hidden **Evaluation Criteria** (reference translations, Required / Pitfalls / Acceptable) when the notes file contains them, the student's last attempts and the current translation. |
| **Off** | The same, but without any of the philological notes or evaluation criteria. |

Level 1 hints and Level 2 analysis always use the notes, whatever the setting. Every evaluated attempt records the setting used, the model, the prompt version and the evaluator's internal word-by-word audit in the JSON backup (**Save / Export → Progress Backup**), so instructors and researchers can compare the two settings on their own texts.

---

### 3. Exact Markdown (`.md`) Structure

Start from [`notes/sample_notes_template.md`](notes/sample_notes_template.md) (or click **Texts → Download template (.md)** inside the app). The sample uses Greek headings; the built-in parser accepts **both English and Greek** section headings, shown here in English:

```markdown
# Author, *Title of Work* (Optional Scope)
> Edition: Editor, *Critical Edition Title*, Series, Place Year.

## Section 1   (also accepts Paragraph, Chapter, Lines, §1, Παράγραφος, Κεφάλαιο, Στίχοι)

### Period 1.1

#### Original Text
<Exact polytonic Ancient Greek text of this period or clause.>

#### Morphology
* **word**: concise grammatical parsing (*lemma*) · Smyth §383 · Οικονόμου §277

#### Syntax
* **Structure**: one-sentence overview of main and subordinate clauses.
* **phrase**: strictly ONE syntactic phenomenon per bullet · Smyth §1345

#### Vocabulary (LSJ)
* **word** ([lemma](https://logeion.uchicago.edu/lemma)): contextual meaning / register / false-friend warning.

#### Inflection Paradigms        *(optional — include only for difficult/irregular forms)*
#### Historical / Realia         *(optional — 1–2 lines when historical/institutional context aids translation)*
#### Stage Cue                   *(optional — e.g., ΜΑΡΤΥΡΕΣ at the end of a section's final period)*

#### Evaluation Criteria (Hidden — for AI only)
* **Indicative reference translations (DO NOT reveal — not the only acceptable renderings)**:
  * *Reference 1 (closer to Greek syntax)*: "..."
  * *Reference 2 (idiomatic target language)*: "..."
* **Required**: (1) key syntactic/semantic element, (2) tense/mood/aspect nuance.
* **Pitfalls**: (1) frequent student mistake or false friend.
* **Acceptable**: valid idiomatic recastings or equivalent renderings.
```

#### Verse texts (epic, drama, lyric)

The tutor's notes define the unit here too. Name the section and each unit by its line numbers, and write **one verse per line** under `Original Text`:

```markdown
## Lines 1–5                (also: Στίχοι 1–5, Verses 1–5, vv. 1–5, ll. 1–5)

### Lines 1–2               (two verses forming one syntactic unity: translated together)

#### Original Text
ἄνδρα μοι ἔννεπε, μοῦσα, πολύτροπον, ὃς μάλα πολλὰ
πλάγχθη, ἐπεὶ Τροίης ἱερὸν πτολίεθρον ἔπερσε·

### Lines 3–5               (three verses forming one unit)

#### Original Text
πολλῶν δ’ ἀνθρώπων ἴδεν ἄστεα καὶ νόον ἔγνω,
πολλὰ δ’ ὅ γ’ ἐν πόντῳ πάθεν ἄλγεα ὃν κατὰ θυμόν,
ἀρνύμενος ἥν τε ψυχὴν καὶ νόστον ἑταίρων.
```

What the app then does:
- **Lineation and line numbers** are kept in the workspace, the section-context strip, the Full Text view (every 5th line numbered) and the exports. Line numbers are shown only when the number of lines matches the range in the heading.
- **Navigation** uses your references (`ll. 1–2`, `ll. 3–5`) instead of "Period 1, 2".
- **Hints and evaluation** tell the model that the verses form *one* unit to be translated together, that line breaks are verse ends rather than sentence ends, and that the translation need not keep the line division.
- If a unit heading has no line numbers (e.g. `### Unit 1`) inside a `## Lines 10–14` section, the app numbers the units itself by counting lines from line 10.

> **Bilingual heading compatibility:** Instructors teaching in Greek (or reusing existing Greek-language notes) can equally use `> Έκδοση:`, `#### Πρωτότυπο`, `#### Μορφολογία`, `#### Σύνταξη`, `#### Λεξιλόγιο (LSJ)`, `#### Παραδείγματα κλίσης`, `#### Πραγματολογικά`, `#### Διαδικαστική ένδειξη`, and `#### Κριτήρια αξιολόγησης (κρυφό — μόνο για το AI)`.

---

### 4. Authoring Best Practices & LLM-Assisted Preparation

- **One word per bullet in `Morphology`:** Match the exact polytonic spelling in `Original Text` (including elided forms) so clicking any word in the reader retrieves its exact entry.
- **One phenomenon per bullet in `Syntax`:** Keeps Level 2 cards scannable and ensures Level 1 dependency hints stay crisp and focused.
- **Verify `Smyth §` numbers inside the notes:** Every `Smyth §N` (including chains like `Smyth §2663, §1972` or ranges `§§2088–2090`) automatically becomes a live Perseus link in Level 2 and anchors Level 1 & Evaluation so the AI never fabricates paragraph numbers.
- **Optional Οικονόμου references:** write `Οικονόμου §N` (or `Οικονόμου §N, §M`) after the Smyth reference to cite the Greek school grammar on [ebooks.edu.gr](https://ebooks.edu.gr/ebooks/v/html/8547/2340/Grammatiki-Archaias-Ellinikis_Gymnasiou-Lykeiou_html-apli/) (paragraphs 1–444, morphology only). Each becomes a link that opens the right chapter and scrolls to the paragraph. [`smyth_oikonomou.json`](smyth_oikonomou.json) lists the Οικονόμου paragraph(s) matching each Smyth morphology section.
- **Check the notes file before packaging:** `python check_notes.py path/to/notes.md` reports headings the app would ignore, periods without the Greek text, repeated headings, catch-all Smyth sections where a specific one exists, and out-of-range Smyth or Οικονόμου numbers.
- **Drafting longer texts with an AI assistant:** If you draft a long speech or dialogue (e.g., 50–100 paragraphs) with an LLM before reviewing it yourself, process **one paragraph per pass** rather than large batches—batching multiple paragraphs causes models to abbreviate morphology lists or drop hidden evaluation blocks. Always run a quick spot-check on critical Smyth § citations and tricky idioms before packaging for students.

---

### 5. Testing & Packaging a Standalone Student File

#### Option 1 — Directly in the Browser (No Command Line Required)
1. Open the [live lab](https://s8stchro.github.io/AG-TranslAItion-Lab/) or double-click [`ag_translaition_lab_empty.html`](ag_translaition_lab_empty.html).
2. Click **Texts** in the top bar and drag-and-drop your `.md` file onto the upload box.
3. Verify the parsed section/period/Smyth count reported in the confirmation banner.
4. Test a few periods:
   - Click words (or **Shift + click** a phrase) and check **Level 2 · Full Analysis** (Morphology, Syntax, LSJ, Smyth links).
   - Enter your Gemini API key under **API Key** and test **Level 1 · Hint** and **Evaluate translation** with both a flawed draft and a strong idiomatic draft.
5. Click **Texts → Export HTML** next to your text to download a clean `<work>_translaition_lab.html` file (embedding *only* your text, never your API key or personal progress) ready for LMS/e-class or email distribution, or **Export HTML (no answers)** for a student copy without the hidden evaluation criteria.

#### Hidden criteria are not secret
Everything embedded in an HTML file can be read by anyone who opens *View Source*, including the `Evaluation Criteria (Hidden — for AI only)` blocks with your reference translations. "Hidden" means hidden from the interface, not secret. Choose per class:
- **Export HTML**: the evaluator receives your reference translations and Pitfalls, but determined students can read them too.
- **Export HTML (no answers)** / `build_studio.py --no-answers`: references are not shipped; the evaluation relies on Morphology, Syntax, Vocabulary and Realia notes only (the hidden criteria are simply absent).

Real secrecy is only possible with a server-side evaluator, which this zero-backend design intentionally avoids. Because the student's text is also sent to the model as-is, evaluation statuses are **self-study feedback, not grading evidence**.

#### Option 2 — Command-Line Packaging (Optional, for Reproducible Workflows)
```bash
# Package any .md notes file into a standalone student HTML
python build_studio.py path/to/my_text_notes.md -o my_text_translaition_lab.html

# Same, but without the hidden Evaluation Criteria (reference translations)
python build_studio.py path/to/my_text_notes.md --no-answers -o my_text_translaition_lab_student.html

# Rebuild index.html and the blank lab shell from studio_template.html
python build_studio.py

# Run automated syntax, DOM ID, emoji, and parser checks (requires Python 3 + Node.js)
python verify_studio.py

# Check a notes file for ignored headings, catch-all Smyth sections and bad § numbers
python check_notes.py path/to/my_text_notes.md

# Rebuild the Οικονόμου paragraph table from ebooks.edu.gr (only if the e-book's pages change)
python build_oikonomou_index.py
```

---

### 6. Copyright Note for Course Distribution vs. Public Repositories

If your local `.md` notes incorporate excerpts from **copyrighted modern translations** (in the hidden evaluation criteria) or a **recent copyrighted critical edition**:
- Distributing a compiled `<work>_translaition_lab.html` inside a **closed university LMS / e-class** for enrolled students falls under standard institutional teaching workflows (subject to your local educational copyright rules).
- When sharing notes in an **open public repository (GitHub / Zenodo)** under an open license (e.g., CC BY 4.0), use **public-domain Greek texts** (such as Perseus / Open Greek and Latin editions) and **your own original indicative translations**; quote copyrighted third-party translations only briefly, with full bibliographic references, and exclude them from your open license (as the sample template does).

---

## Part B — Student Guide

1. **Open the Lab:** Either open the standalone `.html` file provided by your instructor (double-click it in Chrome, Edge, Firefox, or Safari) or open the [online app](https://s8stchro.github.io/AG-TranslAItion-Lab/) and upload the `.md` file from your course.
2. **Add your free Gemini API Key (one-time setup):**
   - Click **API Key** in the top-right corner.
   - Visit [aistudio.google.com/apikey](https://aistudio.google.com/apikey), sign in with a Google account, click **Create API key**, and copy the key (`AIzaSy...`).
   - Paste it into **Gemini API Key** (the default model **`gemini-4-hydrogen`** runs on the Free Tier), click **Test connection**, and then **Save**.
   - *Privacy:* Your API key is stored **only in your own browser** (`localStorage`) and is sent only to Google. On a shared/lab computer, click **Remove key** when finished. Your translations are sent to Google for evaluation (see [Privacy & data protection](#privacy--data-protection)).
3. **Read & request targeted help:**
   - Work one period at a time (use **Section context** or the **Full Text** tab anytime to see the wider paragraph).
   - Choose the language of hints and feedback with **AI: EN / AI: ΕΛ** in the top bar.
   - **Click** a word (or **Shift + click** a phrase) and try **Level 1 · Hint** first; use **Level 2 · Full Analysis** whenever you want the complete verified grammar and LSJ notes.
4. **Translate & revise:**
   - Draft your translation on the right (autosaved as you type) and click **Evaluate translation**.
   - Revise using the hints until the period reaches **Generally correct** or **✓ Accurate**.
5. **Save & submit your work:**
   - Click **Save / Export** to download a **printable HTML document** (for PDF/Word submission), a **Markdown (`.md`)** file, or a **JSON backup** (to transfer progress between computers). Individual periods are automatically reassembled into continuous paragraphs on export.
   - **Empty the app:** **Texts → Remove all texts** deletes every uploaded text and all saved translations, attempt history and hints from the browser in one step (the API key is kept; use **API Key → Remove key** for that). A text built into an exported HTML file is part of that file and stays; open the blank lab ([`ag_translaition_lab_empty.html`](ag_translaition_lab_empty.html) or the live app) for an app without any text.
   - Make a **JSON backup regularly**: clearing your browser data deletes all saved work, and some browsers (e.g. Safari) may delete site storage after a period of inactivity. A backup can only be restored into the text it was made from.

---

## Privacy & data protection

| Data | Where it goes |
|---|---|
| API key | Your browser's `localStorage`; sent only to Google (`generativelanguage.googleapis.com`) in a request header. Other pages served from the same origin (e.g. other `*.github.io` project pages of the same account, or other local HTML files in some browsers) can technically read `localStorage`: use **Remove key** on shared computers. |
| Drafts, attempts, progress | Your browser's `localStorage` only (and any files you export). |
| Greek period, instructor notes, your translation (Level 1 hints & evaluation) | Sent to Google's Gemini API. On Google's **unpaid (free) tier**, Google's terms allow submitted content to be used to improve its products, including human review; check the current [Gemini API Additional Terms](https://ai.google.dev/gemini-api/terms) for your region before classroom use. Do not type personal data into the translation box. |
| Student name (exports) | Only written into files you export; never sent to Google. |
| Fonts | No web fonts are loaded. The whole interface and all exports use **Linux Libertine** from your own computer (free, with full polytonic Greek: install it from [SourceForge](https://sourceforge.net/projects/linuxlibertine/) or your Linux distribution). Without it, the page falls back to Libertinus Serif, Gentium Plus or Palatino Linotype, then the browser's default serif font. |

Level 2 analysis, the Full Text view and all exports work without any network request to Google Gemini.

---

## Project Structure & CLI Tools

```text
AG-TranslAItion-Lab/
├── README.md                              # Instructor authoring guide & student handbook
├── LICENSE                                # Dual license: MIT (code) + CC BY 4.0 (docs/templates)
├── CITATION.cff                           # Machine-readable citation metadata (GitHub & Zenodo)
├── index.html                             # GitHub Pages entry point (blank lab shell)
├── ag_translaition_lab_empty.html         # Standalone offline blank lab shell
├── studio_template.html                   # Master single-file HTML/CSS/JS source template
├── build_studio.py                        # CLI builder for custom .md -> standalone .html packages
├── verify_studio.py                       # Automated validation & Node.js parser test suite
├── check_notes.py                         # Format and citation checker for .md notes files
├── build_oikonomou_index.py               # Rebuilds oikonomou_index.json from ebooks.edu.gr
├── oikonomou_index.json                   # Οικονόμου paragraph -> chapter page + opening word (no book text)
├── smyth_oikonomou.json                   # Smyth -> Οικονόμου concordance for morphology sections
└── notes/
    └── sample_notes_template.md           # Lysias 12.1 sample template (Greek headings, reference translations)
```

---

## Citation & License

### How to Cite
This repository includes a [`CITATION.cff`](CITATION.cff) file for automatic citation export on GitHub and Zenodo:

> Chronopoulos, Stylianos (University of Ioannina; ORCID: [0009-0001-9153-3966](https://orcid.org/0009-0001-9153-3966)) (2026). *Ancient Greek TranslAItion Lab* (Version 2.2.1) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.24939329

The DOI above is Zenodo's **concept DOI**: it covers all releases and always resolves to the latest version. To cite a specific release, use its version DOI from the [Zenodo record](https://doi.org/10.5281/zenodo.24939329) (v2.2.1: [10.5281/zenodo.25010919](https://doi.org/10.5281/zenodo.25010919); v2.2.0: [10.5281/zenodo.25010050](https://doi.org/10.5281/zenodo.25010050); v2.1.0: [10.5281/zenodo.24970969](https://doi.org/10.5281/zenodo.24970969); v2.0.0: [10.5281/zenodo.24958230](https://doi.org/10.5281/zenodo.24958230); v1.0.0: [10.5281/zenodo.24939330](https://doi.org/10.5281/zenodo.24939330)).

### AI assistance
Version 2.0 of the Ancient Greek TranslAItion Lab was realized by the author with AI coding assistance from **Google Gemini 4 Neon** and **Anthropic Claude Opus 5.5**. The author designed the pedagogical framework, directed and reviewed the work, and is responsible for the result. In line with common authorship policies (e.g. COPE), the AI systems are credited here as tools rather than listed as authors.

### License
- **Software code** (`studio_template.html`, `build_studio.py`, `verify_studio.py`, `check_notes.py`, `build_oikonomou_index.py`, `index.html`, `ag_translaition_lab_empty.html`): licensed under the **MIT License** (see [`LICENSE`](LICENSE)).
- **Documentation and sample templates** (`README.md`, `notes/sample_notes_template.md`): licensed under **Creative Commons Attribution 4.0 International (CC BY 4.0)** (see [`LICENSE`](LICENSE)). The reference translations by N. Ch. Chourmouziadis and G. K. Ioannidis quoted in the sample template are short attributed quotations and are not covered by this license.
