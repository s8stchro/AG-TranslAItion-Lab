"""Rebuild oikonomou_index.json: paragraph number -> chapter page (+ opening words) for the school grammar
«Γραμματική της Αρχαίας Ελληνικής Γλώσσας (Γυμνασίου - Λυκείου)» on ebooks.edu.gr (cited as «Οικονόμου §N»).

The e-book has no per-paragraph anchors, so the Lab links to the chapter page plus a text fragment
(#:~:text=...) made of the paragraph's number and first word; browsers without text-fragment support
simply open the chapter. Only the numbers and first words are stored, never the book's text.

Usage:  python build_oikonomou_index.py      (needs internet access; rewrites oikonomou_index.json)
"""
import html
import json
import re
import urllib.request
from pathlib import Path

BASE_URL = "https://ebooks.edu.gr/ebooks/v/html/8547/2340/Grammatiki-Archaias-Ellinikis_Gymnasiou-Lykeiou_html-apli/"
OUT = Path(__file__).resolve().parent / "oikonomou_index.json"
LAST_PARAGRAPH = 444


def fetch(name: str) -> str:
    with urllib.request.urlopen(BASE_URL + name, timeout=30) as r:
        return r.read().decode("utf-8", errors="replace")


def paragraph_texts(page_html: str):
    for m in re.finditer(r"<p\b[^>]*>([\s\S]*?)</p>", page_html):
        text = html.unescape(re.sub(r"<[^>]+>", "", m.group(1)))
        yield re.sub(r"\s+", " ", text).strip()


def main():
    toc = fetch("index.html")
    pages = []
    for name in re.findall(r'<option[^>]*value="(index_0[0-3][^"]*\.html)"', toc):
        if name not in pages:
            pages.append(name)

    # Paragraph starts per page: "N." at the start of a <p>, numbers rising by at most 6
    # (skips numbered sub-items "1.", "2." inside a paragraph).
    per_page = {}
    for name in pages:
        found, last = {}, 0
        for text in paragraph_texts(fetch(name)):
            m = re.match(r"^(\d{1,3})\.\s*(\D.*)$", text)
            if not m:
                continue
            n = int(m.group(1))
            if n <= last or (last and n > last + 6) or (not last and n < 5 and name != "index_00.html"):
                continue
            found[n], last = text, n
        per_page[name] = found

    # Some chapters also appear inside a combined page: prefer the most specific (smallest) page.
    best = {}
    for name, found in per_page.items():
        for n, text in found.items():
            if n not in best or len(found) < len(per_page[best[n][0]]):
                best[n] = (name, text)

    used = sorted({name for name, _ in best.values()})
    para = []
    for n in range(1, LAST_PARAGRAPH + 1):
        if n not in best:  # e.g. §169 is not printed in the e-book: link to the neighbouring chapter
            prev = next(best[k][0] for k in range(n - 1, 0, -1) if k in best)
            para.append([used.index(prev), ""])
            continue
        name, text = best[n]
        m = re.match(r"^(\d+\.)(\s*)(\S+)", text)
        word = m.group(3).rstrip(",;:·.") if m else ""
        # Words glued together in the source ("Μερικοίρηματικοί") would break the fragment: keep the number only.
        frag = m.group(1) if (not word or len(word) > 14 or "," in word) else m.group(1) + m.group(2)[:1] + word
        para.append([used.index(name), frag])

    data = {"base": BASE_URL, "pages": used, "para": para}
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    missing = [n for n in range(1, LAST_PARAGRAPH + 1) if n not in best]
    print(f"Wrote {OUT.name}: {len(best)} paragraphs on {len(used)} pages; not found: {missing}")


if __name__ == "__main__":
    main()
