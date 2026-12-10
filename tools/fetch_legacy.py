"""Download the old-specification papers listed in bank/legacy_spec.py into official-papers/legacy/.

    python tools/fetch_legacy.py          # fetch anything missing
    python tools/fetch_legacy.py --list   # just print what would be fetched

Sources (SOURCES in bank/legacy_spec.py) are either
  ("pmt", "<subject path>/<unit page>", "UNIT")  - a Physics & Maths Tutor past-paper page; every
                                                    "<Month> <Year> QP|MS - ..." PDF on it is taken,
  ("pmt", "<page>", [(regex, "UNIT"), ...])      - the same, but each file name is matched against the regexes
                                                    and goes to the first unit that matches (unmatched files skipped),
  ("pmtdir", "<page>", ...)                       - as "pmt" for PMT's other page style (/<page>/ under the site root), or
  ("url", "<pdf url>", "UNIT", "QP|MS|INS", "SERIES") - one file.
Files are saved as LEG-<UNIT>-<KIND>-<SERIES>.pdf with a manifest (name -> source url) so the site can link the
original.  Only PDFs are fetched; nothing is executed."""
import json, os, re, sys, time, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from bank.legacy_spec import SOURCES

DEST = os.path.join(ROOT, "official-papers", "legacy")
UA = {"User-Agent": "Mozilla/5.0 (revision-site legacy fetch)"}
MONTHS = {"january": "JAN", "february": "FEB", "march": "MAR", "may": "MAY", "june": "JUN", "october": "OCT", "november": "NOV", "summer": "JUN", "winter": "JAN"}


def get(url, binary=False):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        b = r.read()
    return b if binary else b.decode("utf-8", "replace")


def pmt_files(page, unit, base="https://www.physicsandmathstutor.com/past-papers/"):
    html = get(base + page.strip("/") + "/")
    out = []
    for href in sorted(set(re.findall(r'href="(https://pmt\.physicsandmathstutor\.com/download/[^"]+\.pdf)"', html))):
        name = urllib.parse.unquote(href.rsplit("/", 1)[1])
        m = re.match(r"(January|February|March|May|June|October|November|Summer|Winter)\s+(\d{4})\s+(QP|MS|Insert|INS)\b", name, re.I)
        if not m:
            continue
        u = unit
        if isinstance(unit, (list, tuple)):
            u = next((v for rx, v in unit if re.search(rx, urllib.parse.unquote(href), re.I)), None)   # matched on the whole link
            if not u:
                continue
        kind = {"insert": "INS", "ins": "INS"}.get(m.group(3).lower(), m.group(3).upper())
        series = MONTHS[m.group(1).lower()] + m.group(2)[2:]
        out.append((href, u, kind, series))
    return out


def plan():
    todo = []
    for src in SOURCES:
        if src[0] == "pmt":
            todo += pmt_files(src[1], src[2])
            time.sleep(1)
        elif src[0] == "pmtdir":
            todo += pmt_files(src[1], src[2], "https://www.physicsandmathstutor.com/")
            time.sleep(1)
        elif src[0] == "url":
            todo.append((src[1], src[2], src[3], src[4]))
    return todo


def main():
    os.makedirs(DEST, exist_ok=True)
    man_path = os.path.join(DEST, "manifest.json")
    manifest = json.load(open(man_path, encoding="utf-8")) if os.path.exists(man_path) else {}
    todo = plan()
    if "--list" in sys.argv:
        for t in todo:
            print(*t)
        print(len(todo), "files")
        return
    got = 0
    for url, unit, kind, series in todo:
        name = f"LEG-{unit}-{kind}-{series}.pdf"
        path = os.path.join(DEST, name)
        manifest[name] = url
        if os.path.exists(path) and os.path.getsize(path) > 1000:
            continue
        try:
            b = get(url.replace(" ", "%20"), binary=True)
        except Exception as e:
            print("  !", name, e)
            continue
        if not b.startswith(b"%PDF"):
            print("  ! not a PDF:", name)
            continue
        open(path, "wb").write(b)
        got += 1
        print("  +", name, f"{len(b) // 1024} KB")
        time.sleep(0.7)
    json.dump(manifest, open(man_path, "w", encoding="utf-8"), indent=1)
    print(f"{got} downloaded; {len(manifest)} in manifest")


if __name__ == "__main__":
    main()
