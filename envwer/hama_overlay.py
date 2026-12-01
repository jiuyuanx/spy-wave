# vendored copy: 研究 ~/workspace/research/overlay_yield.py 的 gen 仓内副本
# (复制隔离, 与 hama_recipe 同规; 研究侧更新时手动同步本文件)。
# -*- coding: utf-8 -*-
"""
overlay_yield.py — 止盈回补 overlay 收益计算 (标准可复用模块, 非策略信号)

用途: 在一份已生成的逐笔成交表 (策略定版单) 之上, 叠加"回吐止盈减仓 +
价格回补加仓"的仓位层, 重算每笔单的收益率与组合收益。只算钱, 不改信号:
策略的开/平仓根、方向、出场价全部照原单; overlay 只决定每笔单在生命期内
各时点持有原仓位的几成。

触发口径与回吐图页 (build_html.py) 逐字一致:
- 浮盈/峰值用图页的 L10 统一公式 (9.88Δ + 0.311Δ², 下限 -100) 只作触发判定;
- 红点 (止盈触发): 峰值 >= 峰值门, 且回吐 (峰值-当前浮盈) >= 固定数 + 比例*峰值,
  且根龄在窗口内 (进场根=第1根, 信号柱不算, 默认第 3..99 根);
- 红绿交替: 红点后等回补点; 回补点 = 价格自红点根收盘往有利方向走出
  re_k * ATR(红点根) 的第一根; 回补完成后须先等回吐缩回触发线内 (重新武装)
  才查下一轮红点; 只查到平仓信号根 xs 为止, 绿点上限 = min(xs-1, 下一笔 trig-1)。
- ATR = 去跳空 Wilder(14) (每日首根 TR 用今开代替昨收), 与图页同构造。

仓位/资金口径:
- 每笔单原仓位记为 1.0 (对应下单时 f 比例的那份预算); 任何时点持有 <= 1.0,
  回补绝不超过原仓位 (即 user 的"不能补的多于 f 那份")。
- 红点减仓: 卖出 sell_frac * 当前持有 (收盘价执行, 与图页收盘口径一致);
- 回补加仓: 按 tranches 分档, 第 k 档在有利位移达到 k * re_k * ATR(红点根)
  时补入该轮卖出量的 frac_k; 同根可连补多档; 到绿点上限未补完的部分不补
  (保持已实现状态到原单出场)。
- 钱的口径: 每份仓位 (lot) 用调用方给的 roi_fn(dir, 进场价, 出场价) 结算
  (Hama 定版 = 30Δ + 2.4Δ² 下限 -100); 卖出按 lot 比例 pro-rata 实现,
  买回的 lot 以买回价为进场价、随原单出场价结算。

基线自洽: sell_frac=0 时每笔收益率与原单 r 逐笔相等。
"""

import json
import pickle as pk
from datetime import date, timedelta

import numpy as np


# ---------- 基础公式 ----------
def roi_trigger(dirn, ep, xp):
    """图页触发口径 (L10 统一公式): 只判红绿点, 不算钱。
    2026-12-01 user 令钳顶点: 逆向位移最多算到抛物线顶点 (-15.88 点,
    读数 -78.46 封顶), 过顶点不许回弯——防尖刺日假反弹/假盈利。"""
    dd = dirn * (xp - ep)
    if dd < 0.0:
        dd = max(dd, -9.88 / (2 * 0.311))
    return max(9.88 * dd + 0.311 * dd * dd, -100.0)


def make_gamma_roi(lin=30.0, quad=2.4):
    """结算口径工厂: r = dir*lin*Δ + quad*Δ², 下限 -100 (Hama 定版 30/2.4)。
    2026-12-01 user 令钳顶点: 逆向位移钳到 -lin/(2*quad) (30/2.4 时 -6.25 点,
    读数 -93.75 封顶), 与 roi_trigger 同步。"""
    def roi(dirn, ep, xp):
        dd = dirn * (xp - ep)
        if dd < 0.0:
            dd = max(dd, -lin / (2.0 * quad))
        return max(lin * dd + quad * dd * dd, -100.0)
    return roi


