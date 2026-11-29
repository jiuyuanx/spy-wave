#!/usr/bin/env python3
"""One-pass hama render producer: exec gen_wave_today.py's hama segment
(lines 3378-3970, verbatim) per day with hama_recipe.day_payload stubbed
to the precomputed one-pass payloads (hama_days.pkl). Output:
hama_render.pkl {day: {consts: [...], title: ..., title_e: ...}}"""
import sys, os, json, pickle, textwrap, time

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
sys.path.insert(0, os.path.join(ROOT, "envwer"))
import hama_recipe as hr

DAYS = pickle.load(open(os.path.join(BASE, "hama_days.pkl"), "rb"))
hr.day_payload = lambda ds, today_bars=None: (DAYS[ds], None)

GEN = os.path.join(ROOT, "gen_wave_today.py")
src_lines = open(GEN).read().split("\n")
SEG = textwrap.dedent("\n".join(src_lines[3376:3898]))   # hama section 3377..3898 (2026-11-29 悬浮窗浮盈四数 +38 行后)
SEG2 = textwrap.dedent("\n".join(src_lines[3983:4008]))  # const appends 3984..4008
assert "HAMA_SSL_FILLS" in SEG2
HELPER = textwrap.dedent("\n".join(src_lines[861:871]))  # def _dir_color (gen 862..871)
assert "_dir_color" in HELPER

OUT = os.path.join(BASE, "hama_render.pkl")
render = {}
if os.path.exists(OUT):
    render = pickle.load(open(OUT, "rb"))

SORTED_DAYS = sorted(DAYS)

def gap_texts(ds):
    bars = DAYS[ds]["bars"]
    prev = SORTED_DAYS[SORTED_DAYS.index(ds) - 1] if SORTED_DAYS.index(ds) else None
    if prev is None:
        gap = 0.0
    else:
        gap = bars[0][1] - DAYS[prev]["bars"][-1][4]
    ga = abs(gap)
    if ga < 5:
        gt = "不跳空"
    else:
        gt = f"{'上跳' if gap > 0 else '下跳'}{ga:.1f}点"
    if ga < 5:
        ge = "不跳空"
    elif gap > 0:
        ge = "{up|" + gt + "}"
    else:
        ge = "{dn|" + gt + "}"
    return gt, ge

def produce(ds):
    bars = DAYS[ds]["bars"]
    gt, ge = gap_texts(ds)
    _hi = max(b[2] for b in bars)
    _lo = min(b[3] for b in bars)
    _rng = _hi - _lo or 1.0
    ns = {"__file__": GEN, "day_str": ds, "WAVE_DATE": ds, "_idf": None,
          "_sw": [], "json": json, "os": os, "sys": sys,
          "_hi": _hi, "_lo": _lo, "_rng": _rng, "y_max_js": 0.0,
          "gap_txt": gt, "gap_e": ge,
          "_row_h": _rng * 0.075, "_base": _hi + _rng * 0.03}
    exec(compile(HELPER, "gen_helper", "exec"), ns)
    exec(compile(SEG, "gen_hama_segment", "exec"), ns)
    exec(compile(SEG2, "gen_hama_consts", "exec"), ns)
    consts = [l for l in ns["_sw"] if l.startswith("const HAMA_")]
    assert len(consts) == 25, (ds, len(consts))
    return {"consts": consts, "title": ns["hama_title_txt"],
            "title_e": ns["hama_title_echart"], "ymax_band": ns["y_max_js"]}

if __name__ == "__main__":
    todo = sys.argv[1:]
    if todo == ["--all"]:
        todo = sorted(d for d in DAYS if d >= "2024-01-02")
    t0 = time.time()
    for i, ds in enumerate(todo):
        if ds in render:
            continue
        render[ds] = produce(ds)
        if i % 50 == 0:
            pickle.dump(render, open(OUT, "wb"))
            print(f"{ds} ok ({i+1}/{len(todo)}, {time.time()-t0:.0f}s)", flush=True)
    pickle.dump(render, open(OUT, "wb"))
    print(f"done: {len(render)} days rendered, {time.time()-t0:.0f}s")
