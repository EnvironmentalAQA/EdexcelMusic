"""Old-specification papers that still test the current 9MU0 content: none are used.

The legacy Edexcel GCE Music (examined to 2017) had two listening units, 6MU03 Developing Musical Understanding and
6MU06 Further Musical Understanding.  Pearson now hosts only their mark schemes and examiners' reports, not the
question papers.  Their questions also do not fit 9MU0: Section A needs the old exam CD (the recordings are not
available) and Sections B and C are on the set works of the old New Anthology of Music, which 9MU0 replaced.
So SOURCES is empty and the site shows no older-specification section.
"""
BOARD = "Edexcel"
SPEC = "9MU0"
OLD_SPEC = "Edexcel GCE Music (to 2017)"
LAYOUT = "edexcel"
SOURCES = []
UNITS = {"6MU03": "Unit 3 · Developing Musical Understanding", "6MU06": "Unit 6 · Further Musical Understanding"}
OFFSPEC = []
QWORD = False
HEADINGS = r"^(SECTION [A-C]\b)"
DROP_Q = {}
UNIT_TOPICS = {"6MU03": [], "6MU06": []}
KW_ONLY = set()
REPLACE_KW = {}
PART_MIN = 12