# ---------- 行情: 逐日收盘 + 去跳空 ATR (与 build_html 同构造) ----------
def load_day_bars(cache_path, first_day, last_day, warmup_days=45):
    """返回 {dstr: (closes list, atr list)}, 根序 = 当日 RTH 根序 (0=09:30)。"""
    df = pk.load(open(cache_path, "rb"))
    frm = (date.fromisoformat(first_day) - timedelta(days=warmup_days)).isoformat()
    df = df[(df.dstr >= frm) & (df.dstr <= last_day)
            & (df.hm >= "09:30") & (df.hm <= "15:59")].sort_values(["dstr", "hm"])
    H, L, C, O = (df[c].to_numpy(float) for c in ("high", "low", "close", "open"))
    ds = df.dstr.to_numpy()
    N = len(df)
    pC = np.empty(N); pC[0] = C[0]; pC[1:] = C[:-1]
    TR = np.maximum(H - L, np.maximum(abs(H - pC), abs(L - pC)))
    fst = np.ones(N, bool); fst[1:] = ds[1:] != ds[:-1]
    for i in np.where(fst)[0]:
        if i == 0:
            continue
        TR[i] = max(H[i] - L[i], abs(H[i] - O[i]), abs(L[i] - O[i]))
    a = float(TR[:14].mean())
    out = {}
    cnt = {}
    for i in range(N):
        a = TR[i] if i == 0 else (a * 13 + TR[i]) / 14
        d = ds[i]
        k = cnt.get(d, 0)
        if d >= first_day:
            day = out.setdefault(d, ([], []))
            day[0].append(float(C[i]))
            day[1].append(round(float(a), 3))
        cnt[d] = k + 1
    return out


# ---------- 红绿点状态机 (与图页 JS 逐字对应, tranches 扩展回补为分档) ----------
class GBParams:
    def __init__(self, gate=5.5, fix=2.5, pct=30.0, re_k=0.6,
                 win_on=True, win_s=3, win_e=99):
        self.gate = gate          # 峰值门 (L10 口径 pp)
        self.fix = fix            # 触发线固定数
        self.pct = pct            # 触发线比例 (% of 峰值)
        self.re_k = re_k          # 回补距离 (× ATR(红点根))
        self.win_on = win_on
        self.win_s = win_s        # 窗口起 (进场根=1)
        self.win_e = win_e        # 窗口止


class Ledger:
    """单笔单的唯一账本 (2026-11-28 user 令: 账目从源头理清, 不打补丁)。
    一笔单的所有动钱动作 — 开仓、卖出、回补、结算估值 — 只能经这里,
    三个 overlay 函数共用同一本账。账本按构造保证以下不变量, 任一步
    违反立即抛错, 不许带病继续:
    - 持仓 = 各手份数之和, 永远 ∈ [0, 1];
    - 每层 (GB/EL) 未补量 = 该层累计卖出 − 累计补回, 永远 >= 0;
    - 卖出量不得超过当前持仓; 回补量不得超过该层未补量;
    - 累计买入 − 累计卖出 = 当前持仓 (回补计入买入)。
    卖出按各手比例分摊 (与原手写账一致); 结算 = 已实现 + 持仓按出场价估值。"""

    def __init__(self, dirn, roi_fn):
        self.dirn = dirn
        self.roi_fn = roi_fn
        self.lots = []            # [(份数, 进场价), ...]
        self.realized = 0.0
        self.sold_ever = 0.0      # 累计卖出量 (条件补仓守卫: 两层是否出过手)
        self._bought = 0.0        # 累计买入量 (开仓 + 回补)
        self._unfilled = {}       # layer -> 已卖未补量

    def held(self):
        return sum(f for f, _ in self.lots)

    def unfilled(self, layer):
        return self._unfilled.get(layer, 0.0)

    def _check(self):
        h = self.held()
        assert -1e-9 <= h <= 1.0 + 1e-9, "持仓越界: %r" % h
        assert all(v >= -1e-9 for v in self._unfilled.values()), "未补量为负"
        assert abs(self._bought - self.sold_ever - h) <= 1e-9, "买卖不守恒"

    def open(self, frac, px):
        assert frac > 1e-12, "开仓份数须为正"
        assert self.held() + frac <= 1.0 + 1e-9, "开仓后持仓超 1"
        self.lots.append((frac, px))
        self._bought += frac
        self._check()

    def sell(self, frac_of_held, px, layer):
        """按持仓比例卖出 frac_of_held, 卖出量记到 layer 的未补账。返回卖出量。"""
        s = frac_of_held * self.held()
        if s <= 1e-12:
            return 0.0
        h = self.held()
        new_lots = []
        for f, p0 in self.lots:
            sold_i = s * (f / h)
            self.realized += sold_i * self.roi_fn(self.dirn, p0, px)
            if f - sold_i > 1e-12:
                new_lots.append((f - sold_i, p0))
        self.lots = new_lots
        self.sold_ever += s
        self._unfilled[layer] = self.unfilled(layer) + s
        self._check()
        return s

    def refill(self, layer, px, amount=None):
        """补回 layer 已卖未补的量 (amount=None 为全额), 绝不超过未补量。返回实补量。"""
        amt = self.unfilled(layer) if amount is None else min(amount, self.unfilled(layer))
        if amt <= 1e-12:
            return 0.0
        self.lots.append((amt, px))
        self._unfilled[layer] -= amt
        self._bought += amt
        self._check()
        return amt

    def value_at(self, px):
        return self.realized + sum(f * self.roi_fn(self.dirn, p0, px)
                                   for f, p0 in self.lots)


