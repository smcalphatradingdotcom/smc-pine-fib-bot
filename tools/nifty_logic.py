"""Nifty multi-timeframe level logic for the daily market reel.
python tools/nifty_logic.py [market.json] [out.json] [--last=YYYY-MM-DD,O,H,L,C]

Idea (chart logic, education only): a level matters when bigger timeframes agree on it.
  * last session story: where it opened, low/high, where it closed inside the range
  * reference levels: previous month close/high/low, previous week close/high/low,
    daily swing highs/lows, unfilled opening gaps (close -> next open), round numbers
  * levels close together are merged into one ZONE with all its reasons
  * the zone that the last session's low / high touched explains the turn ("why it reversed")
  * the nearest zones below / above the close are the next support / resistance
Every number comes from market.json (yfinance). Prints a readable summary and writes JSON.
"""
import json, sys, pathlib, datetime as dt

ROOT = pathlib.Path(__file__).resolve().parent.parent
# --last YYYY-MM-DD,O,H,L,C adds/overrides the last session when yfinance daily rows lag (take it from a source you read)
args = [a for a in sys.argv[1:] if not a.startswith("--last")]
LASTROW = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--last=")), None)
src = pathlib.Path(args[0]) if len(args) > 0 else ROOT / "morning/data/market.json"
out = pathlib.Path(args[1]) if len(args) > 1 else ROOT / "morning/data/logic.json"
MK = json.loads(src.read_text())

D = MK.get("nd") if isinstance(MK.get("nd"), list) and len(MK["nd"]) > 60 else []
D = D + [r for r in MK["nifty"] if not D or r[0] > D[-1][0]]   # 1y daily lags a day sometimes: add newer rows
if LASTROW:
    p = LASTROW.split(","); row = [p[0]] + [float(x) for x in p[1:5]]
    D = [r for r in D if r[0] < row[0]] + [row]
def group(rows, key):   # weekly / monthly candles built from the daily rows (yfinance monthly rows can be wrong)
    g = {}
    for r in rows:
        k = key(dt.date.fromisoformat(r[0]))
        if k not in g: g[k] = [r[0], r[1], r[2], r[3], r[4]]
        else: g[k][2] = max(g[k][2], r[2]); g[k][3] = min(g[k][3], r[3]); g[k][4] = r[4]
    return [g[k] for k in sorted(g)]
W = group(D, lambda d: d - dt.timedelta(days=d.weekday()))
M = group(D, lambda d: (d.year, d.month))
last = D[-1]; day = last[0]; O, H, L, C = last[1:5]
prev = D[-2]
d0 = dt.date.fromisoformat(day)

def mon(d): return dt.date.fromisoformat(d).strftime("%b")

levels = []   # (price, reason, weight)
# previous completed month (monthly rows are dated the 1st of the month)
mrows = [r for r in M if dt.date.fromisoformat(r[0]).replace(day=1) < d0.replace(day=1)]
MONTH = M[-1]   # current month so far
if mrows:
    pm = mrows[-1]; n = mon(pm[0])
    levels += [(pm[4], f"{n} month close", 3), (pm[2], f"{n} month high", 2), (pm[3], f"{n} month low", 2)]
# previous completed week (weekly rows are dated the Monday of the week)
monday = d0 - dt.timedelta(days=d0.weekday())
wrows = [r for r in W if dt.date.fromisoformat(r[0]) < monday]
if wrows:
    pw = wrows[-1]
    levels += [(pw[4], "last week close", 2), (pw[2], "last week high", 2), (pw[3], "last week low", 2)]
    for r in wrows[-9:-1]:   # weekly closes of the 8 weeks before: big players remember them
        levels.append((r[4], f"weekly close {dt.date.fromisoformat(r[0]).strftime('%d %b')} week", 2))
# daily swing highs / lows (2 candles each side), last 60 sessions, before the last session
R = D[-62:]
for i in range(2, len(R) - 2):
    hi, lo = R[i][2], R[i][3]
    if hi >= max(r[2] for r in R[i - 2:i + 3]): levels.append((hi, f"swing high {R[i][0][8:]} {mon(R[i][0])}", 1))
    if lo <= min(r[3] for r in R[i - 2:i + 3]): levels.append((lo, f"swing low {R[i][0][8:]} {mon(R[i][0])}", 1))
