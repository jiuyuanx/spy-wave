#!/usr/bin/env python3
"""Lossless structural slimming for gen_wave_today day pages.

The day page embeds the same day's base data once per strategy section
(1m closes / OHLC / QQE / envelope channel / tooltip tables).  This module
rewrites the fattest data declarations into a shared-base + tiny runtime
builder form.  Every rewrite is *value exact*:

* all numbers/strings are re-emitted using their original literal tokens,
  so the JS doubles/strings the page computes with are bit-identical;
* each transform is simulated in Python against the parsed original and
  only applied when the reconstruction is deep-equal;
* any block that does not match the expected shape is left untouched;
* on any unexpected error the original html is returned unchanged.

Transforms
  T1 HAMA_LINE_SEGS : 69 full-length (mostly null) segment arrays ->
                      [start, values] slices, expanded back at runtime.
  T2 HAMA_TIP       : 390-entry per-bar dict -> shared arrays + string
                      dictionaries (bgx has ~25 unique values, col 3).
  T3 ENVELOPE_SETS  : the 3 sets' TIP tables share o/h/l/c/up/mid/lo
                      verbatim -> one shared base (__SLIM_ETB) + per-set
                      why dictionaries; ENVELOPE_UPPER/LOWER/CHANMID_1M
                      and ENVELOPE_WER become references to the base /
                      champion set.
  T4 HAMA_QQE       : [{value,itemStyle:{color}}...] wraps the very same
                      hist stored in ENVELOPE_QQE1M -> shared hist
                      (__SLIM_Q1H) + 1-char color codes; ENVELOPE_QQE1M's
                      own hist becomes a reference to the shared array.
  T5 HAMA_TIMES1M   : identical to ENVELOPE_TIMES1M -> reference.
  T6 STVX_*         : MAINUP/MAINUP_F/MAINDN/MAINDN_F duplicate
                      UPPER/UPPER_F/LOWER/LOWER_F -> references.
  T7 barInfo        : per-3m-bar dict -> arrays + shared `vals` (qqe)
                      and `times` axes already present in the page.

Public entry: slim_html(html) -> str (never raises).
"""

import re

__all__ = ["slim_html"]


# --------------------------------------------------------------------------
# JS literal parsing (subset: numbers, strings, bool, null, arrays, objects)
# Nodes keep the original raw token text so re-emission is byte-exact.
#   {'k':'num','raw':..,'v':float} {'k':'str','raw':..,'v':decoded}
#   {'k':'bool','v':bool} {'k':'null'}
#   {'k':'arr','items':[node]} {'k':'obj','items':[(key_v,node)],'span':(s,e)}
# --------------------------------------------------------------------------

class ParseFail(Exception):
    pass


_NUM_RE = re.compile(r"-?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?")
_ID_RE = re.compile(r"[A-Za-z_$][\w$]*")


def _decode_str(raw):
    """Decode a JS string literal (raw includes the quotes)."""
    q = raw[0]
    body = raw[1:-1]
    out = []
    i = 0
    while i < len(body):
        c = body[i]
        if c != "\\":
            out.append(c)
            i += 1
            continue
        i += 1
        if i >= len(body):
            raise ParseFail("trailing backslash")
        e = body[i]
        i += 1
        if e == "n":
            out.append("\n")
        elif e == "r":
            out.append("\r")
        elif e == "t":
            out.append("\t")
        elif e == "b":
            out.append("\b")
        elif e == "f":
            out.append("\f")
        elif e == "v":
            out.append("\v")
        elif e == "0":
            out.append("\0")
        elif e == "x":
            out.append(chr(int(body[i:i + 2], 16)))
            i += 2
        elif e == "u":
            if i < len(body) and body[i] == "{":
                j = body.index("}", i)
                out.append(chr(int(body[i + 1:j], 16)))
                i = j + 1
            else:
                out.append(chr(int(body[i:i + 4], 16)))
                i += 4
        elif e == "\n":
            pass
        else:
            out.append(e)
    return "".join(out)


