#!/usr/bin/env python3
"""悬浮窗浮盈四数回填 (2026-11-29): 一次跑全部日页, 每页只动两处 —
1) const HAMA_TIP 行换成新渲染的 (含 pf 字段, 来自 hama_render.pkl);
2) THEME 悬浮窗 wrapper 的 hama 分支在 bgx 行后插入 pf 五行动画代码
   (与 gen_wave_today.py 现行 wrapper 逐字一致)。
锚点必须恰好命中一次, 否则该页记 failed 原样不动。已带 pf 的页跳过。"""
import os, re, sys, json, pickle

BASE = os.path.dirname(os.path.abspath(__file__))
WT = os.path.expanduser("~/workspace/gh-pages-live15")
RENDER = pickle.load(open(os.path.join(BASE, "hama_render.pkl"), "rb"))

ANCHOR = ("（' + h.col + '）';\nif (h.bgx) s2 += '<br/>' + h.bgx;\n"
          "if (h.why) s2 += '<br/>' + h.why;")
PF_JS = (" if (h.pf) { s2 += '<br/>当前浮盈 ' + h.pf.cur.toFixed(1) + '%'; "
         "s2 += '<br/>盈利峰值 ' + h.pf.pk.toFixed(1) + '%'; "
         "s2 += '<br/>回吐比例 ' + (h.pf.gb !== null && h.pf.gb !== undefined "
         "? h.pf.gb.toFixed(1) + '%' : '-'); "
         "s2 += '<br/>亏损峰值 ' + h.pf.tr.toFixed(1) + '%'; "
         "s2 += '<br/>回弹比例 ' + (h.pf.rb !== null && h.pf.rb !== undefined "
         "? h.pf.rb.toFixed(1) + '%' : '-'); }")
INSERT = ("（' + h.col + '）';\nif (h.bgx) s2 += '<br/>' + h.bgx;" + PF_JS +
          "\nif (h.why) s2 += '<br/>' + h.why;")

days = sorted(f[:-5] for f in os.listdir(WT)
              if re.fullmatch(r"\d{4}-\d{2}-\d{2}\.html", f)
              and f[:-5] >= "2024-01-02")
print("pages in scope:", len(days))
done, already, nopay, failed = [], [], [], []
for ds in days:
    p = os.path.join(WT, ds + ".html")
    if ds not in RENDER:
        nopay.append(ds)
        continue
    html = open(p, encoding="utf-8", errors="ignore").read()
    if "盈利峰值" in html:
        already.append(ds)
        continue
    # 1) HAMA_TIP const 行
    tip_line = next((l for l in RENDER[ds]["consts"]
                     if l.startswith("const HAMA_TIP = ")), None)
    if tip_line is None:
        failed.append((ds, "no tip const in render"))
        continue
    lines = html.split("\n")
    idx = [i for i, l in enumerate(lines) if l.startswith("const HAMA_TIP = ")]
    if len(idx) != 1:
        failed.append((ds, f"tip const lines: {len(idx)}"))
        continue
    # 2) wrapper 锚点 (2026-11-20 一页是更早的 gen 版: hama 分支还没有
    # bgx 行, 用后备锚点把 bgx 行与 pf 行一并补齐到现行模板)
    anchor, insert = ANCHOR, INSERT
    if html.count(anchor) != 1:
        fb = ("（' + h.col + '）';\nif (h.why) s2 += '<br/>' + h.why;")
        if html.count(fb) == 1:
            anchor = fb
            insert = ("（' + h.col + '）';\nif (h.bgx) s2 += '<br/>' + h.bgx;"
                      + PF_JS + "\nif (h.why) s2 += '<br/>' + h.why;")
        else:
            failed.append((ds, f"wrapper anchor: {html.count(ANCHOR)}"))
            continue
    lines[idx[0]] = tip_line
    out = "\n".join(lines).replace(anchor, insert, 1)
    # 无单日 (FOMC 等) 的 tip const 本就没有 pf, 只验 wrapper 插入
    assert "盈利峰值" in out and ('"pf"' not in tip_line or '"pf"' in out)
    open(p, "w", encoding="utf-8").write(out)
    done.append(ds)
print("refreshed:", len(done), "| already:", len(already),
      "| no-payload:", len(nopay), "| failed:", len(failed))
print("no-payload days:", nopay)
for ds, why in failed:
    print("FAIL", ds, why)
json.dump({"done": done, "already": already, "nopay": nopay,
           "failed": failed},
          open(os.path.join(BASE, "tip_refresh_result.json"), "w"))
