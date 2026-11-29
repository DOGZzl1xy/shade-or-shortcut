"""Check report prose against the writing rules in report/PREP.md.

Usage:  uv run python report/style_check.py report/report.md [more files ...]

Flags, line by line (code blocks, math blocks, URLs, HTML comments and figure/table file paths are skipped):
  colon        a colon outside clock times (15:00) and ratios written as digits (1:1)
  semicolon    any semicolon
  dash         em dash, or an en dash / hyphen used as a dash between words (" – ", " - ")
  arrow        → ← ↑ ↓ ⇒ and similar
  symbol       × ÷ ± ≈ ≥ ≤ * and a slash between words or numbers ("mean / 95th")
  sign         a change written as a sign ("+0.5%", "decreased by −0.4"); a negative value such as −0.36 is fine
  paren        parentheses that are not an author-year citation such as (Wen et al., 2025)
  lead-in      a paragraph that opens with a bold phrase or a short fragment followed by a full stop
  caption      a figure or table without a "Figure N." / "Table N." caption

Each hit is a prompt to rewrite, not an error: some colons (in a reference list) and parentheses
(an abbreviation defined on first use) are fine. The summary at the end counts hits per rule.
"""

import re
import sys
from collections import Counter
from pathlib import Path

CITATION = re.compile(r"\((?:see )?[A-Z][^()]*?(?:et al\.)?,? (?:19|20)\d\d[a-z]?(?:[;,] [^()]*?(?:19|20)\d\d[a-z]?)*\)")
RULES = [
    ("colon", re.compile(r"(?<!\d):(?!\d)|(?<=\d):(?!\d)|(?<!\d):(?=\d)")),
    ("semicolon", re.compile(r";")),
    ("dash", re.compile(r"—|―|\s[–-]\s")),
    ("arrow", re.compile(r"[→←↑↓⇒⇐↔⟶]|->|<-")),
    ("symbol", re.compile(r"[×÷±≈≥≤*]|\w\s?/\s?\w")),
    ("sign", re.compile(r"(?<![\w.])\+\s?\d|\bby\s[−-]\s?\d")),          # a change written as a sign; negative values are fine
]
SKIP_LINE = re.compile(r"^\s*(?:```|\$\$|<!--|!\[|\|?\s*:?-{3,})")
URL = re.compile(r"https?://\S+|\]\([^)]*\)|`[^`]*`|\$[^$]+\$")
BOLD_LEAD = re.compile(r"^\s*(?:[-*]\s+)?\*\*[^*]+\*\*")
FRAGMENT_LEAD = re.compile(r"^([A-Z]\S*(?:\s\S+){0,3})\.\s+[A-Z]")
VERB_HINT = re.compile(r"\b(?:is|are|was|were|has|have|had|does|do|did|can|will|shows?|gives?|uses?|runs?|takes?|"
                       r"makes?|falls?|rises?|stays?|keeps?|comes?|goes?|finds?|adds?|cuts?|holds?|remains?|starts?|agree)\b|\w+(?:ed|es)\b")


UNIT = re.compile(r"\((?:%|°C|m|km|km per km²|W m\S*|m s\S*)\)")
ALLOWED_PAREN = re.compile(r"\((?:[a-h]|[A-Z][A-Za-z0-9]{1,7}|@[\w-]+(?:, @[\w-]+)*|(?:19|20)\d\d[a-z]?)\)")


def check(path):
    hits, in_code, in_math, in_refs, in_yaml, in_abs = [], False, False, False, False, False
    lines = Path(path).read_text().splitlines()
    for i, raw in enumerate(lines, 1):
        s = raw.strip()
        if i == 1 and s == "---":
            in_yaml = True
            continue
        if in_yaml:                                 # front matter: only the abstract is prose
            if s == "---":
                in_yaml = False
            elif not raw.startswith(" "):
                in_abs = raw.startswith("abstract:")
            if not (in_abs and raw.startswith("  ")) or s.startswith("**Keywords**"):
                continue
        if s.startswith("#"):
            in_refs = s.lower().startswith("# references")
            continue
        if in_refs or s.startswith(":::") or s.startswith("{{<") or s.startswith("**Keywords:**"):
            continue
        if s.startswith(": "):                     # table caption: drop the pandoc marker, check the text
            raw = raw.replace(": ", "", 1)
            raw = re.sub(r"\{#[\w-]+\}", "", raw)
        if s.startswith("```"):
            in_code = not in_code
            continue
        if s.startswith("$$"):
            in_math = not (in_math or s.endswith("$$") and len(s) > 2)
            continue
        if in_code or in_math or not s or SKIP_LINE.match(raw) or s.startswith("#") and len(s) < 3:
            continue
        text = URL.sub(" ", raw)
        if not s.startswith("|"):          # table rows: symbols are checked, lead-ins are not
            if BOLD_LEAD.match(text):
                hits.append((i, "lead-in", s[:60]))
            else:
                m = FRAGMENT_LEAD.match(s)
                prev_blank = i == 1 or not lines[i - 2].strip()
                if m and prev_blank and not VERB_HINT.search(m.group(1)) and not s.startswith(("Figure", "Table")):
                    hits.append((i, "lead-in", m.group(1)))
        text = re.sub(r"\*{1,2}(?=\S)|(?<=\S)\*{1,2}", "", text)     # markdown emphasis, not multiplication
        for name, rx in RULES:
            for m in rx.finditer(text):
                if name == "colon" and re.match(r"^\s*(?:Figure|Table) \d+", text):
                    continue
                hits.append((i, name, text[max(0, m.start() - 20): m.end() + 20].strip()))
        text = re.sub(r"\{#[\w-]+[^}]*\}|\{\.[\w-]+\}", "", text)
        for m in re.finditer(r"\([^()]*\)", text):
            g = m.group(0)
            if not (CITATION.fullmatch(g) or UNIT.fullmatch(g) or ALLOWED_PAREN.fullmatch(g)):
                hits.append((i, "paren", m.group(0)[:50]))
    body = "\n".join(lines)
    for kind in ("Figure", "Table"):
        refs = {int(n) for n in re.findall(rf"\b{kind} (\d+)\b", body)}
        caps = {int(n) for n in re.findall(rf"^\s*\**{kind} (\d+)\.", body, flags=re.M)}
        for n in sorted(refs - caps):
            hits.append((0, "caption", f"{kind} {n} is cited but has no '{kind} {n}.' caption"))
    return hits


def main(paths):
    total = Counter()
    for p in paths:
        hits = check(p)
        for line, rule, ctx in hits:
            print(f"{p}:{line}: [{rule}] {ctx}")
        total.update(r for _, r, _ in hits)
    print("\n" + (", ".join(f"{k} {v}" for k, v in total.most_common()) or "no hits"))
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or ["report/report.md"]))
