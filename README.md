# Ancient Greek TranslAItion Lab

[![License: MIT](https://img.shields.io/badge/Code_License-MIT-1c1c1c.svg)](LICENSE)
[![Docs: CC BY 4.0](https://img.shields.io/badge/Docs_License-CC_BY_4.0-525250.svg)](https://creativecommons.org/licenses/by/4.0/)
<!-- After publishing your first GitHub Release with Zenodo enabled, replace the line below with your Zenodo DOI badge:
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.XXXXXXX.svg)](https://doi.org/10.5281/zenodo.XXXXXXX)
-->

A standalone, zero-backend, single-file web application for university **Ancient Greek translation seminars**. It requires **no server, no database, and no software installation**—everything runs locally in any modern browser.

- **Live Web App (GitHub Pages):** [https://s8stchro.github.io/AG-TranslAItion-Lab/](https://s8stchro.github.io/AG-TranslAItion-Lab/)
- **Offline Single-File Shell:** [`ag_translaition_lab_empty.html`](ag_translaition_lab_empty.html)
- **Sample Notes Template (Plato, *Apology* 17a):** [`notes/sample_notes_template.md`](notes/sample_notes_template.md)

---

## Core Pedagogical Design

1. **Period-by-period workflow with continuous context:** Long paragraphs are divided into manageable periods or clauses, while a **Full Text** reading view and an inline **Section context** toggle preserve the continuity of the original Greek.
2. **Two-level Socratic scaffolding (Morphology & Syntax):**
   - **Level 1 · Hint (AI + Smyth §):** Concise, non-spoiler guidance grounded in the instructor's notes. For **Syntax Level 1**, hints show **syntactic attachment/dependency only** (*"main verb"*, *"coordinating conjunction"*, *"connects to X"*), deliberately withholding syntactic labels (*subject*, *genitive absolute*, *causal participle*, etc.) so students discover the construction themselves.
   - **Level 2 · Full Analysis (Offline, Instant):** Displays the instructor's complete verified analysis with clickable links to **H. W. Smyth, *A Greek Grammar for Colleges*** (Perseus Digital Library) and **LSJ** (Logeion), without consuming AI quota.
3. **Three-tier Socratic translation evaluation:**
   - **Accurate (`accurate`)**: faithful in wording, syntax, tense/aspect, and nuance (including natural, idiomatic renderings).
   - **Generally correct (`generally_correct`)**: captures the overall meaning accurately with 1–2 subtle precision issues (e.g., verb register, conjunction nuance, imperfect vs. aorist aspect), each flagged with an ultra-concise Socratic hint.
   - **Needs revision (`needs_revision`)**: substantive error of syntax, morphology, mood/tense, core meaning, or omission.
   - Before choosing a tier, the evaluator performs an **internal, hidden word-by-word audit (`lexical_check`)** inside the same single API call (zero extra latency or cost), checking every semantically loaded word and conjunction while respecting natural target-language case adaptations and paraphrases.
4. **One-click packaging for classes:** Instructors load any `.md` notes file in the browser and click **Export HTML** to download a clean, self-contained `<work>_translaition_lab.html` file containing *only* that text (no API key or personal history), ready to distribute via LMS/e-class or email.
5. **Privacy-first architecture:** Students supply their own free-tier **Google AI Studio (Gemini) API key** (default model: **`gemini-4-hydrogen`**, Free Tier). The key and all student drafts stay exclusively in the user's own browser (`localStorage`).

---

## Table of Contents
1. [Part A — Instructor Guide: What Files to Prepare & How](#part-a--instructor-guide-what-files-to-prepare--how)
   - [1. Recommended Source Material to Gather First](#1-recommended-source-material-to-gather-first)
   - [2. Empirical Finding: Why Two Distinct Indicative Translations Improve AI Feedback](#2-empirical-finding-why-two-distinct-indicative-translations-improve-ai-feedback)
   - [3. Exact Markdown (`.md`) Structure](#3-exact-markdown-md-structure)
   - [4. Authoring Best Practices & LLM-Assisted Preparation](#4-authoring-best-practices--llm-assisted-preparation)
   - [5. Testing & Packaging a Standalone Student File](#5-testing--packaging-a-standalone-student-file)
   - [6. Copyright Note for Course Distribution vs. Public Repositories](#6-copyright-note-for-course-distribution-vs-public-repositories)
2. [Part B — Student Guide](#part-b--student-guide)
3. [Project Structure & CLI Tools](#project-structure--cli-tools)
4. [Citation & License](#citation--license)

---

## Part A — Instructor Guide: What Files to Prepare & How

This public repository intentionally ships **without** a copyrighted third-party text or translation corpus. Instead, it provides the complete studio engine, a public-domain starter template ([`notes/sample_notes_template.md`](notes/sample_notes_template.md)), and the methodology below so instructors can prepare notes for **any Ancient Greek author or seminar text** (prose, oratory, historiography, philosophy, or drama).

### 1. Recommended Source Material to Gather First

Before drafting your `.md` notes file for a text, gather the following **four preparatory ingredients** locally:

| Ingredient | Why It Matters | Where to Source It |
|---|---|---|
| **1. Clean polytonic Greek text + edition citation** | Ensures exact word-token matching when students click words in the reader and displays proper scholarly attribution (`> Edition: ...`) across the UI and exports. | Critical edition used in your course, or public-domain / open texts (e.g., Perseus / First1KGreek / Open Greek and Latin). |
| **2. Two distinct reference translations** *(kept hidden from students)* | Calibrates the AI evaluator so it accepts natural, idiomatic translations without punishing valid syntactic transformations (see [Empirical Finding](#2-empirical-finding-why-two-distinct-indicative-translations-improve-ai-feedback) below). | Two published translations representing different styles (e.g., one closer to Greek syntax + one freer/idiomatic), or two instructor-authored renderings. |
| **3. Core grammatical & lexical notes (Smyth § + LSJ)** | Powers instant offline **Level 2** analysis, supplies verified Perseus `Smyth §` links so the AI never guesses paragraph numbers, and resolves context-dependent vocabulary traps (e.g., legal/forensic terms, false friends). | Instructor lecture notes, H. W. Smyth ([Perseus](https://www.perseus.tufts.edu/hopper/text?doc=Perseus:text:1999.04.0007)), and LSJ ([Logeion](https://logeion.uchicago.edu/)). |
| **4. Period segmentation plan** | Breaking long Greek paragraphs into 1–3 period/clause units keeps students focused on manageable syntactic spans and dramatically improves AI evaluation accuracy. | Split at major punctuation (`.`, `;`, or high stops `·` where a self-contained clause ends). |

---

### 2. Empirical Finding: Why Two Distinct Indicative Translations Improve AI Feedback

During classroom-oriented A/B testing on Attic forensic prose (comparing **zero notes**, **philological notes without hidden criteria**, and **full philological notes + hidden criteria containing two distinct indicative translations**), we observed a clear, reproducible pattern:

1. **Why one literal grammar breakdown alone is not enough (especially on lightweight Free Tier models):**
   When an LLM receives *only* grammatical parsing (e.g., *1st pl. imperfect active + prepositional phrase of source*) or *no notes at all*, lightweight models frequently lapse into **mechanical literalism**. For example, when a student naturally recasts an Ancient Greek construction into idiomatic target-language syntax—such as changing voice or grammatical subject while preserving 100% of the meaning (e.g., Greek *"we did not obtain pity from them"* → *"they showed us no pity"*)—a model without calibration often rejects the translation unfairly as a person/voice error or flags the prepositional phrase as "omitted".
2. **Why *two* distinct indicative translations work much better than *one*:**
   - A **single** reference translation can anchor the model too tightly to one phrasing.
   - **Two stylistically distinct indicative translations** (for instance, **Reference 1** staying closer to the Greek syntax and **Reference 2** adopting natural idiomatic phrasing), explicitly marked as *indicative semantic guides, not the only correct renderings*, teach the model the **acceptable semantic range** of the sentence. As a result, false rejections of valid free renderings drop sharply.
3. **Why pairing hidden criteria with the internal `lexical_check` is essential:**
   - Earlier experiments without an internal lexical audit showed the opposite failure mode (*checklist tunnel vision*): the model checked only the 2–3 pitfalls listed in the rubric and missed subtle lexical or conjunction errors elsewhere in the clause (such as translating a verb of urging/encouraging as "ordered", or a coordinating "and" as adversative "but").
   - Combining **dual indicative translations + Required/Pitfalls/Acceptable** *with* our hidden pre-judgment **`lexical_check`** gives the best of both worlds: high tolerance for natural idiomatic syntax alongside high sensitivity to real lexical, conjunction, and aspect errors.
4. **Model choice & built-in A/B toggle:**
   - Upgrading from older lightweight models (`gemini-3.5-flash-lite`) to **`gemini-4-hydrogen`** (still available on the Google AI Studio Free Tier) yields a major leap in syntactic understanding, aspect awareness (e.g., imperfect vs. aorist), and concise Socratic phrasing—even in zero-notes mode.
   - The app includes a toggle under **API Key → Use philological notes in evaluation (A/B testing)** (enabled by default) so instructors and researchers can directly compare full-notes vs. zero-notes evaluation on their own texts.

---

### 3. Exact Markdown (`.md`) Structure

Start from [`notes/sample_notes_template.md`](notes/sample_notes_template.md) (or click **Texts → Download template (.md)** inside the app). The built-in parser accepts **both English and Greek** section headings:

```markdown
# Author, *Title of Work* (Optional Scope)
> Edition: Editor, *Critical Edition Title*, Series, Place Year.

## Section 1   (also accepts Paragraph, Chapter, Lines, §1, Παράγραφος, Κεφάλαιο, Στίχοι)

### Period 1.1

#### Original Text
<Exact polytonic Ancient Greek text of this period or clause.>

#### Morphology
* **word**: concise grammatical parsing (*lemma*) · Smyth §383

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

> **Bilingual heading compatibility:** Instructors teaching in Greek (or reusing existing Greek-language notes) can equally use `> Έκδοση:`, `#### Πρωτότυπο`, `#### Μορφολογία`, `#### Σύνταξη`, `#### Λεξιλόγιο (LSJ)`, `#### Παραδείγματα κλίσης`, `#### Πραγματολογικά`, `#### Διαδικαστική ένδειξη`, and `#### Κριτήρια αξιολόγησης (κρυφό — μόνο για το AI)`.

---

### 4. Authoring Best Practices & LLM-Assisted Preparation

- **One word per bullet in `Morphology`:** Match the exact polytonic spelling in `Original Text` (including elided forms) so clicking any word in the reader retrieves its exact entry.
- **One phenomenon per bullet in `Syntax`:** Keeps Level 2 cards scannable and ensures Level 1 dependency hints stay crisp and focused.
- **Verify `Smyth §` numbers inside the notes:** Every `Smyth §N` (including chains like `Smyth §2663, §1972` or ranges `§§2088–2090`) automatically becomes a live Perseus link in Level 2 and anchors Level 1 & Evaluation so the AI never fabricates paragraph numbers.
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
5. Click **Texts → Export HTML** next to your text to download a clean `<work>_translaition_lab.html` file (embedding *only* your text, never your API key or personal progress) ready for LMS/e-class or email distribution.

#### Option 2 — Command-Line Packaging (Optional, for Reproducible Workflows)
```bash
# Package any .md notes file into a standalone student HTML
python build_studio.py path/to/my_text_notes.md -o my_text_translaition_lab.html

# Rebuild index.html and the blank lab shell from studio_template.html
python build_studio.py

# Run automated syntax, DOM ID, emoji, and parser checks (requires Python 3 + Node.js)
python verify_studio.py
```

---

### 6. Copyright Note for Course Distribution vs. Public Repositories

If your local `.md` notes incorporate excerpts from **copyrighted modern translations** (in the hidden evaluation criteria) or a **recent copyrighted critical edition**:
- Distributing a compiled `<work>_translaition_lab.html` inside a **closed university LMS / e-class** for enrolled students falls under standard institutional teaching workflows (subject to your local educational copyright rules).
- When sharing notes in an **open public repository (GitHub / Zenodo)** under an open license (e.g., CC BY 4.0), use **public-domain Greek texts** (such as Perseus / Open Greek and Latin editions) and **your own original indicative translations** rather than copyrighted third-party translations.

---

## Part B — Student Guide

1. **Open the Lab:** Either open the standalone `.html` file provided by your instructor (double-click it in Chrome, Edge, Firefox, or Safari) or open the [online app](https://s8stchro.github.io/AG-TranslAItion-Lab/) and upload the `.md` file from your course.
2. **Add your free Gemini API Key (one-time setup):**
   - Click **API Key** in the top-right corner.
   - Visit [aistudio.google.com/apikey](https://aistudio.google.com/apikey), sign in with a Google account, click **Create API key**, and copy the key (`AIzaSy...`).
   - Paste it into **Gemini API Key** (the default model **`gemini-4-hydrogen`** runs on the Free Tier), click **Test connection**, and then **Save**.
   - *Privacy:* Your API key stays **only in your own browser** (`localStorage`). On a shared/lab computer, click **Remove key** when finished.
3. **Read & request targeted help:**
   - Work one period at a time (use **Section context** or the **Full Text** tab anytime to see the wider paragraph).
   - **Click** a word (or **Shift + click** a phrase) and try **Level 1 · Hint** first; use **Level 2 · Full Analysis** whenever you want the complete verified grammar and LSJ notes.
4. **Translate & revise:**
   - Draft your translation on the right (autosaved as you type) and click **Evaluate translation**.
   - Revise using the Socratic hints until the period reaches **Generally correct** or **✓ Accurate**.
5. **Save & submit your work:**
   - Click **Save / Export** to download a **printable HTML document** (for PDF/Word submission), a **Markdown (`.md`)** file, or a **JSON backup** (to transfer progress between computers). Individual periods are automatically reassembled into continuous paragraphs on export.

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
└── notes/
    └── sample_notes_template.md           # Public-domain Plato Apology 17a template (with dual references)
```

---

## Citation & License

### How to Cite
This repository includes a [`CITATION.cff`](CITATION.cff) file for automatic citation export on GitHub and Zenodo:

> Chronopoulos, Stylianos (University of Ioannina; ORCID: [0009-0001-9153-3966](https://orcid.org/0009-0001-9153-3966)), & Google Gemini 4 Neon (2026). *Ancient Greek TranslAItion Lab* (Version 1.0.0) [Computer software]. GitHub. https://github.com/s8stchro/AG-TranslAItion-Lab

### License
- **Software code** (`studio_template.html`, `build_studio.py`, `verify_studio.py`, `index.html`, `ag_translaition_lab_empty.html`): licensed under the **MIT License** (see [`LICENSE`](LICENSE)).
- **Documentation and sample templates** (`README.md`, `notes/sample_notes_template.md`): licensed under **Creative Commons Attribution 4.0 International (CC BY 4.0)** (see [`LICENSE`](LICENSE)).