def overlay_trade(trade, closes, atr, next_trig, roi_fn,
                  gb=GBParams(), sell_frac=0.5, tranches=((1, 1.0),),
                  atr_max=None, gb_until=None, conv_refill=True,
                  gate_m=None, gate_cut=None, mid_gi=None, mx_m=None):
    """
    对单笔单跑 overlay, 返回 (调整后收益率, 事件表)。
    事件: (根, 'TP'|'RE', 档位k或None, 成交价, 份数)。
    tranches: ((位移倍数k, 补该轮卖出量的比例), ...), 比例和应 <= 1。
    gb_until: 因果门 (user 2026-11-27) — 逆势单转身份的决策根 (日局部);
    到这根起回吐层撒手: 不再触发新止盈、未补完的回补作废, 剩余 lots
    按原单出场结算。与实盘 gblive 同口径 (它每根看当前身份, 转身份那根
    起就停)。None = 不设门 (整笔都查)。
    """
    eb, xb, xs = trade["eb"], trade["xb"], trade["xs"]
    dirn, ep, xp = trade["dir"], trade["ep"], trade["xp"]
    n = len(closes)
    x_end = xs
    lim_g = min(x_end - 1, (next_trig - 1) if next_trig is not None else n - 1)

    led = Ledger(dirn, roi_fn)
    led.open(1.0, ep)
    events = []

    def held():
        return led.held()

    pkv = -1e18
    stage = 0                     # 0 查红点 / 1 回补分档中 / 2 等重新武装
    red_i = -1
    cycle_sold = 0.0
    pending = []                  # [(k, frac), ...] 本轮未补档位
    for i in range(eb, x_end + 1):
        px = closes[i] if i < xb else xp
        if gb_until is not None and i >= gb_until:
            # 转身份根: 默认撒手 (待补作废); conv_refill 时先把已卖未补的
            # 量在这一根收盘全额补回 (user 2026-11-27: 转身份多开一道回补门,
            # 不看 ATR 门、不等顺向距离), 然后撒手
            if conv_refill and led.unfilled("GB") > 1e-12:
                _amt = led.refill("GB", px)
                events.append((i, "CR", None, px, _amt))
            break
        r_trig = roi_trigger(dirn, ep, px)
        if r_trig > pkv:
            pkv = r_trig
        if pkv <= 0:
            continue
        line = gb.fix + gb.pct / 100.0 * pkv
        gbv = pkv - r_trig
        age = i - eb + 1
        if stage == 0:
            if (pkv >= gb.gate and gbv >= line
                    and (not gb.win_on or gb.win_s <= age <= gb.win_e)):
                red_i = i
                s = led.sell(sell_frac, closes[i], "GB")
                if s > 1e-12:
                    cycle_sold = s
                    # ATR 门 (可选, 2026-11-27 上线版): 止盈根 ATR 超门
                    # 则本轮无回补资格 (pending 空), 止盈本身照常
                    _gl = gate_m if (gate_m is not None and gate_cut is not None and i < gate_cut) else atr_max
                    pending = list(tranches) if (_gl is None or
                        (atr and atr[i] is not None and atr[i] <= _gl)) else []
                    events.append((i, "TP", None, closes[i], s))
                    stage = 1
                else:
                    stage = 1
                    cycle_sold = 0.0
                    pending = []
        elif stage == 1:
            if i > lim_g:
                break             # 绿点窗口已过 (与图页一致): 本笔不再有下一轮
            a_red = atr[red_i] if atr else None
            _mid_done = False
            if (mx_m is not None and mid_gi is not None
                    and red_i < (gate_cut if gate_cut is not None else 60)
                    and i >= mid_gi and led.unfilled("GB") > 1e-12 and a_red
                    and (closes[i] - closes[red_i]) * dirn >= mx_m * a_red):
                # 早盘中线通道 (2026-11-27 user 定): 止盈根在早盘 (下标 < gate_cut)
                # 时, 中线 (SSL+HAMA1m) 转到本单方向那根起, 从止盈价顺向走满
                # mx_m 个 ATR 就把已卖未补的量全额补回 (不看 ATR 门)
                _amt = led.refill("GB", closes[i])
                events.append((i, "RE", None, closes[i], _amt))
                pending = []
                stage = 2
                _mid_done = True
            if a_red and not _mid_done:
                move = (closes[i] - closes[red_i]) * dirn
                still = []
                for k, f in pending:
                    if move >= k * gb.re_k * a_red:
                        b = f * cycle_sold
                        if b > 1e-12:
                            _amt = led.refill("GB", closes[i], amount=b)
                            if _amt > 1e-12:
                                events.append((i, "RE", k, closes[i], _amt))
                    else:
                        still.append((k, f))
                pending = still
                if not pending:
                    # 中线通道仍武装时不许收摊 (2026-11-30 user 令): 资格门没过
                    # pending 为空, 但中线根还没到/还没走满时必须留在 stage 1
                    # 继续等, 否则中线回补永远等不到 (原实现下一根就 stage=2)。
                    _mid_armed = (mx_m is not None and mid_gi is not None
                                  and red_i < (gate_cut if gate_cut is not None else 60)
                                  and led.unfilled("GB") > 1e-12)
                    if not _mid_armed:
                        stage = 2
        else:  # stage == 2
            if gbv < line:
                stage = 0
    total = led.value_at(xp)
    return total, events