# unfilled opening gaps (prev close -> open), size >= 0.1 %, last 40 sessions
gaps = []
G = D[-41:]
for i in range(1, len(G)):
    pc, op = G[i - 1][4], G[i][1]
    if abs(op - pc) / pc < 0.001: continue
    later = G[i:]
    if op < pc and max(r[2] for r in later) < pc:      # gap down never closed
        gaps.append((op, pc, f"gap down {G[i][0][8:]} {mon(G[i][0])}"))
    if op > pc and min(r[3] for r in later) > pc:      # gap up never closed
        gaps.append((pc, op, f"gap up {G[i][0][8:]} {mon(G[i][0])}"))
for a, b, why in gaps:
    levels += [(a, why, 2), (b, why, 2)]
# round numbers near price
step = 250
base = int(C // step) * step
for k in range(-4, 6):
    v = base + k * step
    levels.append((v, "round number" + (" (1000)" if v % 1000 == 0 else ""), 2 if v % 1000 == 0 else 1))

# merge into zones (levels within 0.2 % of each other)
levels.sort()
zones = []
for p, why, w in levels:
    if zones and p - zones[-1]["hi"] <= C * 0.002 and p - zones[-1]["lo"] <= C * 0.0035:
        z = zones[-1]; z["hi"] = max(z["hi"], p); z["why"].append(why); z["w"] += w
    else:
        zones.append({"lo": p, "hi": p, "why": [why], "w": w})
for z in zones:
    z["why"] = list(dict.fromkeys(z["why"])); z["lo"] = round(z["lo"], 2); z["hi"] = round(z["hi"], 2)

def near(z, p, tol=0.0015): return z["lo"] * (1 - tol) <= p <= z["hi"] * (1 + tol)
strong = [z for z in zones if z["w"] >= 2]
low_zone = next((z for z in strong if near(z, L)), None)
high_zone = next((z for z in strong if near(z, H)), None)
supports = sorted([z for z in strong if z["hi"] < C and not near(z, C, 0.0005)], key=lambda z: -z["hi"])[:3]
resist = sorted([z for z in strong if z["lo"] > C and not near(z, C, 0.0005)], key=lambda z: z["lo"])[:3]

pos = (C - L) / (H - L) if H > L else 0.5
story = {
    "day": day, "open": O, "high": H, "low": L, "close": C, "prev_close": prev[4],
    "change": round(C - prev[4], 2), "change_pct": round((C / prev[4] - 1) * 100, 2),
    "close_position": round(pos, 2),
    "close_note": "near day high" if pos > 0.75 else ("near day low" if pos < 0.25 else "middle of the range"),
    "bounce_from_low": round(C - L, 2), "fall_from_high": round(H - C, 2),
}
res = {"story": story, "month_so_far": MONTH, "last_week": wrows[-1] if wrows else None,
       "daily": D[-60:], "weekly": W[-20:], "low_reaction": low_zone, "high_reaction": high_zone,
       "supports": supports, "resistances": resist, "open_gaps": gaps, "zones": zones}
out.write_text(json.dumps(res, indent=1, ensure_ascii=False))

f = lambda z: f"{z['lo']:,.0f}" + ("" if round(z["lo"]) == round(z["hi"]) else f"–{z['hi']:,.0f}") + "  (" + ", ".join(z["why"]) + ")"
print(f"{day}: O {O:,.2f} H {H:,.2f} L {L:,.2f} C {C:,.2f}  ({story['change']:+,.2f}, {story['change_pct']:+.2f}%)  close {story['close_note']}")
print(f"  bounce from low {story['bounce_from_low']:,.0f} pts, fall from high {story['fall_from_high']:,.0f} pts")
print("WHY IT TURNED:")
print("  low  touched:", f(low_zone) if low_zone else "no strong zone at the low")
print("  high touched:", f(high_zone) if high_zone else "no strong zone at the high")
print("RESISTANCE ZONES (nearest first):"); [print("  ", f(z)) for z in resist]
print("SUPPORT ZONES (nearest first):"); [print("  ", f(z)) for z in supports]
print("UNFILLED GAPS:", [(round(a), round(b), w) for a, b, w in gaps])
print("written", out)
