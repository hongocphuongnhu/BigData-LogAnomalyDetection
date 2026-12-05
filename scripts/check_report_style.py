"""Quet dau cau bi cam trong bao cao nhom (doc/bao-cao-nhom.md va doc/BaoCao_Nhom.docx).

Quy tac van phong cua bao cao (plans/261205-1552-hoan-thien-theo-de-bai/phase-04-bao-cao-word.md):
chu hien trong Word chi dung dau phay va dau cham. Chi bo qua dung ba vung ngoai le:
  1. dong cong thuc       docx: style CongThuc   md: dong bat dau "$$ "
  2. khoi Spark SQL       docx: style SqlCode    md: giua ```sql va ```
  3. tai lieu tham khao   docx: style TaiLieu    md: khong co (danh muc nam trong script dung)
Ngoai ra bo qua muc luc/danh muc do Word sinh (style TOC*), chu trong field code (instrText),
va khoi chu thich <!-- --> cua md. Cu phap rieng cua md (dau dong "- ", "|" cua bang, trich dan
[@a; @b], "::sign a; b", cu phap hinh ![..](..)) duoc tach truoc khi quet.

    python scripts/check_report_style.py                      # quet ca md va docx mac dinh
    python scripts/check_report_style.py thu.md thu.docx      # quet file khac (duoi file quyet dinh cach doc)

Thoat ma 1 neu con vi pham, 0 neu sach.
"""
from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_FILES = [ROOT / "doc" / "bao-cao-nhom.md", ROOT / "doc" / "BaoCao_Nhom.docx"]

FORBIDDEN = {
    "(": "ngoac don", ")": "ngoac don",
    '"': "nhay kep", "“": "nhay kep cong", "”": "nhay kep cong",
    "'": "nhay don", "‘": "nhay don cong", "’": "nhay don cong",
    ";": "cham phay", ":": "hai cham", "?": "cham hoi", "!": "cham than",
    "-": "gach noi", "‐": "gach noi", "‑": "gach noi khong ngat",
    "–": "gach ngang", "—": "gach dai", "−": "dau tru",
    "→": "mui ten", "←": "mui ten",
}
EXEMPT_STYLES = {"CongThuc", "SqlCode", "TaiLieu"}
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

# Doc docx bang zipfile + ElementTree (khong can python-docx): lay dung w:t, bo w:instrText.
PARTS_RE = re.compile(r"^word/(document|header\d*|footer\d*)\.xml$")


def violations_in(text: str) -> list[tuple[int, str, str]]:
    return [(i, ch, FORBIDDEN[ch]) for i, ch in enumerate(text) if ch in FORBIDDEN]


def context(text: str, pos: int, width: int = 30) -> str:
    start = max(0, pos - width)
    return text[start:pos + width].replace("\n", " ")


def strip_md_syntax(line: str) -> str:
    """Bo cu phap rieng cua md, chi giu chu se hien trong Word."""
    line = re.sub(r"\[@[^\]]+\]", "", line)  # trich dan [@a; @b] thanh [1], [2] trong Word
    if line.startswith("::sign "):
        return " ".join(part.strip().lstrip("_") for part in line[7:].split(";"))
    if line.startswith("::"):
        return ""
    if line.startswith("!["):
        match = re.match(r"^!\[(.+)\]\((.+)\)$", line)
        return match.group(1) if match else line
    line = re.sub(r"^#\*? |^#{1,3} ", "", line)
    if line.startswith("TABLE "):
        # "TABLE -" la bang khong chu thich, dau gach chi la cu phap, khong hien trong Word.
        return "" if line.strip() == "TABLE -" else line[6:]
    if line.startswith("- "):
        return line[2:]
    if line.startswith("|"):
        cells = line.strip().strip("|").split("|")
        # Dong ngan cach tieu de bang dang |---|---| khong co trong bang cua script, nhung bo qua cho chac.
        if all(re.fullmatch(r"\s*:?-+:?\s*", c) for c in cells):
            return ""
        parts = []
        for cell in cells:
            for item in re.split(r"\s*<br>\s*", cell.strip()):
                parts.append(item[2:] if item.startswith("- ") else item)
        return " | ".join(parts)
    return line


def scan_md(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    # Thay khoi chu thich bang cung so dong trong de so dong bao loi van dung.
    text = re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    found = []
    in_sql = False
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.rstrip()
        if in_sql:
            in_sql = line.strip() != "```"
            continue
        if line.strip() == "```sql":
            in_sql = True
            continue
        if line.startswith("$$ "):
            continue
        if "[[" in line:
            found.append(f"{path.name}:{number}: con o can dien [[...]]")
        visible = strip_md_syntax(line)
        for pos, ch, name in violations_in(visible):
            found.append(f"{path.name}:{number}: {name} {ch!r} ...{context(visible, pos)}...")
    if in_sql:
        found.append(f"{path.name}: khoi ```sql khong dong")
    return found


def paragraph_style(p: ET.Element) -> str:
    ppr = p.find(f"{W}pPr")
    style = ppr.find(f"{W}pStyle") if ppr is not None else None
    return style.get(f"{W}val", "") if style is not None else ""


def scan_docx(path: Path) -> list[str]:
    found = []
    with zipfile.ZipFile(path) as zf:
        for part in sorted(n for n in zf.namelist() if PARTS_RE.match(n)):
            root = ET.fromstring(zf.read(part))
            for index, p in enumerate(root.iter(f"{W}p"), 1):
                style = paragraph_style(p)
                if style in EXEMPT_STYLES or style.upper().startswith("TOC"):
                    continue
                text = "".join(t.text or "" for t in p.iter(f"{W}t"))
                for pos, ch, name in violations_in(text):
                    found.append(f"{path.name}:{part}#p{index} [{style or 'Normal'}]: {name} {ch!r} ...{context(text, pos)}...")
    return found


def main(argv: list[str]) -> int:
    # Console Windows mac dinh cp1252, in tieng Viet se loi UnicodeEncodeError.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    files = [Path(a) for a in argv] or DEFAULT_FILES
    total = 0
    for path in files:
        if not path.exists():
            print(f"BO QUA (khong co file): {path}")
            continue
        found = scan_docx(path) if path.suffix.lower() == ".docx" else scan_md(path)
        for item in found:
            print(item)
        print(f"== {path.name}: {len(found)} vi pham")
        total += len(found)
    print(f"TONG: {total} vi pham")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
