"""Winter Arc: probability and DSA only (21 Dec 2026). Usage: python3 .patch_pd.py IN OUT EDITS_JSON"""
import re, sys, json
src = open(sys.argv[1], encoding="utf-8").read()
s = src
edits = []

def rep(a, b):
    global s
    assert s.count(a) == 1, (a[:100], s.count(a))
    s = s.replace(a, b)
    edits.append({"old_text": a, "new_text": b})

def line_of(prefix):
    m = re.search(r'^.*' + re.escape(prefix) + r'.*$', s, re.M)
    return m.group(0)

# 1-3 tracks, budgets, labels
rep('var ORDER=["dsa","prob","hw","build","trade"];', 'var ORDER=["dsa","prob"];')
old_bud = line_of('var BUD={full:')
rep(old_bud, 'var BUD={full:{dsa:4,prob:4,hw:0,build:0,trade:0},max:{dsa:4.5,prob:5.5,hw:0,build:0,trade:0},half:{dsa:2,prob:1.5,hw:0,build:0,trade:0},light:{dsa:1,prob:1,hw:0,build:0,trade:0},rest:{dsa:0,prob:0,hw:0,build:0,trade:0},off:{dsa:0,prob:0,hw:0,build:0,trade:0}};')
rep('TLAB={full:"Full power · 8.5h",max:"Max power · 10h",half:"Half power · 4h",', 'TLAB={full:"Full power · 8h",max:"Max power · 10h",half:"Half power · 3.5h",')
rep('[["full","Full power","8.5h: DSA 3, probability 2.5, hardware 1.5"],["max","Max power","10h, quant-heavy: probability 3.5, trading 1, DSA 3"]]',
    '[["full","Full power","8h: DSA 4, probability 4"],["max","Max power","10h, quant-heavy: probability 5.5, DSA 4.5"]]')
rep("2 of the 3 DSA hours go to the class", "2 of the 4 DSA hours go to the class")

# 4 probability block with the trading drills folded in; trading block removed
a = s.index("/* ---- PROBABILITY"); b = s.index("/* ---- BUILD ---- */")
c = s.index("/* ---- TRADING ---- */"); d = s.index("{id:\"h01\"", c)
def items(block):
    out = {}
    for ln in block.split("\n"):
        m = re.match(r'\{id:"([a-z0-9]+)"', ln.strip())
        if m: out[m.group(1)] = ln.strip().rstrip(",")
    return out
P = items(s[a:b]); T = items(s[c:d])
def tp(i, p=None):
    l = T[i].replace(',t:"trade",', ',t:"prob",', 1)
    if p is not None: l = re.sub(r',p:\d,', ',p:%d,' % p, l, count=1)
    return l
def pp(i, p=None):
    l = P[i]
    if p is not None: l = re.sub(r',p:\d,', ',p:%d,' % p, l, count=1)
    return l
order = [("p","p04"),("p","p06"),("t","t02"),("p","p08"),("p","p15"),("t","t08"),("p","p05"),("p","p09"),("t","t07"),
 ("p","p07"),("t","t01"),("p","p01"),("p","p40"),("p","p11"),("t","t03"),("p","p16"),("p","p10"),("t","t05"),
 ("p","p13"),("t","t22"),("p","p52"),("p","p53"),("p","p02"),("t","t09"),("p","p14"),("p","p12"),("t","t15"),
 ("p","p22"),("p","p17"),("t","t17"),("p","p48"),("p","p49"),("p","p26"),("t","t16"),("p","p18"),("p","p23"),
 ("p","p25"),("t","t18"),("p","p56"),("p","p58"),("p","p44"),("p","p30"),("p","p31"),("t","t21"),("p","p46"),("p","p33"),
 ("t","t06",2),("t","t04",2),("t","t11",2),("t","t12",2),("t","t14",2)]
lines = []; used = set()
for x in order:
    k, i = x[0], x[1]; p = x[2] if len(x) > 2 else None
    lines.append(tp(i, p) if k == "t" else pp(i, p)); used.add(i)
# the rest of probability in its current order (flex, then bonus)
for ln in s[a:b].split("\n"):
    m = re.match(r'\{id:"([a-z0-9]+)"', ln.strip())
    if m and m.group(1) not in used:
        lines.append(ln.strip().rstrip(",")); used.add(m.group(1))
for i in ["t10","t13","t19","t20"]:
    lines.append(tp(i, 3)); used.add(i)
assert used >= set(P) | set(T), (set(P) | set(T)) - used
head = "/* ---- PROBABILITY: Green Book and Mosteller, trader drills folded in, then test rehearsal ---- */\n"
new_prob = head + ",\n".join(lines) + ",\n\n"
old_prob = s[a:b]
rep(old_prob, new_prob)
c = s.index("/* ---- TRADING ---- */"); d = s.index("{id:\"h01\"", c)
old_trade = s[c:d]
rep(old_trade, "")
# drop every quest outside the two tracks
rep("];\n\n/* Deadlines: things to do by a date", "];\n/* only the tracks in ORDER are trained this winter */\nQ=Q.filter(function(q){return ORDER.indexOf(q.t)>=0});\n\n/* Deadlines: things to do by a date")

# 5 Power: hardware row out
row = re.search(r'    "<tr><td>Hardware core</td>.*?</td></tr>"\+\n', s).group(0)
rep(row, "")
# 6 Capsule: hardware and build shelves out, trading shelf renamed
hw = s[s.index('    panel("hw","Hardware","",'):s.index('    panel("build","Build","",')]
rep(hw, "")
bl_start = s.index('    panel("build","Build","",'); bl_end = s.index("\n}\n", bl_start)
bl = s[bl_start:bl_end]
# the build shelf is the last one; keep the closing of the return expression intact
tail = bl.rstrip()
assert tail.endswith(";"), tail[-80:]
# find the preceding '+' that joins it
prev = s.rfind("+\n", 0, bl_start)
old = s[prev:bl_end]
rep(old, ";")
rep('panel("trade","Trading skills","",', 'panel("trade","Trading drills, inside Probability","",')

rep(',"Your team put the flight computer in your hands. A rocket does not accept excuses. Build firmware they never have to think about."', "")
open(sys.argv[2], "w", encoding="utf-8").write(s)
json.dump(edits, open(sys.argv[3], "w"))
print("edits", len(edits), "bytes old_text", sum(len(e["old_text"]) for e in edits))