# ---------- 早亏处理状态机 (回吐止盈的对称版, user 2026-11-27 令) ----------
# 触发口径与回吐层同源: 浮盈/浮亏用 L10 统一公式 (roi_trigger) 只作判定,
# 结算用 roi_fn。语义 (user 2026-11-27 澄清):
# - 亏损峰值 = 进场以来浮盈最低点 (谷值), 从进场根起全程一直算、不局限
#   于前几根, 一直更新到止损触发为止; 反弹 pp = 当前浮盈 - 谷值,
#   反弹比例 = 反弹 pp / 亏损峰值 pp。
# - "前两三根" 是操作起始点: 开仓后第 op_s 根起才开始查止损动作,
#   之前的根只积累谷值、不动手。
# - 亏损峰值门 gate: 两模式都按谷值 (亏损峰值) 判定, 默认 4。
# - mode='direct': 起始根起, 谷值达到过 gate 的第一根收盘直接止损 cut_frac
#   (谷值在起始根之前就达到门的, 起始根当根就砍)。
#   mode='rebound': 谷值达到过 gate 后, 反弹比例首次 >= re_pct 那根收盘
#   止损 cut_frac (起始根之前只积累谷值, 比例再够也不动)。
# - 止损后回补 (re_on): 价格自止损根收盘往有利方向走出 re_k * ATR(止损根)
#   的第一根全额补回止损份数; 回补上限 = min(平仓信号根-1, 下一笔信号根-1),
#   到原单平仓信号根 (xs) 未补则作废 (信号变了停止查, 与回吐层同规则)。
# - 每笔最多一轮止损+回补 (v1)。cut_frac=0 或 gate 极大时与原单逐笔相等。
class ELParams:
    def __init__(self, gate=4.0, op_s=3, mode="rebound",
                 re_pct=30.0, re_k=1.0, re_on=True, re_cap=None):
        self.gate = gate          # 亏损峰值门 (L10 口径 pp, 正数; 按谷值判)
        self.op_s = op_s          # 操作起始根 (进场根=1; 此根起才查止损)
        self.mode = mode          # 'direct' | 'rebound'
        self.re_pct = re_pct      # 反弹比例门 (% of 亏损峰值)
        self.re_cap = re_cap      # 反弹上限 (% of 亏损峰值; None=不限): 首次达到
                                  # 反弹门的那根若反弹已 >= 上限, 视为趋势转向
                                  # 持仓方向, 本单早亏层撒手不再止损 (user 2026-11-27)
        self.re_k = re_k          # 回补距离 (× ATR(止损根))
        self.re_on = re_on