class _Parser:
    def __init__(self, text, pos=0):
        self.s = text
        self.i = pos

    def ws(self):
        s, n = self.s, len(self.s)
        while self.i < n and s[self.i] in " \t\r\n":
            self.i += 1

    def parse(self):
        self.ws()
        node = self.value()
        self.ws()
        return node

    def value(self):
        s = self.s
        if self.i >= len(s):
            raise ParseFail("eof")
        c = s[self.i]
        if c == "[":
            return self.array()
        if c == "{":
            return self.obj()
        if c == '"' or c == "'":
            raw = self.string_raw()
            return {"k": "str", "raw": raw, "v": _decode_str(raw)}
        if c == "-" or c.isdigit() or c == ".":
            m = _NUM_RE.match(s, self.i)
            if not m:
                raise ParseFail("bad number")
            raw = m.group(0)
            self.i = m.end()
            try:
                v = float(raw)
            except ValueError:
                raise ParseFail("bad number value")
            return {"k": "num", "raw": raw, "v": v}
        for word, node in (("true", {"k": "bool", "v": True}),
                           ("false", {"k": "bool", "v": False}),
                           ("null", {"k": "null"})):
            if s.startswith(word, self.i):
                j = self.i + len(word)
                if j < len(s) and (s[j].isalnum() or s[j] in "_$"):
                    break
                self.i = j
                return node
        raise ParseFail("unexpected char %r" % c)

    def string_raw(self):
        s = self.s
        q = s[self.i]
        j = self.i + 1
        n = len(s)
        while j < n:
            c = s[j]
            if c == "\\":
                j += 2
                continue
            if c == q:
                raw = s[self.i:j + 1]
                self.i = j + 1
                return raw
            if c == "\n":
                raise ParseFail("newline in string")
            j += 1
        raise ParseFail("unterminated string")

    def array(self):
        start = self.i
        self.i += 1
        items = []
        while True:
            self.ws()
            if self.i < len(self.s) and self.s[self.i] == "]":
                self.i += 1
                break
            items.append(self.value())
            self.ws()
            if self.i < len(self.s) and self.s[self.i] == ",":
                self.i += 1
                continue
            if self.i < len(self.s) and self.s[self.i] == "]":
                self.i += 1
                break
            raise ParseFail("array separator")
        return {"k": "arr", "items": items, "span": (start, self.i)}

    def obj(self):
        start = self.i
        self.i += 1
        items = []
        while True:
            self.ws()
            if self.i < len(self.s) and self.s[self.i] == "}":
                self.i += 1
                break
            if self.i >= len(self.s):
                raise ParseFail("obj eof")
            c = self.s[self.i]
            if c == '"' or c == "'":
                raw = self.string_raw()
                key = _decode_str(raw)
            else:
                m = _ID_RE.match(self.s, self.i)
                if not m:
                    raise ParseFail("bad key")
                key = m.group(0)
                self.i = m.end()
            self.ws()
            if self.i >= len(self.s) or self.s[self.i] != ":":
                raise ParseFail("obj colon")
            self.i += 1
            val = self.parse()
            items.append((key, val))
            self.ws()
            if self.i < len(self.s) and self.s[self.i] == ",":
                self.i += 1
                continue
            if self.i < len(self.s) and self.s[self.i] == "}":
                self.i += 1
                break
            raise ParseFail("obj separator")
        return {"k": "obj", "items": items, "span": (start, self.i)}


def to_py(node):
    """Parsed node -> plain python value (dict key order preserved)."""
    k = node["k"]
    if k in ("num", "str", "bool"):
        return node["v"]
    if k == "null":
        return None
    if k == "arr":
        return [to_py(x) for x in node["items"]]
    if k == "obj":
        return {key: to_py(v) for key, v in node["items"]}
    raise ParseFail("kind %s" % k)


