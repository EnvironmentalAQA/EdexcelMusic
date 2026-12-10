"""Download every public Pearson Edexcel A level Music (9MU0) Component 3 (Appraising) question paper, mark scheme and
examiners' report into official-papers/ (June 2018 to June 2025, October 2020 and November 2021), plus the same-specification
AS (8MU0) Paper 3 papers of 2017-2019.  Components 1 (Performing) and 2 (Composing) are coursework: only their examiners'
reports are public.  The audio CDs (zips) and the resource booklets' recordings are linked on Pearson's site, not copied.
Clean names: EDX-9MU0-{01|02|03}-{QP|MS|ER|RB}-{SERIES}.pdf  (AS papers: series AS17, AS18, AS19)
Usage: python tools/fetch_edexcel.py
"""
import os, re, json, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "official-papers")
B1 = "https://qualifications.pearson.com/content/dam/pdf/A-Level/Music/2016/Exam-materials/"
B2 = "https://qualifications.pearson.com/content/dam/pdf/A%20Level/Music/2016/Exam-materials/"
UA = {"User-Agent": "Mozilla/5.0"}
# (file, clean name)
FILES = [
    ("9mu0-03-que-20250610", "03-QP-JUN25"), ("9mu0-03-rms-20250814", "03-MS-JUN25"), ("9mu0-01-pef-20250814", "01-ER-JUN25"),
    ("9mu0-02-pef-20250814", "02-ER-JUN25"), ("9mu0-03-pef-20250814", "03-ER-JUN25"),
    ("9mu0-03-que-20240702", "03-QP-JUN24"), ("9mu0-03-rms-20240815", "03-MS-JUN24"), ("9mu0-01-pef-20240815", "01-ER-JUN24"),
    ("9mu0-02-pef-20240815", "02-ER-JUN24"), ("9mu0-03-pef-20240815", "03-ER-JUN24"),
    ("9mu0-03-que-20230613", "03-QP-JUN23"), ("9mu0-03-rms-20230817", "03-MS-JUN23"), ("9mu0-01-pef-20230817", "01-ER-JUN23"),
    ("9mu0-02-pef-20230817", "02-ER-JUN23"), ("9mu0-03-pef-20230817", "03-ER-JUN23"),
    ("9mu0-03-que-20220615", "03-QP-JUN22"), ("9mu0-03-rms-20220818", "03-MS-JUN22"), ("9mu0-01-pef-20220818", "01-ER-JUN22"),
    ("9mu0-02-pef-20220818", "02-ER-JUN22"), ("9mu0-03-pef-20220818", "03-ER-JUN22"),
    ("9MU0_03_que_20211016", "03-QP-NOV21"), ("9MU0_03_rms_20211216", "03-MS-NOV21"), ("9MU0_03_pef_20211216", "03-ER-NOV21"),
    ("9MU0_03_que_20201017", "03-QP-OCT20"), ("9MU0_03_msc_20201217", "03-MS-OCT20"), ("9MU0_03_pef_20201217", "03-ER-OCT20"),
    ("B2:resource-booklet-a-level-9mu0-paper-3-october-2020", "03-RB-OCT20"),
    ("9MU0_03_que_20190615", "03-QP-JUN19"), ("9MU0_03_rms_20190815", "03-MS-JUN19"), ("9MU0_01_pef_20190815", "01-ER-JUN19"),
    ("9MU0_02_pef_20190815", "02-ER-JUN19"), ("9MU0_03_pef_20190815", "03-ER-JUN19"),
    ("9MU0_03_que_20180619", "03-QP-JUN18"), ("9MU0_03_rms_20180815", "03-MS-JUN18"), ("9MU0_01_pef_20180815", "01-ER-JUN18"),
    ("9MU0_02_pef_20180815", "02-ER-JUN18"), ("9MU0_03_pef_20180815", "03-ER-JUN18"),
    ("8MU0_03_que_20170522", "03-QP-AS17"), ("8MU0_03_rms_20170816", "03-MS-AS17"),
    ("8MU0_03_que_20180523", "03-QP-AS18"), ("8MU0_03_rms_20180815", "03-MS-AS18"),
    ("8MU0_03_que_20190521", "03-QP-AS19"), ("8MU0_03_rms_20190815", "03-MS-AS19"),
]
# Pearson's audio CDs for Paper 3 (zips of the exam recordings); later series are on the secure site only
AUDIO = {}
ZIPAUDIO = {"NOV21": "audio-cd-9mu0-paper-3-november-2021.zip", "JUN19": "Audio%20CD%20-%209MU0%20Paper%203%20-%20June%202019.zip",
            "JUN18": "Audio%20CD%20-%209MU0%20Paper%203%20-%20June%202018.zip"}
B3 = "https://qualifications.pearson.com/content/dam/pdf/A-Level/Music/Exam-materials/"


def url_of(f):
    return (B3 + f[3:] if f.startswith("B2:") else B1 + f) + ".pdf"


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180).read()


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = [{"name": f"EDX-9MU0-{c}.pdf", "url": url_of(f)} for f, c in FILES]
    for r in rows:
        path = os.path.join(OUT, r["name"])
        if os.path.exists(path) and os.path.getsize(path) > 10000:
            continue
        try:
            data = get(r["url"])
        except Exception as e:
            print("  ! failed:", r["name"], e)
            continue
        if not data.startswith(b"%PDF"):
            print("  ! not a PDF:", r["name"])
            continue
        open(path, "wb").write(data)
        print(f"  {r['name']:30s} {len(data) // 1024:6d} KB")
    json.dump({"files": rows, "audio": {**{s: (B2 + a[3:] if a.startswith("B2:") else B1 + a) for s, a in AUDIO.items()}, **{s: B1 + a for s, a in ZIPAUDIO.items()}, "OCT20": B3 + "audio-cd-9mu0-paper-3-october-2020.zip"}}, open(os.path.join(OUT, "manifest.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