def overlay_trade_earlyloss(trade, closes, atr, next_trig, roi_fn,
                            el=ELParams(), cut_frac=0.5):
    """
    对单笔单跑早亏 overlay, 返回 (调整后收益率, 事件表)。
    事件: (根, 'SL'|'RE', None, 成交价, 份数)。
    """
    eb, xb, xs = trade["eb"], trade["xb"], trade["xs"]
    dirn, ep, xp = trade["dir"], trade["ep"], trade["xp"]
    n = len(closes)
    x_end = xs
    lim_g = min(x_end - 1, (next_trig - 1) if next_trig is not None else n - 1)

    led = Ledger(dirn, roi_fn)
    led.open(1.0, ep)
    events = []

    trough = 1e18
    stage = 0                     # 0 等止损 / 1 等回补 / 2 完结
    cut_i = -1
    cut_s = 0.0

    def _cut(i):
        nonlocal cut_i, cut_s, stage
        s = led.sell(cut_frac, closes[i], "EL")
        if s > 1e-12:
            cut_i, cut_s = i, s
            events.append((i, "SL", None, closes[i], s))
        stage = 1 if (el.re_on and cut_s > 1e-12) else 2

    for i in range(eb, x_end + 1):
        px = closes[i] if i < xb else xp
        r_trig = roi_trigger(dirn, ep, px)
        if r_trig < trough:
            trough = r_trig
        age = i - eb + 1
        if stage == 0:
            if age < el.op_s:
                continue          # 起始根之前: 只积累谷值, 不操作
            if el.mode == "direct":
                if trough <= -el.gate:
                    _cut(i)
            else:  # rebound: 谷值须达到过亏损门, 反弹比例够了才砍
                loss_pk = -trough
                if loss_pk >= el.gate and \
                        (r_trig - trough) >= el.re_pct / 100.0 * loss_pk:
                    if el.re_cap is not None and \
                            (r_trig - trough) >= el.re_cap / 100.0 * loss_pk:
                        stage = 2   # 反弹冲过上限: 趋势已转向持仓方向, 撒手
                    else:
                        _cut(i)
        elif stage == 1:
            if i > lim_g:
                break             # 回补窗口已过: 待补作废
            a_cut = atr[cut_i] if atr else None
            if a_cut:
                move = (closes[i] - closes[cut_i]) * dirn
                if move >= el.re_k * a_cut:
                    _amt = led.refill("EL", closes[i], amount=cut_s)
                    events.append((i, "RE", None, closes[i], _amt))
                    stage = 2
    total = led.value_at(xp)
    return total, events