def py_eq(a, b):
    if isinstance(a, float) or isinstance(b, float):
        return isinstance(a, (int, float)) and isinstance(b, (int, float)) \
            and not isinstance(a, bool) and not isinstance(b, bool) and a == b
    if isinstance(a, dict) and isinstance(b, dict):
        return list(a.keys()) == list(b.keys()) and \
            all(py_eq(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(py_eq(x, y) for x, y in zip(a, b))
    return type(a) is type(b) and a == b


# --------------------------------------------------------------------------
# text scanning helpers
# --------------------------------------------------------------------------

def _match_bracket(text, i):
    """text[i] in '[{' -> index just past the matching close, or None."""
    pairs = {"[": "]", "{": "}"}
    stack = [pairs[text[i]]]
    j = i + 1
    n = len(text)
    while j < n:
        c = text[j]
        if c == '"' or c == "'":
            q = c
            j += 1
            while j < n:
                if text[j] == "\\":
                    j += 2
                    continue
                if text[j] == q:
                    break
                j += 1
            if j >= n:
                return None
        elif c == "`":
            return None
        elif c in pairs:
            stack.append(pairs[c])
        elif c in "]}":
            if c != stack[-1]:
                return None
            stack.pop()
            if not stack:
                return j + 1
        j += 1
    return None


def _scan_string_end(text, i):
    q = text[i]
    j = i + 1
    n = len(text)
    while j < n:
        if text[j] == "\\":
            j += 2
            continue
        if text[j] == q:
            return j + 1
        j += 1
    return None


def _skip_ws(text, i):
    n = len(text)
    while i < n and text[i] in " \t\r\n":
        i += 1
    return i


def _scan_scalar_end(text, i):
    depth = 0
    n = len(text)
    j = i
    while j < n:
        c = text[j]
        if c == '"' or c == "'":
            j = _scan_string_end(text, j)
            if j is None:
                return None
            continue
        if c == "`":
            return None
        if c in "[{(":
            depth += 1
        elif c in "]})":
            if depth == 0:
                return j
            depth -= 1
        elif c == "," and depth == 0:
            return j
        j += 1
    return j


def obj_entries(text, start):
    """Yield (key, vstart, vend) for depth-1 entries of object at start."""
    if text[start] != "{":
        return None
    out = []
    i = start + 1
    n = len(text)
    while True:
        i = _skip_ws(text, i)
        if i >= n:
            return None
        if text[i] == "}":
            return out
        if text[i] in "\"'":
            kend = _scan_string_end(text, i)
            if kend is None:
                return None
            key = _decode_str(text[i:kend])
            i = kend
        else:
            m = _ID_RE.match(text, i)
            if not m:
                return None
            key = m.group(0)
            i = m.end()
        i = _skip_ws(text, i)
        if i >= n or text[i] != ":":
            return None
        i = _skip_ws(text, i + 1)
        vstart = i
        if text[i] in "[{":
            vend = _match_bracket(text, i)
            if vend is None:
                return None
        elif text[i] in "\"'":
            vend = _scan_string_end(text, i)
            if vend is None:
                return None
        else:
            vend = _scan_scalar_end(text, i)
            if vend is None:
                return None
        out.append((key, vstart, vend))
        i = _skip_ws(text, vend)
        if i < n and text[i] == ",":
            i += 1
            continue
        if i < n and text[i] == "}":
            return out
        return None


_DECL_RES = {}


def find_decl(text, name):
    """(decl_start, value_start, value_end) of `const NAME = <bracketed>`."""
    rx = _DECL_RES.get(name)
    if rx is None:
        rx = re.compile(r"(?:const|var|let)\s+" + re.escape(name) +
                        r"(?![\w$])\s*=\s*")
        _DECL_RES[name] = rx
    m = rx.search(text)
    if not m:
        return None
    vs = m.end()
    if vs >= len(text) or text[vs] not in "[{":
        return None
    ve = _match_bracket(text, vs)
    if ve is None:
        return None
    return (m.start(), vs, ve)


def parse_span(text, vs, ve):
    p = _Parser(text, vs)
    node = p.parse()
    if p.i != ve:
        raise ParseFail("span mismatch")
    return node


def _dict_encode(str_nodes):
    """[str node] -> (dict raw list, idx list, dict decoded values)."""
    d = {}
    raws = []
    vals = []
    idx = []
    for nd in str_nodes:
        v = nd["v"]
        if v not in d:
            d[v] = len(raws)
            raws.append(nd["raw"])
            vals.append(v)
        idx.append(d[v])
    return raws, idx, vals


def _arr_lit(raws):
    return "[" + ",".join(raws) + "]"


def _num_arr_lit(nodes):
    return _arr_lit([nd["raw"] for nd in nodes])


# --------------------------------------------------------------------------
# builders injected (once) before the first script that needs them
# --------------------------------------------------------------------------

_BUILDERS = {
    "segs": (
        "function __SLIM_segs(a){return a.map(function(s){"
        "var d=new Array(s[3]).fill(null);"
        "for(var i=0;i<s[5].length;i++)d[s[4]+i]=s[5][i];"
        "return {name:s[0],w:s[1],c:s[2],d:d};});}"
    ),
    "tip": (
        "function __SLIM_tip(t,o,c,q,cd,ci,bd,bi,wd,wi,pc,pp,pg,pt,pr){"
        "var r={};for(var i=0;i<t.length;i++){var e={o:o[i],c:c[i],qqe:q[i],"
        "col:cd[ci[i]],bgx:bd[bi[i]],why:wd[wi[i]]};"
        "if(pc[i]!==null)e.pf={cur:pc[i],pk:pp[i],gb:pg[i],tr:pt[i],rb:pr[i]};"
        "r[t[i]]=e;}return r;}"
    ),
    "etip": (
        "function __SLIM_etip(wd,wi){var B=__SLIM_ETB,r={};"
        "for(var i=0;i<B.t.length;i++)r[B.t[i]]={o:B.o[i],h:B.h[i],l:B.l[i],"
        "c:B.c[i],up:B.up[i],mid:B.mid[i],lo:B.lo[i],why:wd[wi[i]]};return r;}"
    ),
    "qqe": (
        "function __SLIM_qqe(){var r=[];"
        "for(var i=0;i<__SLIM_Q1H.length;i++){"
        "var v=(i in __SLIM_QOV)?__SLIM_QOV[i]:__SLIM_Q1H[i];"
        "if(v===null)r.push(null);"
        "else r.push({value:v,itemStyle:{color:__SLIM_QPAL[+__SLIM_Q1C.charAt(i)]}});}"
        "return r;}"
    ),
    "bar": (
        "function __SLIM_bar(o,h,l,c,cd,ci,acts){var r={};"
        "for(var i=0;i<times.length;i++)r[times[i]]={o:o[i],h:h[i],l:l[i],"
        "c:c[i],qqe:vals[i],col:cd[ci[i]],acts:acts[i]||[]};return r;}"
    ),
}


class _Ctx:
    def __init__(self, text):
        self.text = text
        self.edits = []          # (start, end, replacement)
        self.builders = []       # builder keys, in first-use order
        self.consts = []         # injected const declarations
        self.applied = []

    def use_builder(self, key):
        if key not in self.builders:
            self.builders.append(key)

    def add_const(self, decl):
        self.consts.append(decl)

    def edit(self, start, end, replacement, tag):
        self.edits.append((start, end, replacement))
        self.applied.append(tag)

    def render(self):
        if not self.edits:
            return self.text
        edits = sorted(self.edits, key=lambda e: e[0], reverse=True)
        out = self.text
        last_start = len(out) + 1
        for s, e, rep in edits:
            if e > last_start:
                raise ValueError("overlapping edits")
            out = out[:s] + rep + out[e:]
            last_start = s
        if self.builders or self.consts:
            parts = []
            parts.extend(self.consts)
            parts.extend(_BUILDERS[k] for k in self.builders)
            helper = "<script>\n" + "\n".join(parts) + "\n</script>\n"
            first_edit = min(s for s, _, _ in self.edits)
            tag = out.rfind("<script", 0, first_edit)
            if tag < 0:
                raise ValueError("no script tag for helpers")
            out = out[:tag] + helper + out[tag:]
        return out


# --------------------------------------------------------------------------
# T1: HAMA_LINE_SEGS slice encoding
# --------------------------------------------------------------------------

def _t1_line_segs(ctx):
    text = ctx.text
    d = find_decl(text, "HAMA_LINE_SEGS")
    if not d:
        return
    _, vs, ve = d
    try:
        node = parse_span(text, vs, ve)
    except ParseFail:
        return
    if node["k"] != "arr" or not node["items"]:
        return
    spec = []
    rebuilt = []
    for seg in node["items"]:
        if seg["k"] != "obj":
            return
        kv = dict(seg["items"])
        if set(kv) != {"name", "w", "c", "d"}:
            return
        if kv["name"]["k"] != "str" or kv["c"]["k"] != "str":
            return
        if kv["w"]["k"] != "num" or kv["d"]["k"] != "arr":
            return
        darr = kv["d"]["items"]
        for x in darr:
            if x["k"] not in ("num", "null"):
                return
        nz = [i for i, x in enumerate(darr) if x["k"] == "num"]
        if nz:
            start = nz[0]
            if nz != list(range(start, nz[-1] + 1)):
                return  # non-contiguous: not our shape
            vals = darr[start:nz[-1] + 1]
        else:
            start, vals = 0, []
        spec.append((kv["name"], kv["w"], kv["c"], len(darr), start, vals))
        full = [None] * len(darr)
        for i, x in enumerate(vals):
            full[start + i] = x["v"]
        rebuilt.append({"name": kv["name"]["v"], "w": kv["w"]["v"],
                        "c": kv["c"]["v"], "d": full})
    if not py_eq(to_py(node), rebuilt):
        return
    parts = []
    for name, w, c, ln, start, vals in spec:
        parts.append("[%s,%s,%s,%d,%d,%s]" % (
            name["raw"], w["raw"], c["raw"], ln, start, _num_arr_lit(vals)))
    ctx.use_builder("segs")
    ctx.edit(vs, ve, "__SLIM_segs([%s])" % ",".join(parts), "T1")


# --------------------------------------------------------------------------
# T2: HAMA_TIP dictionary rebuild
# --------------------------------------------------------------------------

def _t2_hama_tip(ctx):
    text = ctx.text
    d = find_decl(text, "HAMA_TIP")
    if not d:
        return
    _, vs, ve = d
    try:
        node = parse_span(text, vs, ve)
    except ParseFail:
        return
    if node["k"] != "obj" or not node["items"]:
        return
    times_raw, o_raw, c_raw, q_raw = [], [], [], []
    col_nodes, bgx_nodes, why_nodes = [], [], []
    pf_cols = {f: [] for f in ("cur", "pk", "gb", "tr", "rb")}
    for key, val in node["items"]:
        if val["k"] != "obj":
            return
        kv = dict(val["items"])
        if set(kv) not in ({"o", "c", "qqe", "col", "bgx", "why"},
                           {"o", "c", "qqe", "col", "bgx", "why", "pf"}):
            return
        if kv["o"]["k"] != "num" or kv["c"]["k"] != "num" \
                or kv["qqe"]["k"] != "num":
            return
        if kv["col"]["k"] != "str" or kv["bgx"]["k"] != "str" \
                or kv["why"]["k"] != "str":
            return
        times_raw.append(_js_str(key))
        o_raw.append(kv["o"]["raw"])
        c_raw.append(kv["c"]["raw"])
        q_raw.append(kv["qqe"]["raw"])
        col_nodes.append(kv["col"])
        bgx_nodes.append(kv["bgx"])
        why_nodes.append(kv["why"])
        if "pf" in kv:
            pf = kv["pf"]
            if pf["k"] != "obj":
                return
            pkv = dict(pf["items"])
            if set(pkv) != set(pf_cols):
                return
            if pkv["cur"]["k"] != "num":
                return
            for f in pf_cols:
                nd = pkv[f]
                if nd["k"] not in ("num", "null"):
                    return
                pf_cols[f].append(nd["raw"] if nd["k"] == "num" else "null")
        else:
            for f in pf_cols:
                pf_cols[f].append("null")
    cd, ci, cdv = _dict_encode(col_nodes)
    bd, bi, bdv = _dict_encode(bgx_nodes)
    wd, wi, wdv = _dict_encode(why_nodes)
    # simulate
    sim = {}
    for i, (key, val) in enumerate(node["items"]):
        e = {"o": float(o_raw[i]), "c": float(c_raw[i]),
             "qqe": float(q_raw[i]),
             "col": cdv[ci[i]], "bgx": bdv[bi[i]],
             "why": wdv[wi[i]]}
        if "pf" in dict(val["items"]):
            pkv = dict(dict(val["items"])["pf"]["items"])
            e["pf"] = {f: (pkv[f]["v"] if pkv[f]["k"] == "num" else None)
                       for f in ("cur", "pk", "gb", "tr", "rb")}
        sim[key] = e
    if not py_eq(to_py(node), sim):
        return
    rep = "__SLIM_tip(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)" % (
        _arr_lit(times_raw), _arr_lit(o_raw), _arr_lit(c_raw),
        _arr_lit(q_raw), _arr_lit(cd), _arr_lit([str(x) for x in ci]),
        _arr_lit(bd), _arr_lit([str(x) for x in bi]),
        _arr_lit(wd), _arr_lit([str(x) for x in wi]),
        _arr_lit(pf_cols["cur"]), _arr_lit(pf_cols["pk"]),
        _arr_lit(pf_cols["gb"]), _arr_lit(pf_cols["tr"]),
        _arr_lit(pf_cols["rb"]))
    if len(rep) >= ve - vs:
        return
    ctx.use_builder("tip")
    ctx.edit(vs, ve, rep, "T2")


def _js_str(s):
    out = ['"']
    for ch in s:
        if ch == '"':
            out.append('\\"')
        elif ch == "\\":
            out.append("\\\\")
        elif ord(ch) < 0x20:
            out.append("\\u%04x" % ord(ch))
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


# --------------------------------------------------------------------------
# T3: ENVELOPE_SETS shared TIP base + aliases
# --------------------------------------------------------------------------

_TIP_FIELDS = ("o", "h", "l", "c", "up", "mid", "lo")


def _t3_envelope(ctx):
    text = ctx.text
    d = find_decl(text, "ENVELOPE_SETS")
    if not d:
        return
    _, vs, ve = d
    sets = obj_entries(text, vs)
    if not sets or len(sets) < 2:
        return
    tips = {}       # set name -> (tip_vstart, tip_vend, parsed node)
    wers = {}       # set name -> parsed node
    for name, s0, s1 in sets:
        entries = obj_entries(text, s0)
        if not entries:
            return
        for key, v0, v1 in entries:
            if key == "TIP":
                try:
                    tips[name] = (v0, v1, parse_span(text, v0, v1))
                except ParseFail:
                    return
            elif key == "WER":
                try:
                    wers[name] = parse_span(text, v0, v1)
                except ParseFail:
                    wers[name] = None
    if len(tips) != len(sets):
        return
    names = [n for n, _, _ in sets]
    base_name = names[0]
    base = tips[base_name][2]
    if base["k"] != "obj" or not base["items"]:
        return
    base_keys = [k for k, _ in base["items"]]
    # validate every set's TIP: same keys, same shared fields
    for name in names:
        node = tips[name][2]
        if node["k"] != "obj" or [k for k, _ in node["items"]] != base_keys:
            return
        for (bk, bv), (k, v) in zip(base["items"], node["items"]):
            if v["k"] != "obj" or bv["k"] != "obj":
                return
            bkv, kv = dict(bv["items"]), dict(v["items"])
            if set(bkv) != set(_TIP_FIELDS) | {"why"} or set(kv) != set(bkv):
                return
            for f in _TIP_FIELDS:
                if bkv[f]["k"] != "num" or kv[f]["k"] != "num" \
                        or bkv[f]["v"] != kv[f]["v"]:
                    return
            if kv["why"]["k"] != "str":
                return
    # shared base from the first set (raw tokens are byte-exact)
    base_fields = {}
    for f in _TIP_FIELDS:
        base_fields[f] = []
    why_by_set = {}
    for name in names:
        node = tips[name][2]
        whys = []
        for k, v in node["items"]:
            kv = dict(v["items"])
            whys.append(kv["why"])
            if name == base_name:
                for f in _TIP_FIELDS:
                    base_fields[f].append(kv[f])
        why_by_set[name] = whys
    etb = "{t:%s,%s}" % (
        _arr_lit([_js_str(k) for k in base_keys]),
        ",".join("%s:%s" % (f, _num_arr_lit(base_fields[f]))
                 for f in _TIP_FIELDS))
    # simulate one set fully
    sim = {}
    for i, k in enumerate(base_keys):
        sim[k] = {f: base_fields[f][i]["v"] for f in _TIP_FIELDS}
        sim[k]["why"] = why_by_set[base_name][i]["v"]
    if not py_eq(to_py(base), sim):
        return
    ctx.add_const("const __SLIM_ETB = %s;" % etb)
    ctx.use_builder("etip")
    for name in names:
        v0, v1, _ = tips[name]
        wd, wi, _wv = _dict_encode(why_by_set[name])
        rep = "__SLIM_etip(%s,%s)" % (_arr_lit(wd),
                                      _arr_lit([str(x) for x in wi]))
        if len(rep) < v1 - v0:
            ctx.edit(v0, v1, rep, "T3:tip:%s" % name)
    # aliases for the channel arrays (declared after the sets); each is
    # fault-isolated so a bad one can never roll back the TIP edits above
    for decl, field in (("ENVELOPE_UPPER_1M", "up"),
                        ("ENVELOPE_LOWER_1M", "lo"),
                        ("ENVELOPE_CHANMID_1M", "mid")):
        try:
            dd = find_decl(text, decl)
            if not dd or dd[1] < ve:
                continue
            node = parse_span(text, dd[1], dd[2])
            if node["k"] != "arr":
                continue
            ref_vals = [nd["v"] for nd in base_fields[field]]
            if py_eq(to_py(node), ref_vals):
                ctx.edit(dd[1], dd[2], "__SLIM_ETB.%s" % field,
                         "T3:alias:%s" % decl)
        except Exception:
            continue
    # ENVELOPE_WER == first set's WER -> reference
    champ_wer = wers.get(base_name)
    if champ_wer is not None:
        dd = find_decl(text, "ENVELOPE_WER")
        if dd and dd[1] > ve:
            try:
                node = parse_span(text, dd[1], dd[2])
            except ParseFail:
                node = None
            if node is not None and py_eq(to_py(node), to_py(champ_wer)):
                ctx.edit(dd[1], dd[2],
                         "ENVELOPE_SETS.%s.WER" % base_name, "T3:alias:WER")


# --------------------------------------------------------------------------
# T4: HAMA_QQE shared hist
# --------------------------------------------------------------------------

def _t4_qqe(ctx):
    text = ctx.text
    dh = find_decl(text, "HAMA_QQE")
    de = find_decl(text, "ENVELOPE_QQE1M")
    if not dh or not de:
        return
    try:
        hq = parse_span(text, dh[1], dh[2])
        eq = parse_span(text, de[1], de[2])
    except ParseFail:
        return
    if hq["k"] != "arr" or eq["k"] != "obj":
        return
    eqkv = dict(eq["items"])
    if "hist" not in eqkv or eqkv["hist"]["k"] != "arr":
        return
    hist = eqkv["hist"]["items"]
    if len(hist) != len(hq["items"]):
        return
    palette = []       # raw tokens
    palette_v = []     # decoded values, parallel to palette
    codes = []
    overrides = {}     # idx -> raw token where HAMA_QQE differs from hist
    for i, (item, h) in enumerate(zip(hq["items"], hist)):
        if h["k"] not in ("num", "null"):
            return
        if item["k"] == "null":
            codes.append("0")
            if h["k"] != "null":
                overrides[i] = "null"
            continue
        if item["k"] != "obj":
            return
        kv = dict(item["items"])
        if set(kv) != {"value", "itemStyle"} or kv["value"]["k"] != "num":
            return
        st = kv["itemStyle"]
        if st["k"] != "obj":
            return
        skv = dict(st["items"])
        if set(skv) != {"color"} or skv["color"]["k"] != "str":
            return
        if h["k"] == "null" or kv["value"]["v"] != h["v"]:
            overrides[i] = kv["value"]["raw"]
        cv = skv["color"]["v"]
        if cv not in palette_v:
            palette_v.append(cv)
            palette.append(skv["color"]["raw"])
        codes.append(str(palette_v.index(cv)))
    if len(palette) > 10:
        return
    hist_py = [h["v"] if h["k"] == "num" else None for h in hist]
    sim = []
    for i in range(len(hist)):
        if i in overrides:
            v = None if overrides[i] == "null" else float(overrides[i])
        else:
            v = hist_py[i]
        if v is None and (hq["items"][i]["k"] == "null" or i in overrides):
            sim.append(None)
        elif hq["items"][i]["k"] == "null":
            sim.append(None)
        else:
            sim.append({"value": v,
                        "itemStyle": {"color": palette_v[int(codes[i])]}})
    if not py_eq(to_py(hq), sim):
        return
    # locate hist sub-span inside ENVELOPE_QQE1M for the reference rewrite
    entries = obj_entries(text, de[1])
    if not entries:
        return
    hist_span = None
    for key, v0, v1 in entries:
        if key == "hist":
            hist_span = (v0, v1)
    if hist_span is None:
        return
    hist_lit = _arr_lit([h["raw"] if h["k"] == "num" else "null"
                         for h in hist])
    ov_lit = "{%s}" % ",".join("%d:%s" % (i, overrides[i])
                               for i in sorted(overrides))
    ctx.add_const("const __SLIM_Q1H = %s;" % hist_lit)
    ctx.add_const("const __SLIM_QOV = %s;" % ov_lit)
    ctx.add_const("const __SLIM_QPAL = %s;" % _arr_lit(palette))
    ctx.add_const("const __SLIM_Q1C = %s;" % _js_str("".join(codes)))
    ctx.use_builder("qqe")
    ctx.edit(dh[1], dh[2], "__SLIM_qqe()", "T4")
    ctx.edit(hist_span[0], hist_span[1], "__SLIM_Q1H", "T4:hist")


# --------------------------------------------------------------------------
# T5/T6: simple reference aliases
# --------------------------------------------------------------------------

def _alias(ctx, text, target, source, tag, after_pos=0):
    dt = find_decl(text, target)
    ds = find_decl(text, source)
    if not dt or not ds or dt[1] < ds[1] or dt[1] < after_pos:
        return
    try:
        nt = parse_span(text, dt[1], dt[2])
        ns = parse_span(text, ds[1], ds[2])
    except ParseFail:
        return
    if py_eq(to_py(nt), to_py(ns)):
        ctx.edit(dt[1], dt[2], source, tag)


def _t5_t6_aliases(ctx):
    text = ctx.text
    _alias(ctx, text, "HAMA_TIMES1M", "ENVELOPE_TIMES1M", "T5")
    for target, source in (("STVX_MAINUP", "STVX_UPPER"),
                           ("STVX_MAINUP_F", "STVX_UPPER_F"),
                           ("STVX_MAINDN", "STVX_LOWER"),
                           ("STVX_MAINDN_F", "STVX_LOWER_F")):
        _alias(ctx, text, target, source, "T6:%s" % target)


# --------------------------------------------------------------------------
# T7: barInfo rebuild (uses page globals `times` and `vals`)
# --------------------------------------------------------------------------

def _t7_barinfo(ctx):
    text = ctx.text
    db = find_decl(text, "barInfo")
    dt = find_decl(text, "times")
    dv = find_decl(text, "vals")
    if not db or not dt or not dv or not (dt[1] < db[1] and dv[1] < db[1]):
        return
    try:
        node = parse_span(text, db[1], db[2])
        times = parse_span(text, dt[1], dt[2])
        vals = parse_span(text, dv[1], dv[2])
    except ParseFail:
        return
    if node["k"] != "obj" or times["k"] != "arr" or vals["k"] != "arr":
        return
    tlist = [x["v"] for x in times["items"]]
    if [k for k, _ in node["items"]] != tlist:
        return
    if len(vals["items"]) != len(tlist):
        return
    o_raw, h_raw, l_raw, c_raw = [], [], [], []
    col_nodes = []
    acts_spec = {}
    for i, (key, val) in enumerate(node["items"]):
        if val["k"] != "obj":
            return
        kv = dict(val["items"])
        if set(kv) != {"o", "h", "l", "c", "qqe", "col", "acts"}:
            return
        for f in ("o", "h", "l", "c", "qqe"):
            if kv[f]["k"] != "num":
                return
        if kv["qqe"]["v"] != vals["items"][i]["v"]:
            return
        if kv["col"]["k"] != "str" or kv["acts"]["k"] != "arr":
            return
        o_raw.append(kv["o"]["raw"])
        h_raw.append(kv["h"]["raw"])
        l_raw.append(kv["l"]["raw"])
        c_raw.append(kv["c"]["raw"])
        col_nodes.append(kv["col"])
        if kv["acts"]["items"]:
            acts_spec[i] = kv["acts"]
    cd, ci, cdv = _dict_encode(col_nodes)
    if len(cd) > 10:
        return
    sim = {}
    for i, (key, val) in enumerate(node["items"]):
        kv = dict(val["items"])
        sim[key] = {"o": float(o_raw[i]), "h": float(h_raw[i]),
                    "l": float(l_raw[i]), "c": float(c_raw[i]),
                    "qqe": vals["items"][i]["v"],
                    "col": cdv[ci[i]],
                    "acts": to_py(kv["acts"])}
    if not py_eq(to_py(node), sim):
        return
    acts_lit = "{%s}" % ",".join(
        "%d:%s" % (i, text[nd["span"][0]:nd["span"][1]])
        for i, nd in sorted(acts_spec.items()))
    rep = "__SLIM_bar(%s,%s,%s,%s,%s,%s,%s)" % (
        _arr_lit(o_raw), _arr_lit(h_raw), _arr_lit(l_raw), _arr_lit(c_raw),
        _arr_lit(cd), _arr_lit([str(x) for x in ci]), acts_lit)
    if len(rep) >= db[2] - db[1]:
        return
    ctx.use_builder("bar")
    ctx.edit(db[1], db[2], rep, "T7")


# --------------------------------------------------------------------------
# entry point
# --------------------------------------------------------------------------

_TRANSFORMS = None  # set below, after all transform defs


def _run(ctx):
    for fn in _TRANSFORMS:
        snap = (len(ctx.edits), len(ctx.builders), len(ctx.consts),
                len(ctx.applied))
        try:
            fn(ctx)
        except Exception:
            # roll back any partial edits/consts this transform registered
            del ctx.edits[snap[0]:]
            del ctx.builders[snap[1]:]
            del ctx.consts[snap[2]:]
            del ctx.applied[snap[3]:]


def slim_html(html):
    """Return a slimmed copy of a day page; original on any failure."""
    try:
        ctx = _Ctx(html)
        _run(ctx)
        if not ctx.edits:
            return html
        out = ctx.render()
        if len(out) >= len(html):
            return html
        return out
    except Exception:
        return html


def slim_html_stats(html):
    ctx = _Ctx(html)
    _run(ctx)
    if not ctx.edits:
        return html, []
    out = ctx.render()
    if len(out) >= len(html):
        return html, []
    return out, ctx.applied


_TRANSFORMS = (_t1_line_segs, _t2_hama_tip, _t3_envelope,
               _t4_qqe, _t5_t6_aliases, _t7_barinfo)


if __name__ == "__main__":
    import sys
    src = open(sys.argv[1], encoding="utf-8").read()
    out, applied = slim_html_stats(src)
    open(sys.argv[2], "w", encoding="utf-8").write(out)
    print("applied:", applied)
    print("size: %d -> %d (%.1f%%)" % (len(src), len(out),
                                      100.0 * len(out) / len(src)))