# ---------- 双层叠加 (回吐止盈 + 早亏处理, user 2026-11-27 令) ----------
# 同一笔单两层一起跑、共用一份 lots 账本, 事件按时间顺序发生。
# 核心规则: 这笔单一回回吐止盈 (GB 红点卖出), 早亏层就此停查——
# 此后不再触发早亏止损, 尚未完成的早亏回补也作废; 回吐止盈之前已经
# 发生的早亏止损/回补照常成立。回吐层本身 (峰值/触发线/回补/重新武装)
# 与 overlay_trade 逐字同口径, 早亏层与 overlay_trade_earlyloss 同口径。
# gb_on / el_on 分别控制两层是否挂这笔 (范围由调用方按单决定)。
# 事件: GB 用 'TP'/'RE', 早亏用 'SL'/'ER'。
def overlay_trade_both(trade, closes, atr, next_trig, roi_fn,
                       gb=GBParams(), gb_sell_frac=1.0,
                       gb_tranches=((1, 1.0),), gb_atr_max=None,
                       el=ELParams(), el_cut_frac=0.5,
                       gb_on=True, el_on=True, gb_until=None,
                       conv_refill=True, gb_gate_m=None, gb_gate_cut=None,
                       gb_mid_gi=None, gb_mx_m=None,
                       el_until=None, el_refill_past=False,
                       el_atr_gate=None, el_gate_cap=False,
                       el_atr_gate_tr=None, el_gate_atr=None,
                       gb_gate_pm=None, el_gate_pm=None,
                       gb_fix_pm=None, gb_pct_pm=None, gb_rek_pm=None,
                       gb_wins_pm=None, gb_sell_pm=None,
                       el_ops_pm=None, el_cut_pm=None,
                       el_re_pct_pm=None, el_re_cap_pm=None,
                       pm_lo=210, pm_hi=330,
                       gb_gate_atr_pm=None, el_gate_atr_pm=None,
                       el_re_gate=None, el_conv_refill=False,
                       el_conv_bar=None, entry_build=None, atr_pm=None, atr_pm_el=None,
                       pm_state=None, pm_mult_gb=None, pm_mult_el=None,
                       pm_re_mult=None, pm_gate_on=True):
    eb, xb, xs = trade["eb"], trade["xb"], trade["xs"]
    dirn, ep, xp = trade["dir"], trade["ep"], trade["xp"]
    n = len(closes)
    x_end = xs
    lim_g = min(x_end - 1, (next_trig - 1) if next_trig is not None else n - 1)

    # entry_build (研究, user 2026-11-28 条件补仓与覆盖层联测): (起步比例, 补仓执行根, 补仓价)
    # 或分档形式 (起步比例, [(执行根, 补仓价, 本档份数), ...]); 初始手只放起步比例;
    # 每一档到执行根时, 只要账本上还没发生过任何卖出 (sold_ever == 0, 即回吐/早亏
    # 两层都没真正出过手 — 单纯撒手/停查不算卖出), 就把本档份数按补仓价入账;
    # 一旦发生过卖出, 其后所有档全部作废。单档形式 = 余量一次补满, 与分档同路。
    led = Ledger(dirn, roi_fn)
    led.open(entry_build[0] if entry_build else 1.0, ep)
    events = []
    build_sched = []
    if entry_build and entry_build[0] < 1.0 - 1e-12 and entry_build[1] is not None:
        if isinstance(entry_build[1], (list, tuple)):
            build_sched = sorted(entry_build[1])
        else:
            build_sched = [(entry_build[1], entry_build[2], 1.0 - entry_build[0])]
    _atr_s = atr_pm if atr_pm is not None else atr  # 午间缩放专用波动数组 (缺省 = atr 本身)
    _atr_e = atr_pm_el if atr_pm_el is not None else _atr_s  # 早亏午间缩放专用数组 (缺省跟随 atr_pm, 拆开测时单独传)

    # 回吐层状态
    pkv = -1e18
    g_stage = 0                   # 0 查红点 / 1 回补分档中 / 2 等重新武装
    g_red_i = -1
    g_sold = 0.0
    g_pending = []
    # 早亏层状态
    trough = 1e18
    trough_i = -1
    e_stage = 0                   # 0 等止损 / 1 等回补 / 2 完结 / 3 被回吐止盈停查
    e_cut_i = -1
    e_cut_s = 0.0
    if not el_on:
        e_stage = 2
    for i in range(eb, x_end + 1):
        px = closes[i] if i < xb else xp
        r_trig = roi_trigger(dirn, ep, px)
        age = i - eb + 1
        # 条件补仓: 本根有到期档且账本上还没发生过任何卖出, 逐档按补仓价 (该根开盘) 入账
        if build_sched and led.sold_ever <= 1e-12:
            for _bar, _px, _frac in build_sched:
                if _bar == i and _frac > 1e-12:
                    led.open(_frac, _px)
                    events.append((i, "ADD", None, _px, _frac))
        # 转身份根: 回吐层撒手前, conv_refill 时先全额补回已卖未补的量
        if (gb_on and conv_refill and gb_until is not None and i == gb_until
                and led.unfilled("GB") > 1e-12):
            _amt = led.refill("GB", px)
            events.append((i, "CR", None, px, _amt))
        # ---- 回吐层 (先行: 同根回吐止盈优先, 早亏同根不再触发) ----
        if gb_on and (gb_until is None or i < gb_until):
            if r_trig > pkv:
                pkv = r_trig
            if pkv > 0:
                _fix_now = gb_fix_pm if (gb_fix_pm is not None
                                         and pm_lo <= i < pm_hi) else gb.fix
                _pct_now = gb_pct_pm if (gb_pct_pm is not None
                                         and pm_lo <= i < pm_hi) else gb.pct
                line = _fix_now + _pct_now / 100.0 * pkv
                gbv = pkv - r_trig
                if g_stage == 0:
                    _gate_now = gb_gate_pm if (gb_gate_pm is not None
                                               and pm_lo <= i < pm_hi) else gb.gate
                    _st_ok = (pm_state is None or not pm_gate_on
                              or (i < len(pm_state) and pm_state[i]))
                    if (pm_mult_gb is not None and pm_state is not None
                            and pm_lo <= i < pm_hi and _st_ok):
                        _gate_now = gb.gate * pm_mult_gb
                    elif (gb_gate_atr_pm is not None and pm_lo <= i < pm_hi
                            and _atr_s and _atr_s[i] and _st_ok):
                        _d = gb_gate_atr_pm * _atr_s[i]
                        _gate_now = min(gb.gate, 9.88 * _d + 0.311 * _d * _d)
                    _wins_now = gb_wins_pm if (gb_wins_pm is not None
                                               and pm_lo <= i < pm_hi) else gb.win_s
                    _sell_now = gb_sell_pm if (gb_sell_pm is not None
                                               and pm_lo <= i < pm_hi) else gb_sell_frac
                    if (pkv >= _gate_now and gbv >= line
                            and (not gb.win_on or _wins_now <= age <= gb.win_e)):
                        s = led.sell(_sell_now, closes[i], "GB")
                        g_red_i = i
                        g_sold = s
                        _gg = gb_gate_m if (gb_gate_m is not None and gb_gate_cut is not None and i < gb_gate_cut) else gb_atr_max
                        g_pending = list(gb_tranches) if (
                            _gg is None or (atr and atr[i] is not None
                                            and atr[i] <= _gg)) else []
                        if gb_rek_pm is not None and pm_lo <= i < pm_hi and g_pending:
                            g_pending = [(gb_rek_pm, _f) for (_m, _f) in g_pending]
                        if s > 1e-12:
                            events.append((i, "TP", None, closes[i], s))
                            if e_stage in (0, 1):
                                e_stage = 3   # 回吐止盈了: 早亏停查 (含待补作废)
                        g_stage = 1
                elif g_stage == 1:
                    if i > lim_g:
                        g_stage = 4   # 回补窗口已过且未补完: 本层终结 (与 overlay_trade 的 break 同义)
                        g_pending = []
                    else:
                        a_red = atr[g_red_i] if atr else None
                        _md = False
                        if (gb_mx_m is not None and gb_mid_gi is not None
                                and g_red_i < (gb_gate_cut if gb_gate_cut is not None else 60)
                                and i >= gb_mid_gi and led.unfilled("GB") > 1e-12 and a_red
                                and (closes[i] - closes[g_red_i]) * dirn >= gb_mx_m * a_red):
                            # 早盘中线通道 (同 overlay_trade 口径)
                            _amt = led.refill("GB", closes[i])
                            events.append((i, "RE", None, closes[i], _amt))
                            g_pending = []
                            g_stage = 2
                            _md = True
                        if a_red and not _md:
                            move = (closes[i] - closes[g_red_i]) * dirn
                            _rk = gb.re_k
                            if (pm_re_mult is not None and pm_state is not None
                                    and g_red_i is not None
                                    and 0 <= g_red_i < len(pm_state)
                                    and pm_state[g_red_i]):
                                _rk = gb.re_k * pm_re_mult
                            still = []
                            for k, f in g_pending:
                                if move >= k * _rk * a_red:
                                    b = f * g_sold
                                    if b > 1e-12:
                                        _amt = led.refill("GB", closes[i], amount=b)
                                        if _amt > 1e-12:
                                            events.append((i, "RE", k, closes[i], _amt))
                                else:
                                    still.append((k, f))
                            g_pending = still
                            if not g_pending:
                                # 中线通道仍武装时不许收摊 (2026-11-30 user 令,
                                # 同 overlay_trade 修正): 资格门没过 pending 为空
                                # 也要留在 g_stage 1 等中线根, 不许提前撒手。
                                _mid_armed = (gb_mx_m is not None and gb_mid_gi is not None
                                              and g_red_i < (gb_gate_cut if gb_gate_cut is not None else 60)
                                              and led.unfilled("GB") > 1e-12)
                                if not _mid_armed:
                                    g_stage = 2
                elif g_stage == 2:
                    if gbv < line:
                        g_stage = 0
        # ---- 早亏层 ----
        if (el_conv_refill and el_conv_bar is not None and i == el_conv_bar
                and led.unfilled("EL") > 1e-12 and e_stage in (1, 2)):
            _amt = led.refill("EL", px)
            events.append((i, "ECR", None, px, _amt))
            if e_stage == 1:
                e_stage = 2
        if el_until is not None and i >= el_until:
            if e_stage == 0:
                e_stage = 2   # 转身份: 早亏停查
            elif e_stage == 1 and not el_refill_past:
                e_stage = 2   # 转身份: 待补作废 (el_refill_past=True 时待补保留)
        if e_stage in (0, 1):
            if r_trig < trough:
                trough = r_trig
                trough_i = i
            if e_stage == 0:
                _ops_now = el_ops_pm if (el_ops_pm is not None
                                         and pm_lo <= i < pm_hi) else el.op_s
                if age >= _ops_now:
                    a_i = atr[i] if atr else None
                    gated = (el_atr_gate is not None and a_i
                             and a_i > el_atr_gate)
                    if el_atr_gate_tr is not None and trough_i >= 0 and atr:
                        a_t = atr[trough_i]
                        if a_t and a_t > el_atr_gate_tr:
                            gated = True
                    fire = False
                    if el.mode == "direct":
                        fire = (trough <= -el.gate) and not gated
                    else:
                        loss_pk = -trough
                        _el_gate_now = el_gate_pm if (el_gate_pm is not None
                                                      and pm_lo <= i < pm_hi) else el.gate
                        _re_pct_now = el_re_pct_pm if (el_re_pct_pm is not None
                                                       and pm_lo <= i < pm_hi) else el.re_pct
                        _re_cap_now = el_re_cap_pm if (el_re_cap_pm is not None
                                                       and pm_lo <= i < pm_hi) else el.re_cap
                        if (pm_mult_el is not None and pm_state is not None
                                and pm_lo <= i < pm_hi and i < len(pm_state)
                                and pm_state[i]):
                            _el_gate_now = el.gate * pm_mult_el
                        gate_ok = loss_pk >= _el_gate_now
                        if el_gate_atr is not None:
                            gate_ok = False
                            if trough_i >= 0 and atr:
                                a_t = atr[trough_i]
                                if a_t and (ep - closes[trough_i]) * dirn >= el_gate_atr * a_t:
                                    gate_ok = True
                        if (el_gate_atr_pm is not None and pm_lo <= i < pm_hi
                                and (pm_state is None or not pm_gate_on
                                     or (i < len(pm_state) and pm_state[i]))):
                            gate_ok = False
                            if trough_i >= 0 and _atr_e:
                                a_t = _atr_e[trough_i]
                                if a_t and (ep - closes[trough_i]) * dirn >= el_gate_atr_pm * a_t:
                                    gate_ok = True
                        if (_re_cap_now is not None and gate_ok
                                and (r_trig - trough) >= _re_cap_now / 100.0 * loss_pk):
                            if not (gated and el_gate_cap):
                                e_stage = 2   # 反弹冲过上限: 趋势转向持仓方向, 撒手
                            else:
                                events.append((i, "GS", None, closes[i], 0.0))
                        else:
                            raw = (gate_ok and
                                   (r_trig - trough) >= _re_pct_now / 100.0 * loss_pk)
                            fire = raw and not gated
                            if raw and gated:
                                events.append((i, "GS", None, closes[i], 0.0))
                    if fire:
                        _cut_now = el_cut_pm if (el_cut_pm is not None
                                                 and pm_lo <= i < pm_hi) else el_cut_frac
                        s = led.sell(_cut_now, closes[i], "EL")
                        if s > 1e-12:
                            e_cut_i, e_cut_s = i, s
                            events.append((i, "SL", None, closes[i], s))
                        _re_ok = el.re_on and e_cut_s > 1e-12
                        if _re_ok and el_re_gate is not None and atr and atr[i]:
                            _re_ok = atr[i] <= el_re_gate   # 砍单根太暴力: 不补
                        e_stage = 1 if _re_ok else 2
            else:  # e_stage == 1: 等回补
                if i > lim_g:
                    e_stage = 2
                else:
                    a_cut = atr[e_cut_i] if atr else None
                    if a_cut:
                        move = (closes[i] - closes[e_cut_i]) * dirn
                        if move >= el.re_k * a_cut:
                            _amt = led.refill("EL", closes[i], amount=e_cut_s)
                            events.append((i, "ER", None, closes[i], _amt))
                            e_stage = 2
    total = led.value_at(xp)
    return total, events


def run_overlay(days, bars, roi_fn, gb=GBParams(), sell_frac=0.5,
                tranches=((1, 1.0),)):
    """
    days: {dstr: {"trades": [...]}} (定版锚 JSON 的 days)
    bars: load_day_bars 的返回
    返回 (调整后 {dstr: [r,...]}, 统计 dict)
    """
    adj = {}
    n_tp = n_re = n_touched = 0
    for d, day in sorted(days.items()):
        if d not in bars:
            continue
        closes, atr = bars[d]
        trades = day["trades"]
        rs = []
        for j, t in enumerate(trades):
            nxt = trades[j + 1]["trig"] if j + 1 < len(trades) else None
            r2, ev = overlay_trade(t, closes, atr, nxt, roi_fn, gb,
                                   sell_frac, tranches)
            rs.append(r2)
            if ev:
                n_touched += 1
                n_tp += sum(1 for e in ev if e[1] == "TP")
                n_re += sum(1 for e in ev if e[1] == "RE")
        adj[d] = rs
    stats = {"tp_events": n_tp, "re_events": n_re, "touched": n_touched}
    return adj, stats


def summarize(days, adj):
    """标准汇总: 总笔数/总 pp/分年 pp (逐笔合计口径)。"""
    tot_n = 0
    tot = 0.0
    yr = {}
    for d, day in sorted(days.items()):
        if d not in adj:
            continue
        s = sum(adj[d])
        tot_n += len(adj[d])
        tot += s
        yr[d[:4]] = yr.get(d[:4], 0.0) + s
    return {"n": tot_n, "total_pp": tot, "by_year": yr}


if __name__ == "__main__":
    import sys
    anchor = json.load(open(sys.argv[1] if len(sys.argv) > 1
                            else "sim_base_flex.json"))
    days = anchor["days"]
    ds = sorted(days)
    bars = load_day_bars("/home/hatch/workspace/research/data_cache/spy_1m.pkl",
                         ds[0], ds[-1])
    roi_fn = make_gamma_roi(30.0, 2.4)
    adj, st = run_overlay(days, bars, roi_fn, sell_frac=0.0)
    print("基线 (sell=0):", summarize(days, adj), st)
