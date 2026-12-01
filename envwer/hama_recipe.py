#!/usr/bin/env python3
"""hama 节载荷配方 (SSL Channel x NSDT HAMA x QQE MOD, user 2026-11-23
令同步 gen 日页, 节名就叫 hama)。

引擎 = 研究定版 ~/workspace/research/ssl_hama_qqe_20261122/sim.py 的
vendored 移植 (复制隔离: 不 import research 目录; QQE 走 gen 仓根
qqe_mod.py 正本, 与研究 sim 同一文件)。定版口径逐项同 sim.py 默认 +
REV_ON=1 (sim_out.json 2026-11-22 15:49 生成口径, src 含 REV/REVF):
- 背景: SSL 1m (SMA200 通道状态) + HAMA 1m + HAMA 3m (WMA55(hl2),
  EMA20/25 平滑 HA 定色, NSDT 渐变染色); 进场侧 HAMA3 黄色不卡
  (BG3_SOFT), 免费首次进场须严格背景三件全同色; 背景与 QQE 同色
  那根即进场 (无等待期), 段内再进走 W5 前窗最长门。段首单另有
  峰值衰减过滤 (定版 FIRST_PR=0.5, user 2026-11-23 采纳): 当根
  |hist| / 同向 LB3 峰值 < 0.5 不开 (只挡段首路, W5 再进不受影响)。
- 衰减反转进场 REV: 对方波衰减 trigger + QQE 确认 (过零/再衰减
  >=10%, 反长作废) + 背景确认双齐才进; 深度衰减 (<=50% 峰 + 三根
  递减) 免 QQE 确认 (REVF)。
- 回补进场 HB (定版, user 2026-11-23 采纳): 任一方向波衰减登记
  (峰>=12) 后, 同款 _hb_trigger 以进场门槛 (1.4, 1.0) 重涨触发 +
  触发根 |hist|>=15 + 背景同向 + 空仓 -> 开仓 (src=HB, 身份按
  顺势单不带 wave); 进场清 rev_pend/dec_pend; STD/REV 之后只补
  空位, 持仓时不新增动作。门槛 (1.4, 1.0) = 原门槛 (2.0, 1.2)
  x0.7 并钳下限 1.0 (剂量直接写进门槛数字, 不留 dose 参数);
  衰减单 HB 出场门槛仍 (2.0, 1.2) 不变。
- 出场: 自己波衰减 (次根确认 DECAY / 加速 DECAYF) / D4 连减 4 根
  且 |hist|<16 / 衰减单波浪管理 (回补门槛 HB + 新波反向 FLIP) /
  顺势单背景破 BG / 反色 FLIP / 日终 EOD; 转灰 exit 已删 (定版)。
  价格止损 99xATR 占位 (STOP_K=99)。
- 波浪管理 WM-FLIP (定版, user 2026-11-24 落地): fav 口径 WAVE_ID
  波账, 衰减单开仓记来源波 (REV=登记根/REVF=信号根所属波), FLIP
  须当前根波 id != 来源波才平; 同波反号根不触发 (原波反长由 HB
  门槛管); 身份转换后 ecol 支 FLIP 不查波账。
- 确认根新波已蔫门 WILT (定版 R=0.7 写死, user 2026-11-24 落地):
  REV/REVF 背景凑齐、执行开仓那根, 确认根 hist 已过零到新波侧时,
  |hist| <= 同侧连续段紧邻前 2 根同侧柱较大者 x0.7 -> 不开、
  pending 作废; 不足 2 根不查、未过零不查; 双侧对称。
- 逆势单 CTR (定版, user 2026-11-24 晚定版; 研究
  research/ssl_hama_qqe_20261122/ctr_report.md 追加13): 标准 QQE
  信号 (F 标准跟随 = 两根真色 >=8 递增 / D 衰减翻仓确认 / DF 深度
  衰减快速支) 出现但背景不允许顺势开时照开、打逆势身份 (ctr);
  衰减路峰值门 11 (CTR_PEAK_MIN); F 支带同波递进门 (同波上一个
  F 开仓触发根 |hist| 为锚、须严格大于); 退场只吃特殊衰减
  CTRX (自己波同向柱 <=前根 87.5% 登记、确认根再缩到 <=触发根
  95% 或过零确认; 2026-11-25 双比定版) +
  HB 回补平 + 新波反向 FLIP (带 WM 同波门) + SL/EOD; 背景转
  同边 -> 转普通顺势单 (conv); 普通单 (STD/HB) 被 DECAY/DECAYF
  平掉的决策根上背景没齐反方向 -> 同根翻逆势 (CTR_FLIP);
  逆势单平仓决策根整根按空仓根处理、全进场路放行
  (CTR_REOPEN_ALL)。渲染: 逆势单亮蓝边圈 (#3b82f6)。
- 午间斜率门: 12:00 起每半小时检查点, |近30根位移| >= 0.75xATR
  才开下半小时, 14:30 解除 (MID_ON, 全因果)。
- 开仓窗口: 09:31–15:54 (起点 09:31 = 提前进场, user 2026-11-24 采纳:
  扫 09:31-09:34 中 09:31 Δ+777.69pp 三年全正胜出; 尾限去除为
  2026-11-23 定版):
  全部进场路尾限由 15:30 放开到 15:54 (相对 Δ+951.20pp 三年
  全正, 15:30 后新开 994 笔/+813.71pp); 换身份与挡单标注仍
  15:30, 与 sim.py ENTRY_END 定版口径一致。
- FOMC 决议日全天不做 (日期表与 sim.py 同)。
- 结算: 30% 杠杆真 0DTE 公式 (Call ROI% = 30*dSPY + 2.4*dSPY^2,
  put 镜像, 下限 -100)。

数据生产形态: 一遍全帧跑完 (缓存 2023-11-01 起暖机, spy_1m_2023.pkl
+ spy_1m.pkl, 与研究 sim 的 SIM_PRE2023 + SIM_LOAD_FROM=2023-11-01
同帧), 按日切片; 绝不逐日重跑。目标日不在缓存时 (实盘当日) 用
gen 传入的当日 1m bars 补帧尾。
载荷 schema 与研究 sim_out.json 的 day dict 同形 (ssl20 三键渲染
不用, 不发), 渲染走 render_section (研究 build_html.py 单日版逐式
移植, 模板逐字复用)。
"""
import json
import os
import sys

import numpy as np
import pandas as pd

_GEN_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _GEN_ROOT not in sys.path:
    sys.path.insert(0, _GEN_ROOT)
from qqe_mod import qqe_mod  # noqa: E402

_CACHE_DIR = os.path.join(_GEN_ROOT, "..", "research", "data_cache")
WARM_FROM = "2023-11-01"
OUT_FROM = "2024-01-02"

# ---- 定版参数 (sim.py 默认 + REV_ON=1) ----
STOP_K = 99.0
FIRST_PR = 0.5
HB_ENTRY_MULT = (1.4, 1.0)  # 回补进场门槛 (小档/大档), 定版常数
HB_MIN = 15.0               # 回补进场触发根 |hist| 下限, 定版常数
WILT_R = 0.7                # 确认根「新波已蔫」门定版常数 (user 2026-11-24 落地)
CTR_PEAK_MIN = 11.7         # 逆势衰减路 (D/DF) 峰值门 (user 2026-11-26 定: 与 DEC_PEAK_MIN 同步同值 11.7; 原 11)
DEC_CONF = 0.925            # 衰减确认比 (user 2026-11-26 定; dec/rev/ctr 三处确认同款; 原 0.9 写死从未扫过, 细扫峰值)
DEC_PEAK_MIN = 11.7         # 衰减登记峰门 (user 2026-11-26 定; dec/rev/HB 三处登记同款; 原 12)
FWX_W = 10                  # 开盘波加速出场 (user 2026-11-26 定): 只管开盘后 10 根内
FWX_S = 3                   # 自己波连缩步数 (四柱严格递减)
FWX_P = 30.0                # 开盘以来自己波峰值门
FWX_H0R = 21.0              # 红波 09:30 首根门 (分向细扫峰)
FWX_H0B = 33.0              # 蓝波 09:30 首根门 (user 选 33 厚样本, 非细扫峰 35)
REV_FAST = True
HY_W = 0
HY_ALL = False
HS_MIN = 0
BG_H3 = False
BG3_SOFT = True
SLP_N = 30
SLP_T = 0.75
CTR_SLP_T = 0.30  # 逆势路专用斜率门槛 (定版, user 2026-11-24 采纳; 顺势仍 0.75)
CTR_START = "09:34"  # 逆势四路专用开仓起点 (冠军版覆盖, user 2026-11-29 令日页同步研究页冠军版: 早开包逆势 09:34; 研究定版原值 09:40)
ENTRY_START = "09:30"  # 顺势各路开仓起点 (冠军版覆盖, 同上: 早开包顺势 09:30; 研究定版原值 09:31)
FOMC = {"2024-01-31", "2024-03-20", "2024-05-01", "2024-06-12",
        "2024-07-31", "2024-09-18", "2024-11-07", "2024-12-18",
        "2025-01-29", "2025-03-19", "2025-05-07", "2025-06-18",
        "2025-07-30", "2025-09-17", "2025-10-29", "2025-12-10",
        "2026-01-28", "2026-03-18", "2026-04-29", "2026-06-17",
        "2026-07-29", "2026-09-16", "2026-10-28", "2026-12-09"}

_MEMO = {}


def _load_frame(upto_day, today_bars=None):
    """缓存全帧 (2023-11-01 起) 截到 upto_day; upto_day 不在缓存且
    给了 today_bars (gen 当日帧, 列 t/open/high/low/close) 时用它补
    当日 (同日以 today_bars 为准)。返回 sim.py 同schema 的 DataFrame
    (dstr/hm/open/high/low/close, 已按时序排好、只留 09:30-15:59)。"""
    if today_bars is not None and len(today_bars):
        # gen 实盘/工作流路径: 直接用 gen 自家暖帧 (warmup+当日, API 组帧),
        # 不读本机缓存 (GitHub Actions 环境无缓存文件, 2026-11-23 实测
        # FileNotFoundError)。暖帧约 10 自然日, 高于 sslhq 等价闸的
        # K=3 交易日收敛线, 当日逐笔与全帧口径一致。
        t0 = pd.to_datetime(today_bars["t"])
        c = pd.DataFrame({
            "dstr": t0.dt.strftime("%Y-%m-%d").to_numpy(),
            "hm": t0.dt.strftime("%H:%M").to_numpy(),
            "open": today_bars["open"].to_numpy(float),
            "high": today_bars["high"].to_numpy(float),
            "low": today_bars["low"].to_numpy(float),
            "close": today_bars["close"].to_numpy(float)})
        c = c[(c["hm"] >= "09:30") & (c["hm"] <= "15:59")].copy()
        c = c.sort_values(["dstr", "hm"]).reset_index(drop=True)
        return c
    parts = []
    p23 = os.path.join(_CACHE_DIR, "spy_1m_2023.pkl")
    if os.path.exists(p23):
        d23 = pd.read_pickle(p23)
        parts.append(d23[d23["dstr"] >= WARM_FROM])
    pm = os.path.join(_CACHE_DIR, "spy_1m.pkl")
    dm = pd.read_pickle(pm)
    parts.append(dm)
    c = pd.concat(parts, ignore_index=True)
    c = c[(c["dstr"] >= WARM_FROM) & (c["dstr"] <= upto_day)]
    if today_bars is not None and len(today_bars):
        tb = today_bars.copy()
        t = pd.to_datetime(tb["t"])
        tb = pd.DataFrame({
            "dstr": t.dt.strftime("%Y-%m-%d").to_numpy(),
            "hm": t.dt.strftime("%H:%M").to_numpy(),
            "open": tb["open"].to_numpy(float),
            "high": tb["high"].to_numpy(float),
            "low": tb["low"].to_numpy(float),
            "close": tb["close"].to_numpy(float)})
        tb = tb[tb["dstr"] == upto_day]
        if len(tb):
            c = c[c["dstr"] != upto_day]
            c = pd.concat([c, tb], ignore_index=True)
    c = c[(c["hm"] >= "09:30") & (c["hm"] <= "15:59")].copy()
    c = c.sort_values(["dstr", "hm"]).reset_index(drop=True)
    return c



def _sim_engine(c, blue=True):
    """研究 sim.py 引擎主体逐字 vendored (2026-11-29 从研究 sim.py 整段
    搬入, 替代旧手移植 _run —— 旧移植落后于 sim 现行定版多处机制, 逐项
    对账不如整段同源)。冠军版 env 在函数内强制 (早开 09:30/09:34 +
    贴边不开冠军口径 + REV_ON), blue=False 时只关贴边不开 (早开流,
    仅研究对账用; 日页载荷只跑 blue=True 一遍, ✖ 吃引擎顺手记)。帧 = _load_frame 的 DataFrame (sim 同
    schema); 返回 sim 的 out dict ({"days": ...})。"""
    import os as _os
    _env = {
        "REV_ON": "1",
        "ENTRY_START": "09:30",
        "CTR_START": "09:34",
        "SIM_ALL_DAYS": "1",
        "SIM_FROM": str(c["dstr"].iloc[0]),
        "SIM_TO": str(c["dstr"].iloc[-1]),
    }
    if blue:
        _env.update({
            "BLUE_MODE": "edge", "BLUE_WER_N": "10", "BLUE_TH": "0.55",
            "BLUE_CNT": "4", "BLUE_CNTW": "10", "BLUE_M": "25",
            "BLUE_X": "0.5", "BLUE_LO": "12:00", "BLUE_HI": "15:00",
            "BLUE_EXT_W": "10", "BLUE_EXT_K": "1",
        })
    _saved = {}
    for _k in list(_env) + ["SIM_SLIM", "SIM_DEBUG_DAY", "BLUE_MODE"]:
        _saved[_k] = _os.environ.get(_k)
    _os.environ.update(_env)
    if not blue:
        _os.environ.pop("BLUE_MODE", None)
    _os.environ.pop("SIM_SLIM", None)
    _os.environ.pop("SIM_DEBUG_DAY", None)
    try:
        c = c.copy()
        c["ts"] = pd.to_datetime(c["dstr"] + " " + c["hm"])
        _LOAD_FROM = str(c["dstr"].iloc[0])
        _LOAD_TO = str(c["dstr"].iloc[-1])
        O = c["open"].to_numpy(float); H = c["high"].to_numpy(float)
        L = c["low"].to_numpy(float); C = c["close"].to_numpy(float)
        TS = c["ts"]; DSTR = c["dstr"].to_numpy(); HM = c["hm"].to_numpy()
        N = len(c)
        # GAPF: 每根的当日跳空幅度 |今开-昨收| (昨收=帧内前一交易日最后一根收盘; 首日 0)
        DAY_GAP = np.zeros(N)
        _day_first = {}
        for _i in range(N):
            _day_first.setdefault(DSTR[_i], _i)
        _day_list = sorted(_day_first)
        for _k in range(1, len(_day_list)):
            _f0 = _day_first[_day_list[_k]]
            _g = abs(float(O[_f0]) - float(C[_f0 - 1]))
            _end = _day_first[_day_list[_k + 1]] if _k + 1 < len(_day_list) else N
            DAY_GAP[_f0:_end] = _g
        print("1m bars:", N, DSTR[0], DSTR[-1])
        if os.environ.get("SIM_ALL_DAYS") == "1":
            _f = os.environ.get("SIM_FROM", _LOAD_FROM); _t = os.environ.get("SIM_TO", _LOAD_TO)
            DAYS = sorted(d for d in set(DSTR.tolist()) if _f <= d <= _t)
            print("test days:", len(DAYS), DAYS[0], DAYS[-1])
        STOP_K = float(os.environ.get("STOP_K", "99"))
        SLIM = os.environ.get("SIM_SLIM") == "1"
        REV_ON = os.environ.get("REV_ON") == "1"  # 衰减反转进场通道 (试)
        REV_FAST = os.environ.get("REV_FAST", "1") == "1"  # REV 是否带加速免确认支
        HY_W = int(os.environ.get("HY_W", "0"))            # 跟随窗口无黄: 窗口根数 (0=关)
        HY_ALL = os.environ.get("HY_ALL") == "1"           # 无黄门是否也管首次进场
        HS_MIN = int(os.environ.get("HS_MIN", "0"))        # 进场须 HAMA 已同向跑满 HS_MIN 根 (shade 深浅)
        FIRST_W = int(os.environ.get("FIRST_W", "0"))      # 段首单也须 W 递增: 窗宽 (0=关, 现行)
        FIRST_GT1 = os.environ.get("FIRST_GT1") == "1"    # 段首单须当根 |hist| 严格大于同日前一根 (试)
        FIRST_PR = float(os.environ.get("FIRST_PR", "0.5"))  # 段首单峰值衰减过滤 (定版 0.5, user 2026-11-23 采纳): 当根|hist|/同向LB3峰值 < 门槛不开; 三年 12,255 笔 / +13,711.07pp, 相对无过滤 Δ+168.67pp (扫 0.5/0.6/0.7/0.8 仅 0.5 为正), 挡 115 根
        FIRST_PR_WAIVE = os.environ.get("FIRST_PR_WAIVE") == "1"  # FIRST_PR 递增豁免: 被峰值比挡的当根 |hist| 严格大于同日前一根则放行 (只在 FIRST_PR>0 时生效, 试, 默认关)
        D4_T = float(os.environ.get("D4_T", "16"))         # D4 连减出场 |hist| 门槛 (定版 16, 2026-11-23 扫参定: 峰 16 三年全正 +869.15pp; 原 20; 0=撤除)
        BG_OFF = os.environ.get("BG_OFF") == "1"           # 去掉背景破出场 BG (试, 默认关)
        BG_EXIT_SOFT = os.environ.get("BG_EXIT_SOFT", "1") == "1"  # 定版 (user 2026-11-28 采纳): 背景破出场看进场侧软背景 bg_e — HAMA3 黄色不算破, SSL/HAMA1 翻色或 HAMA3 真反向才算破; Δ 三年 −107.66 噪声级小负、user 知情留用; env =0 回严格口径
        EDGE_KEEP = os.environ.get("EDGE_KEEP") == "1"     # 同号灰柱不打断汇合段: edge 的 prev 判定改软颜色 (试, 默认关)
        HB_OPEN = os.environ.get("HB_OPEN", "1") == "1"    # 回补进场路 (定版, user 2026-11-23 采纳): 波衰减登记后同款 _hb_trigger 重涨触发+背景同向 -> 空仓开仓; 形态=进场门槛 1.4/1.0 + 触发根 |hist|>=15 (见 HB_ENTRY_MULT/HB_MIN); 与 FIRST_PR 组合 Δ+655.82pp 三年全正, HB 918 笔/+850.63pp
        _HB_MULT_ENV = os.environ.get("HB_ENTRY_MULT")  # 研究对照覆盖 (如 "1.4,0.96"), 不设=定版常数
        HB_ENTRY_MULT = tuple(float(v) for v in _HB_MULT_ENV.split(",")) if _HB_MULT_ENV else (1.4, 1.0)  # HB 进场路定版门槛 (小档/大档): = 原门槛 (2.0, 1.2)×0.7 并钳下限 1.0 (小档 1.4、大档 0.84->1.0; user 2026-11-23 令剂量直接写进门槛数字, 定版公式不留 dose 参数; <1.0 等于缩柱也触发、语义不成立, 无钳增益约三成来自伪触发且集中 2026, 不采)。衰减单 HB 出场仍用 (2.0, 1.2) 不变
        _HB_EXIT_ENV = os.environ.get("HB_EXIT_MULT")  # 研究对照覆盖 (如 "1.4,1.0"), 不设=定版常数
        HB_EXIT_MULT = tuple(float(v) for v in _HB_EXIT_ENV.split(",")) if _HB_EXIT_ENV else (2.0, 1.2)  # 衰减单 HB 出场门槛 (小档/大档, 试, user 2026-11-24 令扫): 定版 (2.0, 1.2) 从未扫过; 本 env 只喂波浪管理那处出场调用, 进场路仍传 HB_ENTRY_MULT, 互不串扰; 注 mult 只管 _hb_trigger 的「比前根」两档, 主线 hc>marker*1.2 是函数内固定支、不在 mult 内
        HB_EXIT_GRAY = float(os.environ.get("HB_EXIT_GRAY", "10"))  # HB 出场灰柱资格门 (试, user 2026-11-26 令细扫): _hb_true_w 里灰柱须 |hist|>=此值才算回补柱; 定版 10 (F1 移植原值, 从未单独扫过); 本 env 只喂波浪管理两处出场调用, 进场路恒 10 不变
        HB_CONF = os.environ.get("HB_CONF") == "1"         # HB_OPEN 触发当根不进, 挂一根等次根 |hist| 严格递增确认 (试, 默认关)
        HB_MIN = float(os.environ.get("HB_MIN", "15"))     # HB 进场路触发根 |hist| 长度下限 (定版 15: 8-16 细扫 14->15 台阶跳升、15/16 仅有三年全正区段、单笔质量跳变; 只卡进场路触发外层, 衰减单 HB 出场不加)
        HB_MIN_K = float(os.environ.get("HB_MIN_K", "0"))  # 试 (user 2026-11-26): >0 时触发根长度门随登记波峰值缓变 = HB_MIN × (峰值/HB_MIN)^K (K 是缓变指数: 0=固定门, 峰值越大门越高但涨幅打折, user 令差别不要太夸张), 0=关用固定 HB_MIN
        HB_WBAND = tuple(float(x) for x in os.environ.get("HB_WBAND", "6,11").split(","))  # 试 (user 2026-11-26): 按波持续根数分格的界: <=界1 短波 / <=界2 中波 / 其余长波
        HB_WFLOOR = os.environ.get("HB_WFLOOR", "")  # 试: "短,中,长" 三格各自的触发根长度门, 空=关; 优先级高于 HB_MIN_K
        HB_FLIP = int(os.environ.get("HB_FLIP", "2"))       # 回补翻仓 (定版, user 2026-11-26 拍板: 本质是把回补修回本意——回补本就要平掉反向单再开回补单, 旧实现只空仓开是实现与本意脱节; 其余参数全不动): 2=只翻未转换的逆势单 (pos["ctr"] 仍为真; 与 1=翻任何反向单三年逐笔同账——顺势单与回补反向且触发成立的情况 0 次); 3=先平加递增确认版已判次 (Δ净 +31.06 < 直接翻 +111.16); 4=只平不开版 (试, user 2026-11-26 晚: 回补触发只平掉未转换的逆势反向单、不开回补单, 顺势开仓完全不新增); 0=关 (回退)
        HB_AVG2_K = float(os.environ.get("HB_AVG2_K", "0"))  # 试 (user 2026-11-26 晚): 回补进场触发加一道门: 触发根长度须 >= K × 前两根长度均值 (前两根取紧挨着的两根、长度用绝对值); 只套进场触发 (空仓开 + 翻仓两处), 回补出场不套; 0=关
        ENTRY_START = os.environ.get("ENTRY_START", "09:31")  # 进场起点 (定版 "09:31", user 2026-11-24 采纳提前进场: 扫 09:31-09:34 中 09:31 Δ+777.69pp 三年全正胜出, estart_report.md; 全部进场路 STD/REV/REVF/HB + 换身份窗 + 段首特例根 + 挡单计数器窗的下限统一由此控制, 尾限/15:30 上限不动; env 可覆盖回 09:35 作对照)
        CTR_START = os.environ.get("CTR_START", "09:40")  # 逆势四路 (F/D/DF/同根翻) 专用开仓起点 (定版 "09:40", user 2026-11-24 晚采纳: 扫 09:30-10:30 中 09:45 名义峰 Δ净 +470.08 但 2026 -30.8, user 选 09:40 Δ净 +392.76 且 2026 +235.7; 09:50 起断崖为负)
        ENTRY_END = os.environ.get("ENTRY_END", "15:54")   # 进场尾限 (定版 "15:54" = 去除尾限, user 2026-11-23 采纳: 相对 15:30 版 Δ+951.20pp 三年全正, 15:30 后新开 994 笔/+813.71pp; 只动 STD/REV/REVF/HB 进场路, 换身份与挡单计数器仍 15:30)
        SP_ON = os.environ.get("SP_ON") == "1"             # 短峰衰减只平 (试, 默认关): 自己波衰减信号峰值 ∈[SP_LO,12) 时现行口径被 >=12 登记门直接丢弃; SP 分支改为只平不翻 (不开反向仓)
        SP_MODE = os.environ.get("SP_MODE", "now")
        SDC_TT = float(os.environ.get("SDC_TT", "0"))        # 短衰减平 v2 (试, 默认关; user 2026-11-24 改版): 真色/灰柱分开阈值
        SDC_TG = float(os.environ.get("SDC_TG", "0"))        # 只看同向柱 (hist 与持仓同号): 真色柱 (qcol==dr) 用 SDC_TT, 灰柱 (qcol==0) 用 SDC_TG; 持仓期同向峰值曾 > 对应阈值且当根 |hist| <= 阈值 -> 只平不翻 (rsn=SDC, 次根开盘, _td["sdck"]=T/G 记触发柱型); 峰值记 pos["sdc_pk"]         # now=信号根即平 (次根开盘执行) / conf=登记 sp_pend, 按现行 dec_pend 同一确认规则等确认才平
        SP_DEPTH = float(os.environ.get("SP_DEPTH", "0.8"))  # SP 附加深度门: 信号根 |hist|/该波峰值 <= 此值才算数 (dec 信号本身已含内置触发线 _trig_line: 峰∈[6,12) 时比值约 0.87->0.80, 本门是再叠一层)
        SP_LO = float(os.environ.get("SP_LO", "6"))        # 短峰带下限 (SP 正式定义 [6,12); 敏感性可改 8)
        GRACE_ON = os.environ.get("GRACE_ON") == "1"       # 衰减取消宽限 (试, 默认关): dec_pend 被同号反长超触发根作废时不清零, 改进宽限期 GRACE_G 根; 期内任一根递减即按原 pending 性质 DECAY 平 (同 rsn/同执行口径), 满期无递减才真作废
        GRACE_G = int(os.environ.get("GRACE_G", "1"))      # 宽限长度 (根): 1 或 2
        GRACE_BASE = os.environ.get("GRACE_BASE", "A")     # 宽限递减比较基准: A=宽限根 |hist| < 登记根 |hist| / B=宽限根 |hist| < 其前一根 |hist|
        LEASH_ON = os.environ.get("LEASH_ON") == "1"       # 锁窗跟随+衰减短绳 (试, 默认关; user 2026-11-24): 现行斜率门锁住的半小时里 STD 跟随放行并打标记 (pos["leash"]=1), 其余进场路仍按 MID_ON 挡; 标记仓衰减出场换短绳: 自己波任一根 |hist| 比前根小即挂 pend (不看峰>=12/幅度/深度比), 之后按 dec_pend 同一确认规则确认 -> 只平不翻 (rsn=LEASH); 标记终身有效 (14:30 解除不摘)
        LEASH_MODE = os.environ.get("LEASH_MODE", "conf")  # conf=挂 pend 等确认 / now=衰减第一根即只平 (不等确认对照格)
        GATE_STEP = int(os.environ.get("GATE_STEP", "30"))  # 午间门检查点间隔分钟 (试, 默认 30=现行分毫不变; 15=检查点加密为每 15 分钟一个、状态锁 15 分钟; 只动检查点密度, 放行条件/斜率窗口 SLP_N/作用窗/14:30 解除全不变)
        WM_FLIP = os.environ.get("WM_FLIP", "1") == "1"   # 波浪管理版 FLIP (定版, user 2026-11-24 落地; WM_FLIP=0 仅研究对照关): 衰减单 (wave) 开仓时记录来源波 id (WAVE_ID 波账, fav 口径); FLIP 支改为当前根所属波 id != 来源波 id 才认「新波反向」, 来源波未结束前其反号根 (哪怕反长) 不触发 FLIP (原波反长由同分支 HB 门槛管)
        WAVE_BRK3 = os.environ.get("WAVE_BRK3") == "1"   # 试 (user 2026-11-25 00:09): 波账改口径 — |hist|<3 的根即断波 (不论方向), 不再「忽略归属当前波」; 影响全部 WAVE_ID 消费者 (WM 同波门 / FW 递进门 / src_wave 记录); 默认关 = 定版波账。全域版三年 Δ净 -2,212.77 三年全负判负 (追加 29)
        CTR_BRK3 = os.environ.get("CTR_BRK3") == "1"   # 试 (user 2026-11-25 00:12): 只给逆势单的 FLIP 同波门换断波口径 — 逆势单另记 src_wave2 (WAVE_ID2: |h|<3 即断波), 门只比第二本账; REV/FW/其余消费者仍用定版波账; 默认关。三年 Δ净 -1,974.08 三年全负判负 (追加 31)
        CTR_DIE_Z = float(os.environ.get("CTR_DIE_Z", "3"))   # 波死亡门 (试, user 2026-11-26 01:12 令测): 逆势单持仓中 |hist|<=Z 的根计贴零驻留
        CTR_DIE_K = int(os.environ.get("CTR_DIE_K", "0"))     # 驻留 >=K 根 -> 来源波判死 (latch); 0=关 (定版行为)。与 BRK3 的区别: 不动波账本体, 只在 FLIP 同波门上开一个「波已死」豁免
        CTR_DIE_T = float(os.environ.get("CTR_DIE_T", "7"))   # 波死后, 同波内不利柱 |hist|>=T (底 FLIP 条件 |h|>3 之上叠) -> 绕同波门按 FLIP 平
        CTR_PKB = os.environ.get("CTR_PKB") == "1"   # 试 (user 2026-11-25 00:24): 衰减信号的段内峰值根是灰柱 -> 不开逆势衰减翻仓 (D 确认支 / DF 快速支降级登记后同挡 / 衰减平仓同根翻); F 标准跟随不动; 默认关。判负 (追加 35)
        CTRX_TR = float(os.environ.get("CTRX_TR", "0.875"))  # 定版 (user 2026-11-25 08:42 采纳): CTRX 触发比 — 自己波柱缩到 <= 前根 x TR 登记; 36 格细扫 TR0.875/CR0.95 Δ净 +737.77 三年全正 (追加 36)
        CTRX_CR = float(os.environ.get("CTRX_CR", "0.95"))  # 定版 (同上): CTRX 确认比 — 确认根再缩到 <= 触发根 x CR 才平 (过零恒确认、反长超触发根作废不变)
        DEC_CONF = float(os.environ.get("DEC_CONF", "0.925"))  # 先定 (user 2026-11-26 拍板「先定0.925, 攒着之后再定版」): 衰减状态机统一确认比 — dec_pend 出场 / rev_pend 进场 / ctr_pend 逆势衰减三处同款 (同号再缩到 <= 登记根 x DEC_CONF 确认, 过零恒确认、反长超登记根作废不变); 细扫见 ctr_report 追加 44 (峰 0.925 Δ净 +1,135.17 三年全正)。研究默认已改 0.925; gen/console 全环境定版攒着之后一并做, 暂未同步。LEASH/SP 实验支仍写死 0.9 不随本开关 (默认关、无影响)
        FWX_W = int(os.environ.get("FWX_W", "10"))     # 开盘加速出场 FWX (user 2026-11-26 定, 研究默认; 全环境定版攒着之后一并做): 只在当日开盘后 FWX_W 根内 (决策根 gi-i0 < W) 管; 规格 = 峰>=30 (FWX_P) + 首根门分向 红21/蓝33 (FWX_H0R/H0B) + 四柱连缩 (FWX_S=3) + 收紧重开 (FWX2_RE=1); 0 = 关
        FWX_S = int(os.environ.get("FWX_S", "3"))      # 触发: 自己波 |hist| 连续严格递减步数 >= S (每步同号且逐根变小)
        FWX_R = float(os.environ.get("FWX_R", "1.0"))  # 幅度档: 当根 |hist| <= 递减段首根 |hist| x R 才算数 (1.0 = 纯递减不看幅度; <1 = 还须累计缩够)
        FWX_P = float(os.environ.get("FWX_P", "30"))   # 峰值门 (定版 30): 当日开盘以来自己波峰值 (截至决策根, 因果) >= FWX_P 才管; 0 = 不设门 (旧口径)
        FWX_H0 = float(os.environ.get("FWX_H0", "25"))  # FWX 开盘首根门基值: 当日 09:30 首根须同向且 |hist| > 门值 才管; 实际按方向取 FWX_H0R/H0B (定版 红21/蓝33)
        FWX_H0R = float(os.environ.get("FWX_H0R", "21"))  # 红波 (put) 侧首根门 (定版 21; 分向细扫峰值, 红侧 +156.62/31 天)
        FWX_H0B = float(os.environ.get("FWX_H0B", "33"))  # 蓝波 (call) 侧首根门 (定版 33; user 2026-11-26 选 33 而非细扫峰 35 — 33 蓝侧 +14.37/20 天, 35 为 +51.26/14 天)
        FWX_RR = float(os.environ.get("FWX_RR", str(FWX_R)))     # 红波侧衰减幅度门 (试); 缺省 = FWX_R
        FWX_RB = float(os.environ.get("FWX_RB", str(FWX_R)))     # 蓝波侧衰减幅度门 (试); 缺省 = FWX_R
        FWX_RBASE = int(os.environ.get("FWX_RBASE", "1"))  # 幅度门参照物 (定版 = 1 峰值比): 1 = 开盘以来自己波峰值 _pk (user 2026-11-26 正: 「我说的是和峰值比」); 0 = 递减段首根 (旧实现, 已弃). R=1.0 时两参照等价 (已验锚), 峰值比细扫红全负/蓝噪声 (追加 55), R 维持 1.0 不设门
        FWX2_W = int(os.environ.get("FWX2_W", "0"))    # FWX 改版 (试, 默认关; user 2026-11-26 再定): 窗口改 position-relative — 只管进场后 FWX2_W 根内 (决策根 gi-eb < W), 不限开盘窗; 峰 = 进场触发根以来自己波已见峰 (因果), 门/步数/幅度复用 FWX_P/FWX_S/FWX_R
        FWX2_RE = int(os.environ.get("FWX2_RE", "1"))  # FWX 砍后递增重开 (定版开; user 2026-11-26): 砍后登记监视 (方向+波 id+当时已平笔数), 同波内自己波真色柱严格递增于前根 -> 同向开回来 (src=FWXR, 只一次; 波断作废; 砍与重开之间有任何别的操作/平仓即作废 — user: 不许管太宽; 递增门槛 FWXR_K=1.0 只要变长, 细扫判负不加; 斜率门/进场窗同款)
        FWXR_K = float(os.environ.get("FWXR_K", "1.0"))  # 重开递增门槛 (试; user 2026-11-26 令扫): 触发根 |hist| 须 > 前根 |hist| x FWXR_K; 1.0 = 现行 (只要严格变长)
        FW5_ON = os.environ.get("FW5_ON") == "1"       # 同波再进必须过 W5 (试, 默认关; user 2026-11-26 拍板「要过w5」): 本波 (波账 WAVE_ID) 今日已开过同向仓 -> STD 的 _first (段首) 作废, 只能走 W5 再进路 (conj+incr+_hy); 修灰柱闪断 conj_s 造假段首 (11-19 09:42 案: 09:40 灰柱 +6.2 闪断一根, 09:41 即成 edge, 只过 FIRST_PR 绕开 W5)
        CTR_ADV3_ON = os.environ.get("CTR_ADV3") == "1"   # 试 (user 2026-11-25 00:15): 逆势单专属 exit — 不利方向 3 根连递增 (三根全不利向、逐根变长) 且第三根 >= 第一根 x (1+CTR_ADV3_G) -> exit; 只平不开。五档全负判负 (追加 32)
        CTR_ADV3_G = float(os.environ.get("CTR_ADV3_G", "0"))  # 递增幅度门槛: 第三根须比第一根长出此比例 (0 = 只要求逐根递增)
        CTR_FASTX_R = float(os.environ.get("CTR_FASTX_R", "0"))  # 快速回补 exit (试, 默认关=0; user 2026-11-25 15:34): 逆势单专属 — 不利向三连严格递增且第三根 >= max(|第一根|, CTR_FASTX_CLAMP) x R -> 只平不开; 与 ADV3 的区别 = 首根 clamp 托底 (0.73 这种小底根按 3 算倍数, 不让倍数虚高), 且绕 _hb_trigger 灰柱>=10 资格门/首根>3 条件
        CTR_FASTX_CLAMP = float(os.environ.get("CTR_FASTX_CLAMP", "3"))  # 首根倍数底: |h1|<此值按此值算 (user 定 3)
        CTR_FASTF_T = float(os.environ.get("CTR_FASTF_T", "0"))  # 快速跟随进场 (试, 默认关=0; user 2026-11-25 15:40): 新波第一根即真色大柱 (|hist|>=T) -> 不等 F 支第二根递增, 当根逆势开 (次根开盘执行); 门/窗与 F 支同款
        SF_ON = os.environ.get("SF_ON") == "1"   # 强跟随移植 (试, 默认关; user 2026-11-28 设计, 强势+中强简化合一): 带遗忘累计斜率过门 + QQE 新波两根跟随 (第二根>=8 递增, 灰柱过 +-3 算数, 前一根须是本波第一根过 +-3 的柱) -> 空仓时在全部现有进场路之后开; 身份由进场侧背景 (_bge) 定: 凑得齐开 STD, 凑不齐开 CTR (csub=SF, 后续出场/转身份/回吐资格全走现成); 不吃 CTR_START/午间斜率门/递进门 (趋势门替代), 只受 ENTRY_START..ENTRY_END 总窗
        SF_LAM = float(os.environ.get("SF_LAM", "0.98"))  # 遗忘系数 (半衰期约 34 根; 开盘影响随根数淡掉)
        SF_TH = float(os.environ.get("SF_TH", "2.0"))     # 累计斜率门槛 (点; 加权累计位移 |S| 须 >= 此值且与波同向)
        SF_WIN = os.environ.get("SF_WIN") == "1"   # 时段窗 (试, 默认关; user 2026-11-28 令加回原版窗): 开时 SF 支只在 11:00<=hm<15:00 触发 (与 3m 原版强跟随同窗)
        SF_CS10 = os.environ.get("SF_CS10") == "1"   # 趋势门改用 cumslope 版 (试, 默认关; user 2026-11-28): 10:00 起算的累计平均斜率 (剔除 09:30-10:00 段, 不带遗忘), 开时替代带遗忘 S 门
        SF_CSUP = float(os.environ.get("SF_CSUP", "0.016667"))  # cumslope 偏多门槛 (点/根; 原版 +0.15 每 9m 根折 1m 根)
        SF_CSDN = float(os.environ.get("SF_CSDN", "0.022222"))  # cumslope 偏空门槛 (点/根; 原版 -0.20 每 9m 根折 1m 根)
        XW_ON = os.environ.get("XW_ON") == "1"      # 续波跟随 (试, 默认关; user 2026-11-27): 当前根是新波 (续波专用波账: |hist|>=3 同号 run, <3 断波) 前 XW_MAXAGE 根, 且同日 XW_GAP 根内有同向波 (总长 >=XW_MINLEN 且波内有真色柱) -> 背景没站到波方向时加速逆势开 (空仓直接开; 持反向仓则次根开盘平旧开新 rsn=XWF); 门/窗/斜率门与 F 支同款
        XW_H = float(os.environ.get("XW_H", "0"))   # 续波触发根 |hist| 门槛 (user 令扫此轴)
        XW_FLIP = os.environ.get("XW_FLIP", "1") == "1"  # 续波翻仓腿开关 (分解用: 0=只空仓开, 不平反向仓)
        XW_MAXAGE = int(os.environ.get("XW_MAXAGE", "3"))   # 新段内第几根之前可触发 (定版口径=前三根)
        XW_GAP = int(os.environ.get("XW_GAP", "10"))        # 前同向段末根到本根的距离上限 (根)
        XW_MINLEN = int(os.environ.get("XW_MINLEN", "6"))   # 前同向段总长下限 (user: 多于5根 -> >=6)
        CTR_FLEX = os.environ.get("CTR_FLEX", "")  # 弹性跟随附加支 (试, 默认关; user 2026-11-26): F 支在现行 (第一根>=8、第二根更长) 之外加 elif 备选 — "69"=第一根>=6 且第二根>=9 / "510"=第一根>=5 且第二根>=10 / "59"=第一根>=5 且第二根>=9 (含前两支人群) / "both"=69+510 两支都加; 备选支同样要求第二根比第一根长、两根真色; 其余门/窗/递进门与 F 支全同; 备选支开的单 pos 带 flexf=1
        CTR_FLEX_A = float(os.environ.get("CTR_FLEX_A", "5"))  # 定版 (user 2026-11-26 晚令上线): 弹性跟随组合第一对备选支: 第一根>=A 且第二根>=B (A/B 都 >0 时优先于 CTR_FLEX 字符串); 设 A=0 关整条弹性跟随
        CTR_FLEX_B = float(os.environ.get("CTR_FLEX_B", "11"))
        CTR_FLEX_AHI = float(os.environ.get("CTR_FLEX_AHI", "0"))  # 薄层隔离用: 第一根上限 (不含), >0 时第一根须 < AHI; 默认 0=无上限
        CTR_FLEX_A2 = float(os.environ.get("CTR_FLEX_A2", "6.5"))  # 定版组合第二对备选支 (A2/B2 都 >0 时与第一对取或)
        CTR_FLEX_B2 = float(os.environ.get("CTR_FLEX_B2", "8.5"))
        NO_FLIP = os.environ.get("NO_FLIP") == "1"         # 衰减单去掉 FLIP 出口 (试, 默认关, 对照格): wave 分支只剩 HB; 其余出口全不动; 与 WM_FLIP 同开时 NO_FLIP 优先
        WILT_ON = os.environ.get("WILT_ON", "1") == "1"     # 确认根「新波已蔫」门 (定版, user 2026-11-24 落地; WILT_ON=0 仅研究对照关): 衰减反转 REV 确认根 (背景已凑齐、本来要开仓那一根) 的 hist 若已过零到新波一侧, 与其前同侧连续段紧邻 2 根同侧柱的较大者比, |hist| <= 基准 x WILT_R -> 不开 (空仓路 pending 作废); 确认根还在旧波一侧不查; 前柱不足 2 根不查; 双侧对称 (开 put 看零下/开 call 看零上, 同一函数按进场方向判)。REVF 快速支同点接入 (其信号根 hist 恒在旧波一侧, 构造上不触发)。注: DECAYF 在本 sim 是纯出场 rsn (加速衰减平), 无同根翻仓开仓腿, 无可挡点; 出场后经 REV 再开的那一步由本门在 REV 确认根覆盖
        WILT_R = 0.7                                        # WILT 定版常数 (user 2026-11-24 拍板采纳 R=0.7 并落地): 确认根 |hist| <= 前两根同侧柱较大者 x 0.7 即挡 (细扫 0.5/0.6/0.7/0.8 中取 0.7)
        CTR_GLK_FASTX = os.environ.get("CTR_GLK_FASTX") == "1"  # 锁窗内开的逆势单衰减出场不 等确认 (试, 默认关; user 2026-11-24 晚提「可以开但是快点跑出来」): 开仓根处于定版门锁窗 (pos["glk"]=1) 的逆势单, CTRX 触发根即定 (direct), 不走 confirm 等待; HB/FLIP 出场不变。须与豁免/低门槛同开才有锁窗单可管
        CTR_GATE_EXEMPT = os.environ.get("CTR_GATE_EXEMPT") == "1"  # 逆势路不吃午间斜率门 (试, 默认关; user 2026-11-24 晚提: 11-18 14:00 检查点 slp30=0.26 vs 门槛 0.28 差 0.02 锁死 14:00-14:30, 14:01 的 CTR 跟随 put 被挡): 只放 CTR 四路 (F/D 确认/DF 快速/衰减同根翻) 的 MID_ON, STD/REV/REVF/HB 照旧吃门
        CTR_GATE_EXEMPT_ROUTES = os.environ.get("CTR_GATE_EXEMPT_ROUTES", "ALL")  # 豁免范围: ALL=四路全放 / F=只放标准跟随支 (含同根翻仍吃门)
        _GX_F = CTR_GATE_EXEMPT and CTR_GATE_EXEMPT_ROUTES in ("ALL", "F")
        _GX_ALL = CTR_GATE_EXEMPT and CTR_GATE_EXEMPT_ROUTES == "ALL"
        CTR_ON = os.environ.get("CTR_ON", "1") == "1"          # 逆势单 (定版默认开, user 2026-11-24 晚定版; CTR_ON=0 关回纯 Hama 定版): 标准 QQE 信号 (标准跟随=两根真色>=8 递增 / 衰减翻仓确认, 全看 1m QQE) 出现但背景不允许顺势开时照开、打逆势身份 (pos["ctr"]); 退场走特殊退场 (自己波同向柱变短到 <=前根90%) + 波浪管理 HB/新波>3 平, 身份可被背景转同边转换回顺势单。关时行为与定版分毫不变
        CTR_EXIT = os.environ.get("CTR_EXIT", "confirm")
        CTR_HB_CONF = os.environ.get("CTR_HB_CONF") == "1"
        CTR_HBC_MODE = os.environ.get("CTR_HBC_MODE", "truew")
        CTR_MIN_T = float(os.environ.get("CTR_MIN_T", "0"))  # 逆势单触发根长度门 (试, 默认 0=关; user 2026-11-24 令扫): 触发根是真色柱时 |hist| 须 >= 此值才开
        CTR_MIN_G = float(os.environ.get("CTR_MIN_G", "0"))
        CTR_FLIP_ON = os.environ.get("CTR_FLIP_ON", "1") == "1"  # 衰减平仓同根翻逆势 (定版默认开, user 2026-11-24 晚定版)
        CTR_REOPEN = os.environ.get("CTR_REOPEN") == "1"  # 逆势单平仓根放行逆势路 (试, 默认关; user 2026-11-24 令扩口子): CTR 单平仓的决策根上不再整根跳过进场段, 只放行 CTR 进场块 (登记/确认/开仓), STD/REV/HB 仍跳过、与现行平仓根同规
        CTR_REOPEN_ALL = os.environ.get("CTR_REOPEN_ALL", "1") == "1"  # 逆势单平仓根全放行 (定版默认开, user 2026-11-24 晚定版): CTR 单平仓的决策根整根按空仓根处理, STD/REV/HB/CTR 全部进场路都放行; 与 CTR_REOPEN 同时开时本开关优先
        CTR_REOPEN_STD = os.environ.get("CTR_REOPEN_STD") == "1"  # 逆势单平仓根只放行顺势三路 (试, 默认关; user 2026-11-24 问「放行什么最好」后补测): CTR 单平仓根上 STD/REV/HB 放行、CTR 路仍跳过, 隔离全放行的增量来源
        CTR_OW = os.environ.get("CTR_OW") == "1"  # 顺势信号覆盖逆势单 (试, 默认关; user 2026-11-24 提): 持未转换逆势单时, 反向 STD 顺势信号直接翻仓接管 (决策根定、次根开盘一边平一边开, rsn=OW); 同向不覆盖 (换身份机制管), REV/HB 不覆盖 (其状态机空仓时才推进, v1 只测 STD)
        CTR_OW_MINH = int(os.environ.get("CTR_OW_MINH", "0"))  # 覆盖最小持仓根数 (试, 默认 0=不限): 逆势单先拿满 H 根给换身份留机会, 满 H 根仍未转换才许被反向顺势信号覆盖; v1 即时覆盖三年小负后按 user 细扫铁律补的剂量轴
        EXIT_REOPEN_ALL = os.environ.get("EXIT_REOPEN_ALL") == "1"  # 所有平仓根全放行 (试, 默认关; 同上补测): 任意持仓 (STD/HB/REV/CTR) 的平仓决策根整根按空仓根处理, 全部进场路放行; 优先级最高
        FW_ON = os.environ.get("FW_ON", "1") == "1"              # 逆势跟随递进门 (定版默认开, user 2026-11-24 晚定版「递进门保留」): 只管 CTR F 支——同波 (WAVE_ID) 已有 F 开仓时, 新 F 触发根 |hist| 须严格大于同波上一个 F 开仓触发根 |hist| (锚链式更新); 无锚 (同波没开过 F) 不设门
        STD_OFF = os.environ.get("STD_OFF") == "1"          # 关普通 STD 路开仓 (试, 默认关; user 2026-11-24): 只挡空仓 STD 开仓, 衰减单跟随换身份/REV/HB/CTR 各路不动
        DECENT_ON = os.environ.get("DECENT_ON") == "1"      # 试 (user 2026-11-28): 波已进衰减线不开同向 STD — 衰减线 = 现行衰减翻仓线本身 (DECLINE: _trig_line(段内峰) + mono 缩放, 不新创); 当根 |hist| <= 线即挡; 例外: 当根比前根长 >= DECENT_G (波重新加速) 放行; DECENT_G<0 = 无例外。只管 STD 开仓 (含 OW 接管), REV/HB/CTR 不动
        DECENT_G = float(os.environ.get("DECENT_G", "0.15"))
        DECENT_H = float(os.environ.get("DECENT_H", "0"))   # 试 (user 2026-11-28 追加): 绝对强度豁免 — 当根 |hist| >= DECENT_H 时不挡 (波还大, 不算衰竭); 0=关
        DECENT_AVG = float(os.environ.get("DECENT_AVG", "0"))  # 试 (user 2026-11-28 追加): 波浪强度豁免 — 本波段内平均 |hist| (SEGAVG, 同衰减段口径) >= DECENT_AVG 时不挡; 0=关 (user 后令不测, 留默认关)
        DECENT_PR = float(os.environ.get("DECENT_PR", "0"))    # 试 (user 2026-11-28 追加): 相对衰减幅度模式 — 不用衰减翻仓线, 改判当根 |hist| <= DECENT_PR x 段内峰 (衰减幅度 = 1 - 当根/峰); 0=关 (用翻仓线)
        DEC_PEAK_MIN = float(os.environ.get("DEC_PEAK_MIN", "11.7"))  # 衰减登记峰门: 统一管 dec_pend 登记 / rev_pend 登记 / HB 登记三处, 及 SP 短峰带上限 (<DEC_PEAK_MIN); 原定版 12; 2026-11-26 0.3 细扫 (与逆势 CTR_PEAK_MIN 同步同值) 11.7 为全场唯一正格 (Δ净 +218.24、三年全正), user 同日令「先定 11.7」——研究默认已改 (同 DEC_CONF 0.925 先例), gen/console 全环境定版攒着之后一并做、生产锚仍 final6 (峰门 12/11)。逆势 D/DF 登记走 CTR_PEAK_MIN (同日同步先定 11.7, 原 11)
        CTR_PEAK_MIN = float(os.environ.get("CTR_PEAK_MIN", "11.7"))  # 逆势 D/DF 衰减登记峰门; 原定版 11 (user 2026-11-24 晚定版); 2026-11-26 峰门细扫与 STD 侧同步同值, user 令先定 11.7 (研究默认, 全环境定版攒着之后做)  # 逆势衰减路 (D/DF) 独立峰值门槛 (试; user 2026-11-24: 普通 REV/dec_pend 的 >=12 不动, 只测逆势路要不要这个门; 原始衰减信号本身在 _decay_signals 里有 peak>=6 的底)  # 衰减平仓同根翻逆势 (试, 默认关; user 2026-11-24 点测): 普通单 (STD/HB) 被衰减 exit (DECAY/DECAYF) 平掉的决策根上, 若背景 (bg_r) 没齐到反方向, 同根翻成逆势单 (次根开盘一边平一边开, =真翻仓); DECAY->D 支 (src_wave 取 dec_pend 登记根所属波)、DECAYF->DF 支 (src_wave 取决策根所属波); 其余出场 (D4/BG/FLIP/HB/SL/EOD) 与 REV 衰减单的衰减 exit 不翻  # 同上, 触发根是灰柱时看此值; 两门只管逆势路 (F/DF 的触发根、D 的确认根)  # HB 确认口径: truew=次根仍回补方向真色柱 / adv3=次根反向|hist|>3 / adv09=次根反向且>=触发根x0.9 (不利波没衰减) / adv100=次根反向且>=触发根 (没变短); 后三档 = user 2026-11-24 澄清的「等下一根是不是真的 unfavor」  # 逆势单 HB 回补平改等一根确认 (试, 默认关; user 2026-11-24 问后加): _hb_trigger 触发根只登记, 次根仍是回补方向真色柱 (_hb_true_w) 才平, 否则作废; 只管逆势单的 HB 出场, REV 衰减单 HB 出场仍当根即定  # 逆势单特殊退场模式: confirm=触发后按 dec_pend 同款确认规则等确认 / direct=触发根即定 (次根开盘执行, 与全策略收盘类出场同口径)
        BG_H3 = os.environ.get("BG_H3") == "1"             # 背景改 SSL+HAMA3m (去掉 HAMA 1m)
        BG3_SOFT = os.environ.get("BG3_SOFT", "1") == "1"  # HAMA3m 黄色不卡进场 (user 2026-11-22 采用; 进场侧放宽, 出场仍严格; BG3_SOFT=0 关)
        # FOMC 决议日全天不做 (user 2026-11-22; 日期=美联储官网日历会议第二天)
        FOMC = {"2024-01-31", "2024-03-20", "2024-05-01", "2024-06-12", "2024-07-31", "2024-09-18", "2024-11-07", "2024-12-18",
                "2025-01-29", "2025-03-19", "2025-05-07", "2025-06-18", "2025-07-30", "2025-09-17", "2025-10-29", "2025-12-10",
                "2026-01-28", "2026-03-18", "2026-04-29", "2026-06-17", "2026-07-29", "2026-09-16", "2026-10-28", "2026-12-09"}
        if os.environ.get("FOMC_OFF", "1") == "1":
            DAYS = [d for d in DAYS if d not in FOMC]

        # ---------- 3m bars ----------
        rows = []
        for d, g in c.groupby("dstr"):
            idx = g.index.to_numpy()
            for k in range(0, len(idx) - 2, 3):
                ii = idx[k:k + 3]
                rows.append((ii[-1], O[ii[0]], H[ii].max(), L[ii].min(), C[ii[-1]]))
        last1, O3, H3, L3, C3 = (np.array([r[j] for r in rows]) for j in range(5))
        print("3m bars:", len(rows))

        # ---------- 跳空缝合 (试, 默认关; GAP_LAMBDA>0 启用) ----------
        # 指标层 (SSL/HAMA/QQE/ATR/午间 slope) 改吃去跳空价格: 每日全天 bar 统一平移
        # -lambda x 累计隔夜跳空 (cumgap = sum over days of (今开-昨收)), 序列跨日连续;
        # 执行/结算 (ep/xp/roi) 仍用真实 O/H/L/C, 分毫不动。与 WER 三臂 slope 缝合
        # (2026-11-23 定版) 同族, 此处是整指标栈版。lambda=0 时 Oi=O 等, 行为不变。
        GAP_LAMBDA = float(os.environ.get("GAP_LAMBDA", "0"))
        if GAP_LAMBDA > 0:
            _days_u = list(dict.fromkeys(DSTR.tolist()))
            _first_i = {}; _last_i = {}
            for _i, _d in enumerate(DSTR):
                if _d not in _first_i: _first_i[_d] = _i
                _last_i[_d] = _i
            _cum = 0.0; _shift = np.zeros(N)
            _prev_last = None
            for _d in _days_u:
                _f = _first_i[_d]
                if _prev_last is not None:
                    _cum += float(O[_f] - C[_prev_last])
                _shift[_f:_last_i[_d] + 1] = GAP_LAMBDA * _cum
                _prev_last = _last_i[_d]
            Oi, Hi, Li, Ci = O - _shift, H - _shift, L - _shift, C - _shift
            _rows_a = []
            for d, g in c.groupby("dstr"):
                idx = g.index.to_numpy()
                for k in range(0, len(idx) - 2, 3):
                    ii = idx[k:k + 3]
                    _rows_a.append((ii[-1], Oi[ii[0]], Hi[ii].max(), Li[ii].min(), Ci[ii[-1]]))
            _l1, O3i, H3i, L3i, C3i = (np.array([r[j] for r in _rows_a]) for j in range(5))
            assert (_l1 == last1).all()
            print("gap stitch on: lambda=%.2f total drift %.1f" % (GAP_LAMBDA, _cum))
        else:
            Oi, Hi, Li, Ci = O, H, L, C
            O3i, H3i, L3i, C3i = O3, H3, L3, C3
        # 分层选择 (GAP_LAYERS: all=全栈 / ssl / hama / qqe 单层; 默认 all 保持全栈版行为):
        # ATR 与午间 slope 只在 all 时缝 (单层臂里保持真实价, 保证单层归因干净)。
        _LY = set(x.strip() for x in os.environ.get("GAP_LAYERS", "all").split(",") if x.strip())
        _ALL = "all" in _LY
        Hs, Ls, Cs = (Hi, Li, Ci) if (_ALL or "ssl" in _LY) else (H, L, C)
        H3s, L3s, C3s = (H3i, L3i, C3i) if (_ALL or "ssl" in _LY) else (H3, L3, C3)
        Oh, Hh, Lh, Ch = (Oi, Hi, Li, Ci) if (_ALL or "hama" in _LY) else (O, H, L, C)
        O3h, H3h, L3h, C3h = (O3i, H3i, L3i, C3i) if (_ALL or "hama" in _LY) else (O3, H3, L3, C3)
        Cq = Ci if (_ALL or "qqe" in _LY) else C
        Ht, Lt, Ct = (Hi, Li, Ci) if _ALL else (H, L, C)

        def ema(x, n):
            a = 2.0 / (n + 1)
            out = np.empty_like(x); out[0] = x[0]
            for i in range(1, len(x)):
                out[i] = a * x[i] + (1 - a) * out[i - 1]
            return out

        def wma(x, n):
            w = np.arange(1, n + 1, dtype=float)
            out = np.full(len(x), np.nan)
            for i in range(n - 1, len(x)):
                out[i] = float(np.dot(x[i - n + 1:i + 1], w) / w.sum())
            out[:n - 1] = x[:n - 1]
            return out

        def sma(x, n):
            out = np.full(len(x), np.nan)
            cs = np.cumsum(np.insert(x, 0, 0.0))
            out[n - 1:] = (cs[n:] - cs[:-n]) / n
            return out

        def ssl_state(h, l, cl, n=200):
            mah = sma(h, n); mal = sma(l, n)
            st = np.zeros(len(cl), dtype=int)
            cur = 0
            for i in range(len(cl)):
                if not np.isnan(mah[i]):
                    if cl[i] > mah[i]: cur = 1
                    elif cl[i] < mal[i]: cur = -1
                st[i] = cur
            return mah, mal, st

        def hama(o, h, l, cl):
            hac = (o + h + l + cl) / 4.0
            hao = np.empty(len(cl)); hao[0] = (o[0] + cl[0]) / 2.0
            for i in range(1, len(cl)):
                hao[i] = (hao[i - 1] + hac[i - 1]) / 2.0
            sc = ema(hac, 20); so = ema(hao, 25)
            # NSDT 标准染色: 符号翻转根 = 黄色(中性); 之后按同向根数渐深 (1,2,>=3 三档)
            col = np.zeros(len(cl), dtype=int)    # 1 green, -1 red, 0 yellow (背景判定用)
            shade = np.zeros(len(cl), dtype=int)  # 0 黄, ±1/±2/±3 渐深 (画线用)
            prev = 0; runlen = 0
            for i in range(len(cl)):
                s = 1 if sc[i] > so[i] else (-1 if sc[i] < so[i] else 0)
                if s == 0 or (prev != 0 and s != prev):
                    col[i] = 0; shade[i] = 0; runlen = 0
                else:
                    col[i] = s; runlen += 1
                    shade[i] = s * min(runlen, 3)
                if s != 0: prev = s
            line = wma((h + l) / 2.0, 55)  # user TV 口径: MA Line = WMA 55, source hl2
            return line, col, shade

        ssl1_mah, ssl1_mal, ssl1_st = ssl_state(Hs, Ls, Cs)
        ssl20_mah, ssl20_mal, ssl20_st = ssl_state(Hs, Ls, Cs, 20)
        ssl3_mah, ssl3_mal, ssl3_st = ssl_state(H3s, L3s, C3s)
        hama1_line, hama1_col, hama1_shade = hama(Oh, Hh, Lh, Ch)
        hama3_line, hama3_col, hama3_shade = hama(O3h, H3h, L3h, C3h)

        # 3m 值映射到 1m 根 (用已收盘的最后一根 3m)
        ssl3_at = np.zeros(N, dtype=int); hama3_at = np.zeros(N, dtype=int)
        hama3_line_at = np.full(N, np.nan); hama3_shade_at = np.zeros(N, dtype=int)
        pos3 = np.searchsorted(last1, np.arange(N), side="right") - 1
        for i in range(N):
            j = pos3[i]
            if j >= 0:
                ssl3_at[i] = ssl3_st[j]; hama3_at[i] = hama3_col[j]
                hama3_line_at[i] = hama3_line[j]; hama3_shade_at[i] = hama3_shade[j]

        # ---------- QQE 1m ----------
        q = qqe_mod(Cq)
        hist = np.asarray(q["hist"], dtype=float)
        qup = np.asarray(q["up"]).astype(bool); qdn = np.asarray(q["down"]).astype(bool)
        qcol = np.where(qup, 1, np.where(qdn, -1, 0))  # 1 蓝, -1 红, 0 灰
        # |hist|>=10 的灰柱算作真色 (user 2026-11-22 令): ecol 为全策略统一的有效颜色
        ecol = qcol.copy()
        _gm = (qcol == 0) & (np.abs(hist) >= 10)
        ecol[_gm] = np.sign(hist[_gm]).astype(int)
        # 软颜色 (EDGE_KEEP 用): 真色取 qcol, 灰柱不论大小取 hist 符号 (同号灰柱算汇合延续)
        soft = np.where(qcol != 0, qcol, np.sign(hist)).astype(int)

        TR = np.maximum(Ht - Lt, np.maximum(np.abs(Ht - np.roll(Ct, 1)), np.abs(Lt - np.roll(Ct, 1))))
        TR[0] = Ht[0] - Lt[0]
        atr1m = np.zeros(N)
        _a = float(TR[:14].mean())
        for i in range(N):
            _a = TR[i] if i == 0 else (_a * 13 + TR[i]) / 14
            atr1m[i] = _a

        # 大K专用 ATR (user 2026-11-27 试): BK_ATR_PREV=1 时三处大K判定改用前一根的 ATR
        # (不含当根自己的振幅——拿这根和它出现之前的盘面比); 默认 0 = 现行 (含当根)。
        BK_ATR_PREV = float(os.environ.get("BK_ATR_PREV", "0"))
        if BK_ATR_PREV > 0:
            atr_bk = np.empty(N); atr_bk[0] = atr1m[0]; atr_bk[1:] = atr1m[:-1]
        else:
            atr_bk = atr1m

        # 止损专用 ATR (atr_stop, user 2026-11-23 令): 开盘 ATR 爆炸主要来自每日首根 TR 吞
        # 隔夜跳空; TR 序列照旧, 只把每日首根的 prevC 换成 prevC_adj = 昨收 + w*(今开-昨收)
        # (w=STOP_GAPW: 1=全剔跳空, 0=原样), 再用与 atr1m 相同的种子/平滑滚动。
        # 只供止损距离使用, sim 其他 ATR 用途 (午间门等) 一律仍用 atr1m。
        STOP_GAPW = float(os.environ.get("STOP_GAPW", "1.0"))
        TR_stop = TR.copy()
        _first_bar = np.ones(N, dtype=bool); _first_bar[1:] = DSTR[1:] != DSTR[:-1]
        for _i in np.where(_first_bar)[0]:
            if _i == 0:
                continue
            _pc = C[_i - 1]; _pca = _pc + STOP_GAPW * (O[_i] - _pc)
            TR_stop[_i] = max(H[_i] - L[_i], abs(H[_i] - _pca), abs(L[_i] - _pca))
        atr_stop = np.zeros(N)
        _a = float(TR_stop[:14].mean())
        for i in range(N):
            _a = TR_stop[i] if i == 0 else (_a * 13 + TR_stop[i]) / 14
            atr_stop[i] = _a

        DEC_TRIG_MIN = float(os.environ.get("DEC_TRIG_MIN", "4"))  # 衰减信号真色触发根 |hist| 下限 (试; 默认 4 = 现行, 源自 QQE fork 移植; 设 3 约等于取消此门, 真色定义本身是 |h|>3)

        DEC_PEAK_CAP = float(os.environ.get("DEC_PEAK_CAP", "0"))  # 试 (user 2026-11-24 晚): 触发线峰值封顶, 只影响 _trig_line 入参 (登记门/快速支仍用真峰); 0=关
        DEC_MONO_B = float(os.environ.get("DEC_MONO_B", "0.225"))  # 定版 (user 2026-11-24 晚采纳): 单调纯度缩放触发线 — 线 x max(FLOOR, 1+B*(2m-1)), m=(峰-当根)/Σ|Δhist| (峰根到当根); 路径<2根 m=0.5 中性; 剂量线 0.20-0.2375 平台、0.225 峰 Δ净 +586.36 (峰>=24 时), 0.25 后断崖; env =0 回旧线
        DEC_MONO_FLOOR = float(os.environ.get("DEC_MONO_FLOOR", "0.85"))  # 定版: 单调惩罚下限 — 缩放因子不低于 0.85 (choppy 不罚到翻不了); 消融 penalty-only 独立 Δ净 +59~+64 且分年全正
        DEC_MONO_PEAK_MIN = float(os.environ.get("DEC_MONO_PEAK_MIN", "23"))  # 定版 (user 2026-11-24 晚定 23): mono 只作用于峰 >= 23 的衰减 (低峰保持原线); 峰下限 18-24 宽平台 Δ净 +564~+601 三年全正, 25 起掉档
        DEC_MONO_SIDE = os.environ.get("DEC_MONO_SIDE", "both")  # 试 (user 2026-11-24 晚消融): both=双向 / bonus=只奖不罚 (因子>=1) / penalty=只罚不奖 (因子<=1)
        DEC_MONO_PEN_ALL = os.environ.get("DEC_MONO_PEN_ALL") == "1"  # 试 (user 2026-11-25 00:20): 惩罚侧不吃峰下限 — choppy 波 (如峰 17 的锯齿衰减) 够不到 23, 惩罚对任意峰生效; 奖励侧仍须峰 >= PEAK_MIN; 默认关
        FAIL_W = int(os.environ.get("FAIL_W", "0"))  # 试 (user 2026-11-24 晚): 跟随/回补失败出场窗口 (开仓执行根起算的根数, 含执行根); 0=关
        FAIL_R = float(os.environ.get("FAIL_R", "0.5"))  # 失败线 (相对口径, user 2026-11-24 23:14 修订): 有利波 hist*dir <= FAIL_R x 开仓决策根 |hist| 判失败
        FAIL_CONF = os.environ.get("FAIL_CONF") == "1"  # 试 (user 2026-11-24 23:58): 失败触发只登记、等一根确认 — 次根有利波涨回 失败线x(1+FAIL_G) 以上才活, 否则 exit
        FAIL_G = float(os.environ.get("FAIL_G", "0"))  # 确认恢复门槛: 次根 hist*dir 须 > FAIL_R x 开仓根|hist| x (1+FAIL_G)
        NWG_T = float(os.environ.get("NWG_T", "0"))  # 试 (user 2026-11-25 00:06): 波浪管理「新波反向」反向柱 |hist| >= NWG_T 时绕过 WM 同波门直接平 — 逆势翻仓单 (D/DF/同根翻) 的来源波与持仓反向、波账内永远同波, FLIP 构造上永不触发 (2026-07-28 案: 逆势 call 对面红波 -9.40 全程被同波门挡住); 0=关 (定版行为)。CTR_BRK3 已证同波干预方向不对, 本开关不再测
        BK_K = float(os.environ.get("BK_K", "2.5"))      # 大K等反弹 (定版默认开; user 2026-11-27 上线, 2026-11-29 定版打包): 持仓中出现逆向大K (实体 >= K x ATR(1m), 盘中价止损之后、收盘类出场之前判, 最高优先) -> 进入等待: 等价格从大K收盘价往有利方向弹回大K实体的 BK_R 倍即平 (BKWR), 最多等 BK_W 根收盘判定、到期未达即平 (BKWX); 等待期以 BKHOLD 压住全部收盘类出场 (盘中 SL 不动)。0=关
        BK_R = float(os.environ.get("BK_R", "0.7"))      # 等反弹: 需弹回的实体比例 (定版打包: 五成 -> 七成)
        BK_W = int(os.environ.get("BK_W", "8"))          # 等反弹: 最多等几根 (定版打包: 5 -> 8 根)
        BK_TPK = float(os.environ.get("BK_TPK", "0"))    # 大K止盈 (试, 默认关): 持仓中出现顺向大K (实体 >= K x ATR) -> 记时, BK_TP_M 根后平仓 (BKTP); 0=关
        BK_TP_M = int(os.environ.get("BK_TP_M", "3"))    # 大K止盈: 大K后第几根收盘判定平仓
        BK_NFK = float(os.environ.get("BK_NFK", "0"))    # 大K不跟随 (试, 默认关): 任意大K (实体 >= K x ATR, 双向) 出现后 BK_NF_W 根内 (含当根) 挡跟随类开仓; 0=关
        BK_NF_W = int(os.environ.get("BK_NF_W", "0"))    # 大K不跟随: 挡大K后几根 (0=只挡当根)
        BK_NF_SCOPE = os.environ.get("BK_NF_SCOPE", "std")  # 不跟随范围: std=只挡 STD 跟随路; all=再加 CTR 的 F/FF 跟随支
        BK_RANGE = float(os.environ.get("BK_RANGE", "0"))  # 试 (user 2026-11-29): 等反弹的大K改用全幅 (H-L) 量柱子 — 触发 = 收盘逆向且全幅 >= BK_K x ATR, 等待的弹回标尺 = 全幅 x BK_R; 只作用于等反弹的触发与登记 (止盈/不跟随仍用实体)。0=关 (现行实体口径)
        BK_K2 = float(os.environ.get("BK_K2", "0"))      # 等反弹分档 (试, user 2026-11-29): 触发倍数 m=(实体或全幅)/ATR >= BK_K2 的等待改用 BK_W2/BK_R2; 0=不分档
        BK_W2 = int(os.environ.get("BK_W2", "0"))        # 分档: 第二档最多等几根 (0=同 BK_W)
        BK_R2 = float(os.environ.get("BK_R2", "-1"))     # 分档: 第二档弹回比例 (-1=同 BK_R)
        BK_K3 = float(os.environ.get("BK_K3", "0"))      # 等反弹第三档: m >= BK_K3 改用 BK_W3/BK_R3; 0=关
        BK_MINB = float(os.environ.get("BK_MINB", "2.0"))  # 等反弹早盘实体下限 (定版打包, user 2026-11-29): 触发根距当日首根 < BK_MINB_T 根 (早盘) 时实体还须 >= BK_MINB 点; 0=关
        BK_MINB_T = int(os.environ.get("BK_MINB_T", "90"))  # 早盘界 (根数; 90 = 11:00 前); 9999 = 全天
        BK_W3 = int(os.environ.get("BK_W3", "0"))        # 分档: 第三档最多等几根 (0=同 BK_W)
        BK_R3 = float(os.environ.get("BK_R3", "-1"))     # 分档: 第三档弹回比例 (-1=同 BK_R)
        BK_LOG = os.environ.get("BK_LOG", "")            # 试: 等反弹每次触发把倍数 m 逐行追加到该文件 (数各档人群用)
        # 三件套共同豁免: 开盘前 10 根 (ATR 未定型) 不触发/不登记; 15:55 根不进等待 (日终平照常)
        BGFRZ_N = int(os.environ.get("BGFRZ_N", "0"))  # 试 (user 2026-11-25 00:18): 背景破 (BG) 平仓后冻结 N 根 — 冻结期内 (STD 决策根距 BG 决策根 <= N) STD 跟随不开 (含 OW 接管, 同走 STD 路); REV/HB/FIRST 之外的路不受影响 (FIRST 是 STD 路内分支, 随 STD 一起冻); 0=关。判负 (追加 34)
        CTR_STALL_N = int(os.environ.get("CTR_STALL_N", "0"))      # 试 (user 2026-11-25 09:21): 衰减停滞平搬逆势单 — 衰减生逆势单 (D/DF/同根翻) 开仓后, 对面波连续 N 根 |hist| >= 登记/触发根 |hist| x R -> 只平不翻 (老 3m 基线同名机制); 0=关
        CTR_STALL_R = float(os.environ.get("CTR_STALL_R", "0.8"))  # 停滞比 (老版 0.8)
        GAPF_T = float(os.environ.get("GAPF_T", "5"))    # 试 (user 2026-11-25 09:17): 跳空日门 — 当日 |今开-昨收| >= GAPF_T 点算跳空日。判负 (追加 38): 12 格 Δ净全负
        GAPF_W = int(os.environ.get("GAPF_W", "0"))      # 试 (同上): 跳空日开盘等 W 根再开跟随 — STD 决策根距日首 < W 不开 (含 FIRST/OW, 同走 STD 路); CTR F 起点 09:40 已晚于任何 W<=8, 不受影响; REV/HB/CTR D/DF 不动; 0=关
        FAIL_MODE = os.environ.get("FAIL_MODE", "both")  # std=只管 STD 跟随单 / hb=只管 HB 回补单 / both=都管
        HBQ_MODE = int(os.environ.get("HBQ_MODE", "0"))  # 回补速败 (试, 默认关; user 2026-11-26): 只管 HB 回补单; 1=只平 / 2=平+反向开。与 FAIL 的区别: FAIL 拿进场决策根比水平 (已判负), 本路拿前一根比连缩步数
        HBQ_N = int(os.environ.get("HBQ_N", "1"))        # 连缩步数门槛: 自己波连续 HBQ_N 步每步 <= 前根 x HBQ_R 才判失败
        HBQ_R = float(os.environ.get("HBQ_R", "1.0"))    # 每步缩的比例上限: 1.0 = 只要比前根短就算一步
        HBQ_D = int(os.environ.get("HBQ_D", "2"))        # 截止: 决策根距进场执行根 <= HBQ_D 根 (回补之后马上 1-2 根)

        def _trig_line(peak):
            p = min(float(peak), DEC_PEAK_CAP) if DEC_PEAK_CAP > 0 else float(peak)
            return p * 0.80 ** (1.0 + max(0.0, p - 12.0) / 16.0)

        DEC_PEAK_NOCUT = os.environ.get("DEC_PEAK_NOCUT", "1") == "1"  # 定版 (user 2026-11-24 晚采纳): 衰减信号峰值看 LB10 内全部同向真色柱, |h|<=3 小/灰柱不断段 (真反色/跨日仍断); 对旧段内峰 Δ毛 +347.28 / Δ净 +222.28、分年全正; env =0 回旧段内峰。dec_up/dec_dn 全消费者 (REV/HB/DECAY/CTR) 同步受影响
        DEC_LB = int(os.environ.get("DEC_LB", "10"))  # 衰减信号峰值回看窗长 (定版 10; 2026-11-24 晚 user 令扫窗长)

        def _decay_signals(mask, opp):
            """LB10 段内峰值; 当根 |hist| <= 触发线 且 <= 前根x0.9 -> 信号 {bar: peak}。
            断段: 真反色 / |h|<=3 (本根豁免; DEC_PEAK_NOCUT 时不断) / 跨日; 真色触发根须 |h|>=DEC_TRIG_MIN (默认4), 灰根可触发。"""
            out = {}
            for i in range(N):
                ca = abs(hist[i])
                lo = max(0, i - DEC_LB)
                seg_lo = lo
                for j in range(i, lo - 1, -1):
                    if j < i and DSTR[j] != DSTR[i]:
                        seg_lo = j + 1
                        break
                    if opp[j] or (j < i and abs(hist[j]) <= 3 and not DEC_PEAK_NOCUT):
                        seg_lo = j + 1
                        break
                seg_js = [j for j in range(seg_lo, i + 1)
                          if mask[j] and abs(hist[j]) > 3]
                if not seg_js:
                    continue
                if mask[i] and ca < DEC_TRIG_MIN:
                    continue
                peak = max(abs(hist[j]) for j in seg_js)
                if ca >= peak:
                    continue
                prev_ca = abs(hist[i - 1]) if i - 1 >= seg_lo else 999.0
                line = _trig_line(peak)
                if DEC_MONO_B > 0 and (peak >= DEC_MONO_PEAK_MIN or (DEC_MONO_PEN_ALL and DEC_MONO_SIDE != "bonus")):
                    ppos = max(j for j in seg_js if abs(hist[j]) == peak)
                    if i - ppos < 2:
                        m = 0.5
                    else:
                        walked = sum(abs(abs(hist[k]) - abs(hist[k - 1]))
                                     for k in range(ppos + 1, i + 1))
                        m = 0.5 if walked <= 0 else min(1.0, max(0.0, (peak - ca) / walked))
                    _fraw = 1.0 + DEC_MONO_B * (2.0 * m - 1.0)
                    if DEC_MONO_SIDE == "bonus":
                        line *= max(1.0, _fraw) if peak >= DEC_MONO_PEAK_MIN else 1.0
                    elif DEC_MONO_SIDE == "penalty":
                        line *= min(1.0, max(DEC_MONO_FLOOR, _fraw))
                    elif _fraw < 1.0 or peak >= DEC_MONO_PEAK_MIN:
                        # 惩罚侧 (PEN_ALL 时) 不吃峰下限; 奖励侧仍须峰 >= PEAK_MIN
                        line *= max(DEC_MONO_FLOOR, _fraw)
                if peak >= 6 and ca <= line and ca <= prev_ca * 0.9:
                    out[i] = peak
                    _pp = max(j for j in seg_js if abs(hist[j]) == peak)
                    DEC_PEAK_GREY[i] = bool(qcol[_pp] == 0)  # 峰值根是否灰柱 (CTR_PKB 用)
            return out

        DEC_PEAK_GREY = {}  # 衰减信号根 -> 其段内峰值根是否灰柱 (qcol==0); _decay_signals 填充
        dec_up = _decay_signals(ecol == 1, ecol == -1)
        dec_dn = _decay_signals(ecol == -1, ecol == 1)
        # ---- 衰减翻仓线 (逐根): 与 _decay_signals 完全同口径 — LB10 段内峰 -> _trig_line
        # (定版门槛函数 底数 0.80 / 除数 16) -> mono 纯度缩放; 峰 < 6 无线 (inf)。DECENT 过滤用。
        def _dec_line(mask, opp):
            out = np.full(N, np.inf)
            avg_out = np.zeros(N)
            for i in range(N):
                ca = abs(hist[i])
                lo = max(0, i - DEC_LB)
                seg_lo = lo
                for j in range(i, lo - 1, -1):
                    if j < i and DSTR[j] != DSTR[i]:
                        seg_lo = j + 1
                        break
                    if opp[j] or (j < i and abs(hist[j]) <= 3 and not DEC_PEAK_NOCUT):
                        seg_lo = j + 1
                        break
                seg_js = [j for j in range(seg_lo, i + 1)
                          if mask[j] and abs(hist[j]) > 3]
                if not seg_js:
                    continue
                avg_out[i] = sum(abs(hist[j]) for j in seg_js) / len(seg_js)
                peak = max(abs(hist[j]) for j in seg_js)
                if peak < 6:
                    continue
                line = _trig_line(peak)
                if DEC_MONO_B > 0 and (peak >= DEC_MONO_PEAK_MIN or (DEC_MONO_PEN_ALL and DEC_MONO_SIDE != "bonus")):
                    ppos = max(j for j in seg_js if abs(hist[j]) == peak)
                    if i - ppos < 2:
                        m = 0.5
                    else:
                        walked = sum(abs(abs(hist[k]) - abs(hist[k - 1]))
                                     for k in range(ppos + 1, i + 1))
                        m = 0.5 if walked <= 0 else min(1.0, max(0.0, (peak - ca) / walked))
                    _fraw = 1.0 + DEC_MONO_B * (2.0 * m - 1.0)
                    if DEC_MONO_SIDE == "bonus":
                        line *= max(1.0, _fraw) if peak >= DEC_MONO_PEAK_MIN else 1.0
                    elif DEC_MONO_SIDE == "penalty":
                        line *= min(1.0, max(DEC_MONO_FLOOR, _fraw))
                    elif _fraw < 1.0 or peak >= DEC_MONO_PEAK_MIN:
                        line *= max(DEC_MONO_FLOOR, _fraw)
                out[i] = line
            return out, avg_out
        DECLINE_UP, SEGAVG_UP = _dec_line(ecol == 1, ecol == -1)
        DECLINE_DN, SEGAVG_DN = _dec_line(ecol == -1, ecol == 1)
        # ---- 段内峰值 (同衰减段规矩; DECENT_PR 相对衰减幅度模式用) ----
        def _seg_peak(mask, opp):
            out = np.zeros(N)
            for i in range(N):
                lo = max(0, i - DEC_LB)
                seg_lo = lo
                for j in range(i, lo - 1, -1):
                    if j < i and DSTR[j] != DSTR[i]:
                        seg_lo = j + 1
                        break
                    if opp[j] or (j < i and abs(hist[j]) <= 3 and not DEC_PEAK_NOCUT):
                        seg_lo = j + 1
                        break
                pk = 0.0
                for j in range(seg_lo, i + 1):
                    if mask[j] and abs(hist[j]) > 3 and abs(hist[j]) > pk:
                        pk = abs(hist[j])
                out[i] = pk
            return out
        SEGPK_UP = _seg_peak(ecol == 1, ecol == -1)
        SEGPK_DN = _seg_peak(ecol == -1, ecol == 1)
        DECENT_BLOCK = 0  # 仪表化: 衰减线过滤挡下的 STD 开仓数 (DECENT_ON 时)
        # 波持续根数 (fav 波账口径: |h|>=3 定波色、反向 >=3 断波、<3 不断波、跨日重置):
        # WSTART[i] = i 所在波第一根的全局序号; 某根的波龄 = i - WSTART[i] + 1
        WSTART = [0] * N
        _wcc = 0
        _wcs = 0
        for _i in range(N):
            if _i == 0 or DSTR[_i] != DSTR[_i - 1]:
                _wcc = 0
                _wcs = _i
            if abs(hist[_i]) >= 3:
                _sg = 1 if hist[_i] > 0 else -1
                if _sg != _wcc:
                    _wcc = _sg
                    _wcs = _i
            WSTART[_i] = _wcs

        # ---- 波账 WAVE_ID (WM_FLIP 用): fav 口径波段划分 (user 既定波浪计数) ----
        # |hist|<3 的根忽略 (不算波、不断波, 归属当前波); |hist|>=3 的根按 raw hist 符号
        # 定波色, 反向 >=3 的根断波并开新波; 跨日重置 (波不跨日, 与衰减单日内持仓一致)。
        # 与进场侧 _decay_signals 的切分不同: 那是逐根 LB10 局部回看 (断段=真反色 ecol /
        # 任一 |h|<=3 非本根 / 跨日, 段长上限 10 根), 只为取段内峰值, 不给每根分配稳定
        # 波 id, 无法当账本; 本账本是它的全帧持久化版本, 断波口径换成 fav 口径
        # (与 waveflip 诊断的同波嫌疑定义同口径)。纯只读数组, 开关关时不影响任何输出。
        WAVE_ID = np.full(N, -1, dtype=int)
        _wid = 0; _wsgn = 0; _wcur = -1
        for _i in range(N):
            if _i > 0 and DSTR[_i] != DSTR[_i - 1]:
                _wsgn = 0; _wcur = -1
            _h = hist[_i]
            if abs(_h) >= 3:
                _s = 1 if _h > 0 else -1
                if _s != _wsgn:
                    _wid += 1; _wsgn = _s; _wcur = _wid
            elif WAVE_BRK3:
                _wsgn = 0; _wcur = -1  # |h|<3 即断波 (WAVE_BRK3 试): 之后的 >=3 柱另起新波
            WAVE_ID[_i] = _wcur

        # ---- 第二本波账 WAVE_ID2 (CTR_BRK3 用): |hist|<3 即断波口径, 只喂逆势单同波门 ----
        WAVE_ID2 = np.full(N, -1, dtype=int)
        _wid = 0; _wsgn = 0; _wcur = -1
        for _i in range(N):
            if _i > 0 and DSTR[_i] != DSTR[_i - 1]:
                _wsgn = 0; _wcur = -1
            _h = hist[_i]
            if abs(_h) >= 3:
                _s = 1 if _h > 0 else -1
                if _s != _wsgn:
                    _wid += 1; _wsgn = _s; _wcur = _wid
            else:
                _wsgn = 0; _wcur = -1
            WAVE_ID2[_i] = _wcur


        # ---- 续波专用波账 (XW 试; user 2026-11-27 修正口径): 波 = 同日 |hist|>=3
        # 的同号连续 run; |hist|<3 的根不属任何波且断波 (与波浪管理 WAVE_ID 的
        # fav 口径不同: 那边 <3 忽略不断波; 本口径同 WAVE_ID2/BRK3 的断法, 只喂
        # 续波的「新波」判定, 不动波浪管理出场)。XW_OK[i]: bar i 是某波前
        # XW_MAXAGE 根之一, 且同日上一个同向波 (总长 >= XW_MINLEN、且波内至少
        # 一根真色柱 qcol==波向) 其末根距 i 不超过 XW_GAP 根。纯只读数组。
        SEG_DIR = np.zeros(N, dtype=int)
        SEG_AGE = np.zeros(N, dtype=int)
        XW_OK = np.zeros(N, dtype=bool)
        XW_PDIR = np.zeros(N, dtype=int)
        if True:
            _segs = []  # (dir, start, end, has_true_color)
            _i = 0
            while _i < N:
                if abs(hist[_i]) >= 3:
                    _s = 1 if hist[_i] > 0 else -1
                    _j = _i; _tc = (int(qcol[_i]) == _s)
                    while (_j + 1 < N and DSTR[_j + 1] == DSTR[_i]
                           and abs(hist[_j + 1]) >= 3 and (1 if hist[_j + 1] > 0 else -1) == _s):
                        _j += 1
                        if int(qcol[_j]) == _s:
                            _tc = True
                    _segs.append((_s, _i, _j, _tc))
                    for _k in range(_i, _j + 1):
                        SEG_DIR[_k] = _s; SEG_AGE[_k] = _k - _i + 1
                    _i = _j + 1
                else:
                    _i += 1
            _last_seg = {}
            for (_s, _a, _b, _tc) in _segs:
                for _k in range(_a, min(_b, _a + XW_MAXAGE - 1) + 1):
                    _p = _last_seg.get(_s)
                    if (_p is not None and DSTR[_p[1]] == DSTR[_k] and _p[3]
                            and (_p[2] - _p[1] + 1) >= XW_MINLEN and (_k - _p[2]) <= XW_GAP):
                        XW_OK[_k] = True; XW_PDIR[_k] = _s
                _last_seg[_s] = (_s, _a, _b, _tc)

        # ---- 回补门槛 (F1 定版 _hb_trigger 逐字移植; user 2026-11-22 令加进衰减单 exit):
        # 原向波重涨达到门槛 -> 平掉衰减单 (只平不开)。marker = 进场根 |hist| 基准。
        def _hb_true(j, sgn):
            return bool(qup[j]) and abs(hist[j]) >= 4 if sgn > 0 else bool(qdn[j]) and abs(hist[j]) >= 4


        def _hb_gray(j):
            if abs(hist[j]) <= 3:
                return False
            return not _hb_true(j, 1) and not _hb_true(j, -1)


        def _hb_true_w(j, sgn, gmin=10.0):
            if _hb_true(j, sgn):
                return True
            return _hb_gray(j) and hist[j] * sgn > 0 and abs(hist[j]) >= gmin


        def _tier_mult(mult, v):
            # 按参照根长度挑倍数: 2 元 = 现行两档 (<=5 / 其余); 4 元 = 四档
            # (短 <=5 / 中 5-10 / 长 10-20 / 超长 >20, user 2026-11-26 令测)。
            a = abs(v)
            if len(mult) >= 4:
                return mult[0] if a <= 5 else (mult[1] if a <= 10 else (mult[2] if a <= 20 else mult[3]))
            if len(mult) == 3:
                return mult[0] if a <= 5 else (mult[1] if a <= 10 else mult[2])
            return mult[0] if a <= 5 else mult[1]


        def _hb_trigger(i, tdir, marker, mult=(2.0, 1.2), gmin=10.0):
            # "比前根"两档倍数由 mult 给定 (小档 |前|<=5 / 大档): 衰减单出场调用用默认
            # (2.0, 1.2) 现行不变; HB 进场路传 HB_ENTRY_MULT 定版常数 (1.4, 1.0)。
            # 定版公式里不留剂量参数 (user 2026-11-23): 剂量直接写进门槛数字。
            # gmin = 灰柱资格门 (默认 10 = 定版; 出场调用传 HB_EXIT_GRAY 做剂量扫)。
            if not _hb_true_w(i, tdir, gmin):
                return False
            hc = abs(hist[i])
            if hc > marker * 1.2:
                return True
            if i >= 1:
                hp = hist[i - 1]
                if hp * tdir > 0 and abs(hp) > 3:
                    nd = _tier_mult(mult, hp)
                    if hc > abs(hp) * nd:
                        return True
            if i >= 2:
                h1, h2 = hist[i - 2], hist[i - 1]
                if (h1 * tdir > 0 and h2 * tdir > 0 and abs(h1) > 3 and abs(h2) > 3
                        and abs(h2) > abs(h1) and hc > abs(h2)):
                    nd1 = _tier_mult(mult, h1)
                    if hc > abs(h1) * nd1:
                        return True
            if i >= 1:
                hp = hist[i - 1]
                if hp * tdir > 0 and abs(hp) > 3 and abs(hp) > marker and hc > marker:
                    return True
            return False

        bg = np.zeros(N, dtype=int); bg3 = np.zeros(N, dtype=int); bg_e = np.zeros(N, dtype=int); bg_r = np.zeros(N, dtype=int)
        for i in range(N):
            if ssl1_st[i] == 1 and hama3_at[i] == 1 and (BG_H3 or hama1_col[i] == 1):
                bg[i] = 1
            elif ssl1_st[i] == -1 and hama3_at[i] == -1 and (BG_H3 or hama1_col[i] == -1):
                bg[i] = -1
            if ssl1_st[i] == 1 and ssl3_at[i] == 1 and hama3_at[i] == 1:
                bg3[i] = 1
            elif ssl1_st[i] == -1 and ssl3_at[i] == -1 and hama3_at[i] == -1:
                bg3[i] = -1
            # 进场侧背景: HAMA3 黄色 (0) 不卡, 只挡真反向
            if ssl1_st[i] == 1 and hama1_col[i] == 1 and hama3_at[i] != -1:
                bg_e[i] = 1
            elif ssl1_st[i] == -1 and hama1_col[i] == -1 and hama3_at[i] != 1:
                bg_e[i] = -1
            # REV (衰减trigger) 专用背景: 只看 SSL+HAMA1m, HAMA3 任何颜色都不卡 (user 2026-11-22 令)
            if ssl1_st[i] == 1 and hama1_col[i] == 1:
                bg_r[i] = 1
            elif ssl1_st[i] == -1 and hama1_col[i] == -1:
                bg_r[i] = -1

        # 强跟随趋势门: 带遗忘累计斜率 (每日归零, S = SF_LAM*S + 本根收盘涨跌), 只读数组不改逻辑
        _SF_S = np.zeros(N)
        _sv = 0.0
        for i in range(N):
            if i == 0 or DSTR[i] != DSTR[i - 1]:
                _sv = 0.0
            else:
                _sv = SF_LAM * _sv + (C[i] - C[i - 1])
            _SF_S[i] = _sv

        # 强跟随趋势门 (cumslope 版): 10:00 起算累计平均斜率 (点/根) = (现价 - 10:00 开盘价) / 10:00 后根数;
        # 09:30-10:00 段整个剔除, 10:00 前无值 (门关), 只读数组不改逻辑
        _SF_CS = np.full(N, np.nan)
        _i10 = -1; _base10 = 0.0
        for i in range(N):
            if i == 0 or DSTR[i] != DSTR[i - 1]:
                _i10 = -1
            if _i10 < 0 and HM[i] >= "10:00":
                _i10 = i; _base10 = float(O[i])
            if _i10 >= 0 and i > _i10:
                _SF_CS[i] = (C[i] - _base10) / (i - _i10)

        if os.environ.get("HIST_DUMP"):  # 研究用: 导出逐日 RTH 根序 hist 供分批/门控的事后定价脚本对齐 (默认不导出)
            import pickle as _pk
            _hd = {}
            for _i in range(N):
                if "09:30" <= HM[_i] <= "15:59":
                    _hd.setdefault(DSTR[_i], []).append(float(hist[_i]))
            _pk.dump(_hd, open(os.environ["HIST_DUMP"], "wb"))

        def roi(dirn, ep, xp):
            # 真 0DTE 口径 (user 2026-11-22 定): 线性 30/点 (delta 0.5 / 权利金 ~1.67), gamma 系数 2.4 (Γ≈0.08)
            # 2026-12-01 user 令钳顶点: 逆向位移钳到 -6.25 点 (读数 -93.75 封顶), 过顶点不许回弯。
            dd = dirn * (xp - ep)
            if dd < 0.0:
                dd = max(dd, -30.0 / (2 * 2.4))
            return max(30.0 * dd + 2.4 * dd * dd, -100.0)

        day_idx = {d: np.where(DSTR == d)[0] for d in DAYS}
        out = {"days": {}}
        # ---- 午间斜率门 (user 2026-11-22 定版): 12:00 起每半小时一个检查点, 只看过去 30 根
        # 价格位移 >= 0.75 x ATR 才打开接下来半小时的交易, 否则只平不开; 14:30 起解除。
        # 全因果 (检查点根为止的数据); 三年 +$595,533 (峰点, 0.5/1.0 档亦正, 1.5 转负) ----
        _SLP_N = int(os.environ.get("SLP_N", "30"))
        _SLP_T = float(os.environ.get("SLP_T", "0.75"))
        MID_ON = np.ones(N, dtype=bool)
        if _SLP_N > 0:
            _CP = {"12:00", "12:30", "13:00", "13:30", "14:00"}
            _state = True
            for _i in range(N):
                _h = HM[_i]
                if _h in _CP:
                    _state = (_i - _SLP_N >= 0) and abs(Ct[_i] - Ct[_i - _SLP_N]) >= _SLP_T * atr1m[_i]
                if "12:00" <= _h < "14:30":
                    MID_ON[_i] = _state

        # ---- 午间门指标组合 (试, 默认关; user 2026-11-23 令 slope/ER/ADX 结合细扫) ----
        # GATE_MODE 空 = 现行 slope 门走上面原代码路径, 行为分毫不变。
        # 非空时用统一状态机重算 MID_ON: 检查点 {12:00..14:00}/状态锁半小时/14:30 解除的骨架
        # 与现行完全一致, 只换检查点上的放行条件:
        #   slope: |C-C_-SLP_N| >= GATE_SLP_T * atr1m (与现行同一 slope 定义, 窗口 = SLP_N)
        #   er:    ER(GATE_ER_N) = |C-C_-N| / 过去 N 根 |dC| 之和 >= GATE_ER_T (Kaufman 效率比, 因果)
        #   adx:   Wilder ADX(GATE_ADX_N) >= GATE_ADX_T (标准平滑, 因果)
        #   and_se/and_sa/and_ea/and3: 各达标取 AND; maj3: 三者至少两者达标
        GATE_MODE = os.environ.get("GATE_MODE", "")
        GATE_SLP_T = float(os.environ.get("GATE_SLP_T", "0.75"))
        GATE_ER_T = float(os.environ.get("GATE_ER_T", "0.15"))
        GATE_ADX_T = float(os.environ.get("GATE_ADX_T", "20"))
        GATE_ER_N = int(os.environ.get("GATE_ER_N", "30"))
        GATE_ADX_N = int(os.environ.get("GATE_ADX_N", "14"))
        if GATE_MODE:
            _dc = np.abs(np.diff(C, prepend=C[0]))
            _cs = np.cumsum(np.insert(_dc, 0, 0.0))
            _er = np.zeros(N)
            for _i in range(GATE_ER_N, N):
                _den = _cs[_i + 1] - _cs[_i + 1 - GATE_ER_N]
                _er[_i] = abs(C[_i] - C[_i - GATE_ER_N]) / _den if _den > 0 else 0.0
            _n = GATE_ADX_N
            _pdm = np.zeros(N); _mdm = np.zeros(N)
            for _i in range(1, N):
                _up = H[_i] - H[_i - 1]; _dn = L[_i - 1] - L[_i]
                if _up > _dn and _up > 0: _pdm[_i] = _up
                if _dn > _up and _dn > 0: _mdm[_i] = _dn
            _sTR = np.full(N, np.nan); _sP = np.full(N, np.nan); _sM = np.full(N, np.nan)
            _sTR[_n] = TR[1:_n + 1].sum(); _sP[_n] = _pdm[1:_n + 1].sum(); _sM[_n] = _mdm[1:_n + 1].sum()
            for _i in range(_n + 1, N):
                _sTR[_i] = _sTR[_i - 1] - _sTR[_i - 1] / _n + TR[_i]
                _sP[_i] = _sP[_i - 1] - _sP[_i - 1] / _n + _pdm[_i]
                _sM[_i] = _sM[_i - 1] - _sM[_i - 1] / _n + _mdm[_i]
            _dx = np.zeros(N)
            for _i in range(_n, N):
                _pdi = 100 * _sP[_i] / _sTR[_i]; _mdi = 100 * _sM[_i] / _sTR[_i]
                _dx[_i] = 100 * abs(_pdi - _mdi) / (_pdi + _mdi) if (_pdi + _mdi) > 0 else 0.0
            _adx = np.zeros(N)
            _adx[2 * _n - 1] = float(np.mean(_dx[_n:2 * _n]))
            for _i in range(2 * _n, N):
                _adx[_i] = (_adx[_i - 1] * (_n - 1) + _dx[_i]) / _n
            def _gpass(_i):
                _ps = bool((_i - _SLP_N >= 0) and abs(Ct[_i] - Ct[_i - _SLP_N]) >= GATE_SLP_T * atr1m[_i])
                _pe = bool(_er[_i] >= GATE_ER_T)
                _pa = bool(_adx[_i] >= GATE_ADX_T)
                if GATE_MODE == "slope": return _ps
                if GATE_MODE == "er": return _pe
                if GATE_MODE == "adx": return _pa
                if GATE_MODE == "and_se": return _ps and _pe
                if GATE_MODE == "and_sa": return _ps and _pa
                if GATE_MODE == "and_ea": return _pe and _pa
                if GATE_MODE == "and3": return _ps and _pe and _pa
                if GATE_MODE == "maj3": return (_ps + _pe + _pa) >= 2
                raise ValueError("bad GATE_MODE " + GATE_MODE)
            MID_ON = np.ones(N, dtype=bool)
            _state = True
            for _i in range(N):
                _h = HM[_i]
                if _h in _CP:
                    _state = _gpass(_i)
                if "12:00" <= _h < "14:30":
                    MID_ON[_i] = _state
            _mw = ("12:00" <= HM) & (HM < "14:30")
            print("GATE_MODE=%s SLP_T=%.2f ER_T=%.2f ADX_T=%.1f mid_closed_frac=%.4f" % (
                GATE_MODE, GATE_SLP_T, GATE_ER_T, GATE_ADX_T, float((~MID_ON[_mw]).mean())))

        # ---- 午间门检查点加密 (试, 默认关; user 2026-11-24: 锁窗 15 分钟 check 一次试试) ----
        # GATE_STEP=30 (默认) 时此块不执行, 现行路径 (含 GATE_MODE 块) 分毫不变。
        # GATE_STEP=15: 检查点加密为每 15 分钟一个 (12:00/12:15/.../14:15 共十点), 状态锁 15 分钟;
        # 放行条件仍是现行 slope (|C-C_-SLP_N| >= _SLP_T * atr1m, 斜率窗口仍 SLP_N=30 根),
        # 作用窗 12:00<=hm<14:30 与 14:30 解除不变。用与现行默认路径完全相同的条件重算 MID_ON。
        if GATE_STEP != 30:
            _CPX = set()
            _m = 12 * 60
            while _m <= 14 * 60 + 15:
                _CPX.add("%02d:%02d" % (_m // 60, _m % 60))
                _m += GATE_STEP
            MID_ON = np.ones(N, dtype=bool)
            _state = True
            for _i in range(N):
                _h = HM[_i]
                if _h in _CPX:
                    _state = (_i - _SLP_N >= 0) and abs(Ct[_i] - Ct[_i - _SLP_N]) >= _SLP_T * atr1m[_i]
                if "12:00" <= _h < "14:30":
                    MID_ON[_i] = _state
            _mw = ("12:00" <= HM) & (HM < "14:30")
            print("GATE_STEP=%d checkpoints=%d mid_closed_frac=%.4f" % (
                GATE_STEP, len(_CPX), float((~MID_ON[_mw]).mean())))

        # ---- 逆势路专用斜率门槛 (定版, user 2026-11-24 晚采纳 0.30 并令全环境同步) ----
        # 另算 MID_CTR: 检查点/半小时锁/14:30 解除与顺势门同形态, 只是放行门槛换成
        # CTR_SLP_T x ATR (顺势门为 0.75)。CTR 四路吃 MID_CTR, 其余路仍吃 MID_ON。
        # 剂量扫 (ctr_report 追加 16): 0 全豁免 Δ净 -394.59 / 0.20 +20.79 / 0.30 +226.60 /
        # 0.35 +217.72 / 0.40 +52.29 / 0.50 -135.64 —— 0.30 平台峰且分年最稳 (2025 仅 -2.9)。
        # env CTR_SLP_T=-1 可关 (回全路同门), =0 等价全豁免; 与 CTR_GATE_EXEMPT 同开时本门槛优先。
        CTR_SLP_T = float(os.environ.get("CTR_SLP_T", "0.30"))
        MID_CTR = None
        if CTR_SLP_T >= 0:
            MID_CTR = np.ones(N, dtype=bool)
            _state = True
            for _i in range(N):
                _h = HM[_i]
                if _h in _CP:
                    _state = (_i - _SLP_N >= 0) and abs(Ct[_i] - Ct[_i - _SLP_N]) >= CTR_SLP_T * atr1m[_i]
                if "12:00" <= _h < "14:30":
                    MID_CTR[_i] = _state
            _mw = ("12:00" <= HM) & (HM < "14:30")
            print("CTR_SLP_T=%.2f ctr_mid_closed_frac=%.4f" % (CTR_SLP_T, float((~MID_CTR[_mw]).mean())))
        CTR_MID_ALL = MID_CTR if MID_CTR is not None else (np.ones(N, dtype=bool) if _GX_ALL else MID_ON)
        CTR_MID_F = MID_CTR if MID_CTR is not None else (np.ones(N, dtype=bool) if _GX_F else MID_ON)

        # ---- 贴边屏蔽顺手记 (user 2026-11-29 令: 一遍跑、引擎内顺手记下被贴边不开拦下的
        # 信号, 取代旧的「冠军流 + 早开流两遍对差」复算): 蓝段折叠前在折叠处留无蓝版门
        # (MID_ON_NB / CTR_MID_ALL_NB / CTR_MID_F_NB); 各进场路在其余条件全齐、仅因蓝折叠
        # 未过时调 _blue_rec 记一笔 (信号根全局索引 + 方向); 同向连根只记第一根 (一波
        # 屏蔽一个标记)。输出时按日转日局部索引挂 out["blue_blocked"] (仅 _BLK_ON 时)。
        MID_ON_NB = None
        CTR_MID_ALL_NB = None
        CTR_MID_F_NB = None
        _BLK_ON = False
        BLUE_BLOCKED = []
        _BLK_PREV = [-1, 0]
        def _blue_rec(gi, dr):
            if not _BLK_ON:
                return
            if BLUE_OK[gi]:
                return
            if _BLK_PREV[0] >= 0 and _BLK_PREV[1] == dr and gi - _BLK_PREV[0] <= 1 \
                    and DSTR[gi] == DSTR[_BLK_PREV[0]]:
                _BLK_PREV[0] = gi
                return
            BLUE_BLOCKED.append({"d": DSTR[gi], "gi": int(gi), "dir": int(dr)})
            _BLK_PREV[0] = gi
            _BLK_PREV[1] = dr

        # ---- 蓝段 (午间横盘) 进场规则 (试, 默认关; user 2026-11-28 令设计半小时级实验) ----
        # 蓝段状态 (因果, 与研究页染色同口径): WER_N 加权效率 (分子 λ0.98/分母 λ0.96, 原始收盘,
        # 连续跨日暖机) 当根 < BLUE_TH, 且当日近 BLUE_CNTW 根内至少 BLUE_CNT 根 < BLUE_TH。
        # 规则只在 BLUE_LO<=hm<BLUE_HI 窗内、经 MID_ON 与 MID_CTR 双路折叠生效 (吃这两门的
        # 进场路全覆盖; SF 路不吃午间门、不在此列, 本实验 SF 关)。模式:
        #   off     不启用 (缺省, 行为分毫不变)
        #   noopen  蓝段内不开新单 (出场/持仓不变)
        #   break   蓝段内只有有效突破才开: 收盘越过近 BLUE_M 根最高/最低 ± BLUE_B x ATR
        #   mid     蓝段内价格在近 BLUE_M 根区间中段 [BLUE_MID_LO, BLUE_MID_HI] 不开 (关键点位)
        #   edge    蓝段内价格贴近近 BLUE_M 根最高/最低 (<= BLUE_X x ATR) 不开 (关键点位)
        BLUE_MODE = os.environ.get("BLUE_MODE", "off")
        BLUE_WER_N = int(os.environ.get("BLUE_WER_N", "8"))
        BLUE_TH = float(os.environ.get("BLUE_TH", "0.50"))
        BLUE_CNT = int(os.environ.get("BLUE_CNT", "5"))
        BLUE_CNTW = int(os.environ.get("BLUE_CNTW", "10"))
        BLUE_LO = os.environ.get("BLUE_LO", "12:00")
        BLUE_HI = os.environ.get("BLUE_HI", "15:00")
        BLUE_M = int(os.environ.get("BLUE_M", "30"))
        BLUE_B = float(os.environ.get("BLUE_B", "0.25"))
        BLUE_X = float(os.environ.get("BLUE_X", "0.25"))
        BLUE_MID_LO = float(os.environ.get("BLUE_MID_LO", "0.35"))
        BLUE_MID_HI = float(os.environ.get("BLUE_MID_HI", "0.65"))
        BLUE_STATE = np.zeros(N, dtype=bool)
        if BLUE_MODE != "off":
            _dcb = np.diff(C, prepend=C[0]); _dcb[0] = 0.0
            _nw = BLUE_WER_N
            _werb = np.full(N, np.nan)
            if N > _nw:
                from numpy.lib.stride_tricks import sliding_window_view as _swvb
                _winb = _swvb(_dcb, _nw)
                _wnumb = 0.98 ** np.arange(_nw - 1, -1, -1, dtype=float)
                _wdenb = 0.96 ** np.arange(_nw - 1, -1, -1, dtype=float)
                _numb = np.abs(_winb @ _wnumb); _denb = np.abs(_winb) @ _wdenb
                _valsb = np.where(_denb > 0, _numb / np.where(_denb > 0, _denb, 1.0), 0.0)
                _werb[_nw:] = _valsb[1:]
            _lowb = (_werb < BLUE_TH)
            _csb = np.cumsum(np.insert(_lowb.astype(float), 0, 0.0))
            for _d, _idxs in day_idx.items():
                _s0 = int(_idxs[0])
                for _i in _idxs:
                    _a = max(_s0, _i - BLUE_CNTW + 1)
                    BLUE_STATE[_i] = bool(_lowb[_i]) and (_csb[_i + 1] - _csb[_a]) >= BLUE_CNT
            _inwin = (HM >= BLUE_LO) & (HM < BLUE_HI)
            # 蓝段延续 (试, 默认关; user 2026-11-28 晚提): 近 BLUE_EXT_W 根 (当日) 里至少
            # BLUE_EXT_K 根是蓝段根, 本根也算蓝段 —— 蓝段结束后再延续一段窗口仍按蓝段
            # 处理 (贴边不开的适用范围随之放宽; 是否算蓝段仍只用过去根, 因果)。
            BLUE_EXT_W = int(os.environ.get("BLUE_EXT_W", "0"))
            BLUE_EXT_K = int(os.environ.get("BLUE_EXT_K", "1"))
            if BLUE_EXT_W > 0:
                _csx = np.cumsum(np.insert(BLUE_STATE.astype(float), 0, 0.0))
                _ext = np.zeros(N, dtype=bool)
                for _d, _idxs in day_idx.items():
                    _s0 = int(_idxs[0])
                    for _i in _idxs:
                        _a = max(_s0, _i - BLUE_EXT_W + 1)
                        _ext[_i] = (_csx[_i + 1] - _csx[_a]) >= BLUE_EXT_K
                BLUE_STATE = _ext
                print("BLUE_EXT_W=%d BLUE_EXT_K=%d ext_frac=%.4f" % (BLUE_EXT_W, BLUE_EXT_K, float(BLUE_STATE[_inwin].mean())))
            BLUE_OK = np.ones(N, dtype=bool)
            if BLUE_MODE == "noopen":
                BLUE_OK = ~BLUE_STATE
            elif BLUE_MODE in ("break", "mid", "edge", "soft"):
                _hiM = np.full(N, np.nan); _loM = np.full(N, np.nan)
                # 跟随速度变体 (试, 默认关=现行; user 2026-11-28 晚问「区域跟得好快」):
                # BLUE_CLOSEBOX=1 时边缘用收盘价的最高/最低定 (影线尖刺不动边缘, 天然
                # 慢跟); BLUE_LAG=k 时窗口整体后移 k 根 (边缘对最近 k 根无反应)。
                BLUE_LAG = int(os.environ.get("BLUE_LAG", "0"))
                BLUE_CLOSEBOX = os.environ.get("BLUE_CLOSEBOX", "0") == "1"
                _HS = C if BLUE_CLOSEBOX else H; _LS = C if BLUE_CLOSEBOX else L
                for _d, _idxs in day_idx.items():
                    _s0 = int(_idxs[0])
                    for _i in _idxs:
                        _b = _i - BLUE_LAG
                        _a = max(_s0, _b - BLUE_M)
                        if _b - _a >= 5:
                            _hiM[_i] = float(np.max(_HS[_a:_b])); _loM[_i] = float(np.min(_LS[_a:_b]))
                # 迟钝区间 (试, 默认 0=现行; user 2026-11-28 晚判: 区间不该被一两根尖刺
                # 抬走): BLUE_TRIM>0 时上沿取窗口内第 (TRIM+1) 高的最高价 (扔掉最大的
                # TRIM 根), 下沿对称 —— 单根尖刺不再重定义边缘 (break/mid 共用此区间)。
                BLUE_TRIM = int(os.environ.get("BLUE_TRIM", "0"))
                if BLUE_TRIM > 0:
                    for _d, _idxs in day_idx.items():
                        _s0 = int(_idxs[0])
                        for _i in _idxs:
                            if np.isnan(_hiM[_i]):
                                continue
                            _a = max(_s0, _i - BLUE_M)
                            _wH = H[_a:_i]; _wL = L[_a:_i]
                            if len(_wH) > BLUE_TRIM + 2:
                                _hiM[_i] = float(np.partition(_wH, len(_wH) - 1 - BLUE_TRIM)[len(_wH) - 1 - BLUE_TRIM])
                                _loM[_i] = float(np.partition(_wL, BLUE_TRIM)[BLUE_TRIM])
                    print("BLUE_TRIM=%d (range edges trimmed)" % BLUE_TRIM)
                # 软边 (试, user 2026-11-28 晚令扫): BLUE_MODE=soft 时把 _hiM/_loM 换成
                # 加权水位 — 窗口内高/低点按越新越重加权 (BLUE_SOFT_LAM 每往前一根的
                # 衰减, 0.92 约等于 8 根减半), 上沿取从顶往下累计权重达 BLUE_SOFT_Q
                # 的水位、下沿对称; 单根尖刺权重不够顶不动边缘。Q=0 时退化为硬 max/min
                # (等价闸)。只算蓝段且窗口内的根 (其余根的 _hiM/_loM 不被 edge 检验读)。
                if BLUE_MODE == "soft":
                    BLUE_SOFT_LAM = float(os.environ.get("BLUE_SOFT_LAM", "0.92"))
                    BLUE_SOFT_Q = float(os.environ.get("BLUE_SOFT_Q", "0.10"))
                    _ns = 0
                    for _d, _idxs in day_idx.items():
                        _s0 = int(_idxs[0])
                        for _i in _idxs:
                            if not (BLUE_STATE[_i] and _inwin[_i]) or np.isnan(_hiM[_i]):
                                continue
                            _a = max(_s0, _i - BLUE_M)
                            _hs = H[_a:_i]; _ls = L[_a:_i]; _m = len(_hs)
                            _w = BLUE_SOFT_LAM ** np.arange(_m - 1, -1, -1, dtype=float)
                            _tw = float(_w.sum())
                            _o = np.argsort(-_hs); _cw = np.cumsum(_w[_o])
                            _hiM[_i] = float(_hs[_o[min(int(np.searchsorted(_cw, BLUE_SOFT_Q * _tw)), _m - 1)]])
                            _o2 = np.argsort(_ls); _cw2 = np.cumsum(_w[_o2])
                            _loM[_i] = float(_ls[_o2[min(int(np.searchsorted(_cw2, BLUE_SOFT_Q * _tw)), _m - 1)]])
                            _ns += 1
                    print("BLUE_SOFT_LAM=%.2f Q=%.2f soft bars=%d" % (BLUE_SOFT_LAM, BLUE_SOFT_Q, _ns))
                if BLUE_MODE == "break":
                    _brk = ((C > _hiM + BLUE_B * atr1m) | (C < _loM - BLUE_B * atr1m))
                    BLUE_OK = (~BLUE_STATE) | _brk
                elif BLUE_MODE == "mid":
                    _posr = (C - _loM) / np.where((_hiM - _loM) > 1e-9, _hiM - _loM, np.nan)
                    BLUE_OK = (~BLUE_STATE) | ~((_posr >= BLUE_MID_LO) & (_posr <= BLUE_MID_HI))
                else:
                    # 贴边 = 离边缘 [-BLUE_BOUT, +BLUE_X] 个 ATR 的带内 (默认 BOUT=999 即
                    # 现行: 穿出边缘多远都算贴边)。BOUT 有限时, 收盘穿出边缘超过 BOUT 个
                    # ATR 算有效突破、不挡 (user 2026-11-28 晚判: 穿出迟钝区间足够远是
                    # 突破不是贴边)。
                    BLUE_BOUT = float(os.environ.get("BLUE_BOUT", "999"))
                    # 区域外扩 (试, 默认 0=现行; user 2026-11-28 晚令测): 边缘先向外垫
                    # BLUE_PAD 个点 + BLUE_PADH x 箱高, 再量贴边距离。注: 按 ATR 垫与
                    # 收窄 BLUE_X 恒等 (带外无限), 故只测点数与箱高比例两种不等价形。
                    BLUE_PAD = float(os.environ.get("BLUE_PAD", "0"))
                    BLUE_PADH = float(os.environ.get("BLUE_PADH", "0"))
                    if BLUE_PAD > 0 or BLUE_PADH > 0:
                        _pad = BLUE_PAD + BLUE_PADH * (_hiM - _loM)
                        _dtop = (_hiM + _pad) - C; _dbot = C - (_loM - _pad)
                        print("BLUE_PAD=%.2f BLUE_PADH=%.2f (region padded outward)" % (BLUE_PAD, BLUE_PADH))
                    else:
                        _dtop = _hiM - C; _dbot = C - _loM
                    _top_hit = ((_dtop <= BLUE_X * atr1m) & (_dtop >= -BLUE_BOUT * atr1m))
                    _bot_hit = ((_dbot <= BLUE_X * atr1m) & (_dbot >= -BLUE_BOUT * atr1m))
                    # 蜡烛体位 (试, 默认 close=现行只看收盘; user 2026-11-28 深夜令):
                    # wick = 上侧拿最高价、下侧拿最低价量 (影线探进禁开区就算贴边);
                    # body = 上侧拿实体上沿 max(开,收)、下侧拿实体下沿 min(开,收);
                    # whole = 上侧拿最低价 (整根都进带里才算)、下侧拿最高价;
                    # straddle = 整根盖住边缘线本身 (最高>=缘且最低<=缘) 才算, 不看带宽;
                    # straddle_or = 现行收盘测试 与 盖住边缘 取并集。体位格不与 PAD 叠加。
                    BLUE_POSTURE = os.environ.get("BLUE_POSTURE", "close")
                    if BLUE_POSTURE == "wick":
                        _top_hit = (((_hiM - H) <= BLUE_X * atr1m) & ((_hiM - H) >= -BLUE_BOUT * atr1m))
                        _bot_hit = (((L - _loM) <= BLUE_X * atr1m) & ((L - _loM) >= -BLUE_BOUT * atr1m))
                    elif BLUE_POSTURE == "body":
                        _top_hit = (((_hiM - np.maximum(O, C)) <= BLUE_X * atr1m) & ((_hiM - np.maximum(O, C)) >= -BLUE_BOUT * atr1m))
                        _bot_hit = (((np.minimum(O, C) - _loM) <= BLUE_X * atr1m) & ((np.minimum(O, C) - _loM) >= -BLUE_BOUT * atr1m))
                    elif BLUE_POSTURE == "whole":
                        _top_hit = (((_hiM - L) <= BLUE_X * atr1m) & ((_hiM - L) >= -BLUE_BOUT * atr1m))
                        _bot_hit = (((H - _loM) <= BLUE_X * atr1m) & ((H - _loM) >= -BLUE_BOUT * atr1m))
                    elif BLUE_POSTURE in ("straddle", "straddle_or"):
                        _s_top = (H >= _hiM) & (L <= _hiM); _s_bot = (H >= _loM) & (L <= _loM)
                        if BLUE_POSTURE == "straddle":
                            _top_hit, _bot_hit = _s_top, _s_bot
                        else:
                            _top_hit = _top_hit | _s_top; _bot_hit = _bot_hit | _s_bot
                    if BLUE_POSTURE != "close":
                        print("BLUE_POSTURE=%s (candle posture test)" % BLUE_POSTURE)
                    # 单边分解 (试, 默认 both=现行): 只挡上缘 / 只挡下缘, 看哪边在干活
                    BLUE_EDGE_SIDE = os.environ.get("BLUE_EDGE_SIDE", "both")
                    if BLUE_EDGE_SIDE == "top":
                        _nearedge = _top_hit
                    elif BLUE_EDGE_SIDE == "bottom":
                        _nearedge = _bot_hit
                    else:
                        _nearedge = (_top_hit | _bot_hit)
                    # 箱高门 (试, 默认 0=关): 箱子太高 (hi-lo > BLUE_MAXH 个 ATR) 时不算
                    # 横盘、不挡 — 贴边只在扁箱子里有意义这一假设的检验
                    BLUE_MAXH = float(os.environ.get("BLUE_MAXH", "0"))
                    if BLUE_MAXH > 0:
                        _nearedge = _nearedge & ((_hiM - _loM) <= BLUE_MAXH * atr1m)
                        print("BLUE_MAXH=%.1f (tall-box carve-out on)" % BLUE_MAXH)
                    BLUE_OK = (~BLUE_STATE) | ~_nearedge
                    if BLUE_BOUT < 900:
                        print("BLUE_BOUT=%.2f (breakout carve-out on)" % BLUE_BOUT)
                BLUE_OK = np.where(np.isnan(_hiM), True, BLUE_OK)
            BLUE_OK = BLUE_OK | ~_inwin
            MID_ON_NB = MID_ON
            CTR_MID_ALL_NB = CTR_MID_ALL
            CTR_MID_F_NB = CTR_MID_F
            _BLK_ON = True
            _scope = os.environ.get("BLUE_SCOPE", "both")   # both/std/ctr: 折叠哪条午间门
            if _scope in ("both", "std"):
                MID_ON = MID_ON & BLUE_OK
            if MID_CTR is not None and _scope in ("both", "ctr"):
                MID_CTR = MID_CTR & BLUE_OK
                CTR_MID_ALL = MID_CTR if MID_CTR is not None else (np.ones(N, dtype=bool) if _GX_ALL else MID_ON)
                CTR_MID_F = MID_CTR if MID_CTR is not None else (np.ones(N, dtype=bool) if _GX_F else MID_ON)
            print("BLUE_MODE=%s werN=%d th=%.2f cnt=%d/%d win=%s-%s blue_frac=%.4f blocked_frac=%.4f" % (
                BLUE_MODE, BLUE_WER_N, BLUE_TH, BLUE_CNT, BLUE_CNTW, BLUE_LO, BLUE_HI,
                float(BLUE_STATE[_inwin].mean()), float((~BLUE_OK[_inwin]).mean())))

        # ---- 逆势 slope10 门 (试, 默认关; user 2026-11-24 晚令测, 斜率用回归版): 逆势四路
        # 开仓根逐根判——过去 10 根收盘的线性回归斜率 (点/根) x 10 (窗口拟合位移)
        # >= CTR_S10_T x atr1m 才开 (非检查点锁、全时段; 与午间 CTR 门叠加)。
        # env CTR_S10_T=-1 关 (默认); 扫阈值定剂量。
        CTR_S10_T = float(os.environ.get("CTR_S10_T", "-1"))
        CTR_S10 = np.ones(N, dtype=bool)
        if CTR_S10_T >= 0:
            _W = 10
            _k = np.arange(_W, dtype=float)
            _den = float(((_k - _k.mean()) ** 2).sum())          # 82.5
            _wts = (_k - _k.mean()) / _den                        # 回归斜率权重
            _num = np.convolve(Ct, _wts[::-1], mode="valid")      # _num[i-9] = slope(i-9..i)
            _slp = np.full(N, np.nan)
            _slp[_W - 1:] = _num
            for _i in range(N):
                CTR_S10[_i] = (_i - _W + 1 >= 0) and DSTR[_i - _W + 1] == DSTR[_i] \
                    and abs(_slp[_i]) * _W >= CTR_S10_T * atr1m[_i]
            print("CTR_S10_T=%.2f blocked_frac=%.4f" % (CTR_S10_T, float((~CTR_S10).mean())))

        # ---- 单日诊断转储 (SIM_DEBUG_DAY=YYYY-MM-DD 时把该日逐 bar 关键量写 JSON, 不改行为) ----
        _DBG_DAY = os.environ.get("SIM_DEBUG_DAY", "")
        if _DBG_DAY:
            _rows = []
            for _i in range(N):
                if DSTR[_i] == _DBG_DAY:
                    _rows.append({"hm": HM[_i], "c": round(float(C[_i]), 2),
                                  "hist": round(float(hist[_i]), 2), "qcol": int(qcol[_i]),
                                  "bg": int(bg[_i]), "bg_r": int(bg_r[_i]),
                                  "mid_on": bool(MID_ON[_i]),
                                  "atr": round(float(atr1m[_i]), 3),
                                  "slp30": round(abs(float(Ct[_i] - Ct[_i - _SLP_N])), 2) if _i - _SLP_N >= 0 else None})
            json.dump(_rows, open(os.path.expanduser("~/workspace/research/ssl_hama_qqe_20261122/debug_day_%s.json" % _DBG_DAY), "w"))
            print("SIM_DEBUG_DAY dumped", _DBG_DAY, len(_rows), "bars")

        # ---- 午间柱长门 (试, 默认关; user 2026-11-23 提: 斜率门的替代候选) ----
        # 午间窗 (12:00 <= hm < 14:30, 与斜率门作用窗一致) 内开仓要求决策根 |hist| >= MID_HIST_T。
        # MID_HIST_ROUTES=ALL 管全部进场路 (STD/REV/REVF/HB); =STD 只管跟随路。
        # MID_HIST_T=0 (默认) 时 _mid_hist_ok 恒真, 行为与现行分毫不变。
        # 被挡计数口径: 其余进场条件全齐 (含 MID_ON) 仅因柱长门未过 -> MID_BLOCKED[路] += 1;
        # 挡下时各路状态处理与斜率门挡下时一致 (REV pend 不消耗、REVF 转登记、HB_CONF pend 照旧落空)。
        MID_HIST_T = float(os.environ.get("MID_HIST_T", "0"))
        MID_HIST_ROUTES = os.environ.get("MID_HIST_ROUTES", "ALL")
        MID_BLOCKED = {"STD": 0, "REV": 0, "REVF": 0, "HB": 0}
        def _mid_hist_ok(gi, route):
            if MID_HIST_T <= 0:
                return True
            if MID_HIST_ROUTES != "ALL" and route != MID_HIST_ROUTES:
                return True
            if not ("12:00" <= HM[gi] < "14:30"):
                return True
            return abs(hist[gi]) >= MID_HIST_T

        BLOCKED_FIRST = 0
        SP_REG = 0           # SP 触发计数 (now=即平根数 / conf=登记根数)
        SP_CAN = 0           # SP conf 模式登记后被反长作废的次数
        DEC_CAN = 0          # 仪表化: dec_pend 被同号反长超触发根作废的次数 (基线人口; GRACE_ON 时同点=进宽限次数)
        HBQ_FIRE = 0         # 仪表化: 回补速败 HBQ 触发次数
        FWX_FIRE = 0         # 仪表化: 早盘快出 FWX 触发次数
        FWX2_FIRE = 0        # 仪表化: FWX2 (进场后窗口版) 触发次数
        FWX2_RE_OPEN = 0     # 仪表化: FWX2 砍后递增重开次数
        FW5_BLOCK = 0        # 仪表化: FW5 把 _first 作废 (同波再进改走 W5) 的次数
        GRACE_FIRE = 0       # 宽限期内递减触发 DECAY 平的次数
        LEASH_OPEN = 0       # 锁窗内放行并打标记的 STD 跟随单数 (LEASH_ON 时)
        LEASH_REG = 0        # 短绳 pend 登记次数 (LEASH_MODE=conf)
        LEASH_CAN = 0        # 短绳 pend 等待中被反长作废的次数
        WM_BLOCK = 0         # WM_FLIP 挡下的同波 FLIP 信号根数 (根次, 非笔数)
        WM_FIRE_NEW = 0      # WM_FLIP 放行的真新波 FLIP 信号根数 (=平仓笔数)
        GRACE_EXP = 0        # 宽限期满无递减、真正作废的次数
        BLOCKED_PR = 0       # FIRST_PR 挡掉的段首单根数 (门生效且终局未进场)
        WAIVED_PR = 0        # FIRST_PR_WAIVE 豁免放行的根数 (被峰值比挡且当根严格递增)
        EDGE_GREY_N = 0      # 仪表化: 上一根同号小灰柱断段、经 edge 段首单进场的 STD 单数
        EDGE_GREY_SUM = 0.0  # 同上人群的 Σr
        EDGE_GREY_NOINCR_N = 0      # 同上且当根 incr 再进路也不成立 (edge 是唯一进场路)
        EDGE_GREY_NOINCR_SUM = 0.0
        WILT_BLOCKED = 0     # WILT 门挡下的开仓次数 (WILT_ON 时)
        CTR_OPEN = 0         # 逆势单开仓笔数 (CTR_ON 时)
        CTR_CONV = 0         # 逆势单身份转换次数 (CTR_ON 时)
        CTR_HBC_REG = 0      # 逆势单 HB 确认登记次数 (CTR_HB_CONF 时)
        CTR_WM_BLOCK = 0     # 逆势单 FLIP 被同波门挡下的根数 (WM_FLIP 同规)
        CTR_DIE_FIRE = 0     # 波死亡门绕同波门 FLIP 平的笔数 (CTR_DIE_K>0 时)
        BGFRZ_BLOCK = 0      # BGFRZ 试: 冻结期内被挡的 STD 决策根数
        BK_WAIT_N = 0        # 大K等反弹: 进入等待的次数
        BK_TP_N = 0          # 大K止盈: 触发记时的次数
        BK_NF_BLOCK = 0      # 大K不跟随: 被挡的跟随开仓根数
        CTR_PKB_BLOCK = 0    # CTR_PKB 试: 峰灰被挡的逆势衰减翻仓开仓数 (D 确认 + 同根翻)
        GAPF_BLOCK = 0       # GAPF 试: 跳空日等 W 根被挡的 STD 决策根数
        CTR_STALL_N_FIRED = 0  # CTR_STALL 试: 停滞平仓笔数
        CTR_FASTX_FIRED = 0  # CTR_FASTX 试: 快速回补触发笔数
        CTR_FASTF_OPEN = 0  # CTR_FASTF 试: 快速跟随开仓笔数
        SF_OPEN = 0; SF_STD = 0; SF_CTR = 0  # 强跟随移植支开仓计数 (总 / 顺势身份 / 逆势身份)
        XW_OPEN = 0         # XW 试: 续波跟随开仓笔数 (含翻仓开)
        XW_FLIP_OPEN = 0    # XW 试: 其中平掉反向仓翻进来的笔数
        NWG_FIRE_CTR = 0     # NWG 试: 逆势单大反向柱绕过同波门平仓笔数
        NWG_FIRE_REV = 0     # NWG 试: 衰减单大反向柱绕过同波门平仓笔数
        CTR_LEN_BLOCK = {"F": 0, "D": 0, "DF": 0}  # 长度门挡下计数 (按路)
        CTR_FLIP_OPEN = 0    # 衰减平仓同根翻逆势的开仓笔数 (CTR_FLIP_ON 时)
        CTR_REOPEN_BAR = 0   # 扩口子放行的平仓根数 (CTR_REOPEN 时)
        CTR_REOPEN_OPEN = 0  # 放行根上逆势路实际开出的笔数 (CTR_REOPEN 时)
        CTR_REOPEN_ALL_BAR = 0  # 全放行的逆势单平仓根数 (CTR_REOPEN_ALL 时)
        CTR_REOPEN_STD_BAR = 0  # 只放行顺势三路的逆势单平仓根数 (CTR_REOPEN_STD 时)
        EXIT_REOPEN_ALL_BAR = 0  # 全放行的任意平仓根数 (EXIT_REOPEN_ALL 时)
        CTR_OW_N = 0         # 顺势信号覆盖逆势单的翻仓次数 (CTR_OW 时)
        CTR_OW_SUM = 0.0     # 被覆盖平掉的逆势单 r 合计 (CTR_OW 时)
        FW_BLOCK = 0         # 逆势跟随递进门挡下次数 (FW_ON 时)
        _FW_ANCHOR = {}      # 递进门锚: WAVE_ID -> 同波最近一次 CTR F 开仓触发根 |hist| (全程一本账, 与 WAVE_ID 同口径)
        CTR_HBC_FIRE = 0     # 逆势单 HB 确认后平仓次数
        CTR_HBC_CAN = 0      # 逆势单 HB 登记后次根未确认作废次数
        WILT_EVENTS = []     # WILT 挡下事件明细 (date/确认根/方向/基准等), 供直接效应匹配基线单

        def _ctr_len_ok(gi):
            """逆势单触发根长度门: 灰柱 (qcol==0) 看 CTR_MIN_G、真色柱看 CTR_MIN_T;
            对应门为 0 时该类恒过。"""
            if qcol[gi] == 0:
                return abs(hist[gi]) >= CTR_MIN_G
            return abs(hist[gi]) >= CTR_MIN_T

        def _fw_ok(gi):
            """逆势跟随递进门: FW 关时恒过; 同波无 F 开仓锚时恒过; 有锚时触发根
            |hist| 须严格大于锚 (同波上一个 F 开仓触发根 |hist|)。"""
            if not FW_ON:
                return True
            _a = _FW_ANCHOR.get(int(WAVE_ID[gi]))
            return _a is None or abs(hist[gi]) > _a

        def _wilt_check(gi, ed, i0):
            """确认根 gi、进场方向 ed 的「新波已蔫」判定。返回 (是否挡下, 基准, 前两根同侧|hist|列表)。
            hist[gi] 未过零到新波一侧 (hist*ed<=0) -> 不查; gi 前同侧连续段 (hist*ed>0, 当日内)
            紧邻不足 2 根 -> 不查; 否则 |hist[gi]| <= max(前两根) x WILT_R -> 挡。"""
            hv = hist[gi]
            if hv * ed <= 0:
                return False, 0.0, []
            prev = []
            j = gi - 1
            while j >= i0 and hist[j] * ed > 0 and len(prev) < 2:
                prev.append(abs(float(hist[j])))
                j -= 1
            if len(prev) < 2:
                return False, 0.0, prev
            base = max(prev)
            return abs(float(hv)) <= base * WILT_R, base, prev

        for d in DAYS:
            ii = day_idx[d]
            i0, i1 = ii[0], ii[-1]
            trades = []
            edge_grey_trigs = set()
            edge_grey_trigs_noincr = set()
            pos = None        # dict(dir, eb(exec), ep, stop, trig)
            prev_conj = False
            dec_pend = None
            fwx2_watch = None  # FWX2 砍后重开监视: (方向, 波 id), 当日有效
            dec_grace = None  # 取消宽限状态: [登记根 |hist|, 剩余宽限根数] (GRACE_ON 时用)
            sp_pend = None    # SP conf 模式登记: (触发根, 触发根 |hist|)
            leash_pend = None # LEASH conf 模式短绳登记: (挂绳根, 挂绳根 |hist|)
            ctr_pend = None   # 逆势路衰减翻仓待确认: (登记根, 登记根 |hist|, 衰减波方向), 与 rev_pend 同款状态机
            ctr_xpend = None  # 逆势单特殊退场待确认 (CTR_EXIT=confirm): (触发根, 触发根 |hist|)
            ctr_hbpend = None # 逆势单 HB 回补平待确认 (CTR_HB_CONF): (触发根, 触发根 |hist|), 只等一根
            last_bg_gi = -10 ** 9  # BGFRZ: 本日最近一次 BG 平仓的决策根 (全局帧索引)
            bk_big_gi = -10 ** 9   # 大K不跟随: 本日最近一根大K (实体 >= BK_NFK x ATR) 的全局帧索引
            rev_pend = None   # (触发根, |hist|, 衰减波方向, QQE已确认) 反转进场待双确认
            hb_arm = {1: None, -1: None}   # HB_OPEN: 各方向已登记的回补 marker (None=未登记)
            hb_next = {1: False, -1: False}  # HB_OPEN: 上一根有衰减登记 -> 本根落 marker
            hb_peak = {1: None, -1: None}   # HB_MIN_K: 与 marker 同落的登记波峰值 (整波强度)
            hb_peak_next = {1: None, -1: None}  # HB_MIN_K: 衰减登记根先记下峰值, 次根随 marker 一起落
            hb_wlen = {1: None, -1: None}   # HB_WFLOOR: 与 marker 同落的登记波持续根数 (波龄)
            hb_wlen_next = {1: None, -1: None}  # HB_WFLOOR: 衰减登记根先记下波龄, 次根随 marker 一起落
            _wf = tuple(float(x) for x in HB_WFLOOR.split(",")) if HB_WFLOOR else None
            def _hb_floor(_s):
                if _wf is not None and hb_wlen[_s]:
                    if hb_wlen[_s] <= HB_WBAND[0]:
                        return _wf[0]
                    if hb_wlen[_s] <= HB_WBAND[1]:
                        return _wf[1]
                    return _wf[2]
                if HB_MIN_K > 0 and hb_peak[_s]:
                    return HB_MIN * (hb_peak[_s] / HB_MIN) ** HB_MIN_K
                return HB_MIN
            def _hb_entry_ok(gi, _s):
                if not _hb_trigger(gi, _s, hb_arm[_s], HB_ENTRY_MULT):
                    return False
                if HB_AVG2_K > 0:
                    if gi - 2 < i0:
                        return False
                    if abs(hist[gi]) < HB_AVG2_K * (abs(hist[gi - 1]) + abs(hist[gi - 2])) / 2.0:
                        return False
                return True
            hb_pend = None   # HB_CONF: (方向, 触发根, 触发根|hist|) 挂一根待次根递增确认
            hb_fpend = None  # HB_FLIP=3: (方向, 触发根, 触发根|hist|) 先平反向单后挂一根待递增确认
            for gi in range(i0, i1 + 1):
                hm = HM[gi]
                # 大K不跟随登记: 开盘 10 根后, 实体 >= BK_NFK x ATR 的根 (双向) 记为最近大K
                if BK_NFK > 0 and (gi - i0) >= 10 and atr_bk[gi] > 0 and abs(C[gi] - O[gi]) >= BK_NFK * atr_bk[gi]:
                    bk_big_gi = gi
                _fw_block = False
                _gt_block = False
                _pr_block = False
                _exit_ctr_bar = False  # 本根是扩口子放行的逆势单平仓根 (CTR_REOPEN 时)
                _exit_no_ctr = False   # 本根是只放行顺势三路的逆势单平仓根 (CTR_REOPEN_STD 时): CTR 块跳过
                grace_hit = False
                # 汇合集: 全背景同向且 QQE 同色 (无等待期, user 2026-11-22 裁)
                _bge = bg_e[gi] if BG3_SOFT else bg[gi]   # 进场侧背景 (HAMA3 黄色不卡时用 bg_e)
                conj = _bge != 0 and ecol[gi] == _bge
                # 免费首次进场 (edge) 只认严格背景凑齐 (三件全同色); 仅靠 HAMA3 黄放行的时刻
                # 必须走跟随路过 W5 (user 2026-11-22 纠正: 其他条件还是要满足)
                conj_s = bg[gi] != 0 and ecol[gi] == bg[gi]
                if EDGE_KEEP:
                    # 上一根汇合状态改软颜色判: 同号灰柱 (不论大小) 不打断汇合段;
                    # 当根 conj_s 仍用严格 ecol (灰柱本身永不开仓), 09:35 特例/BG/REV 不受影响
                    _prev_soft = gi > i0 and bg[gi - 1] != 0 and soft[gi - 1] == bg[gi - 1]
                    edge = conj_s and not _prev_soft
                else:
                    edge = conj_s and not prev_conj
                prev_conj = conj_s
                if HB_OPEN:
                    # 回补全局登记 (与持仓无关的波状态): 方向 s 的波出现衰减登记
                    # (dec_up/dec_dn, 峰>=12, 与 REV/dec_pend 登记门槛同档) -> 次根落 marker
                    # = 次根 |hist| (对应 REV 立即进场 eb=trig+1 时 marker=|hist[eb]| 的口径);
                    # 新登记覆盖旧登记 (与 REV pend 同规); 登记按日重置。
                    for _s, _decd in ((1, dec_up), (-1, dec_dn)):
                        if hb_next[_s]:
                            hb_arm[_s] = abs(hist[gi])
                            hb_peak[_s] = hb_peak_next[_s]
                            hb_wlen[_s] = hb_wlen_next[_s]
                            hb_next[_s] = False
                        if _decd.get(gi) is not None and _decd[gi] >= DEC_PEAK_MIN:
                            hb_next[_s] = True
                            hb_peak_next[_s] = _decd[gi]
                            hb_wlen_next[_s] = gi - WSTART[gi] + 1
                # ---- 持仓管理 ----
                if pos is not None:
                    dr = pos["dir"]
                    exited = False
                    _dp_t0 = dec_pend[0] if dec_pend is not None else None  # 本根开始时 dec_pend 登记根 (同根翻 D 支取 src_wave 用)
                    _pos_src = pos.get("src")
                    # 止损 (盘中)
                    if dr == 1 and L[gi] <= pos["stop"]:
                        xp, rsn, xb = pos["stop"], "SL", gi
                        trades.append({**pos, "xb": xb, "xp": xp, "rsn": rsn, "r": roi(dr, pos["ep"], xp)})
                        pos = None; exited = True
                    elif dr == -1 and H[gi] >= pos["stop"]:
                        xp, rsn, xb = pos["stop"], "SL", gi
                        trades.append({**pos, "xb": xb, "xp": xp, "rsn": rsn, "r": roi(dr, pos["ep"], xp)})
                        pos = None; exited = True
                    if pos is not None:
                        # 收盘类退出 -> 次根开盘
                        rsn = None
                        sdc_kind = None
                        # 大K三件套 (试): 等反弹 + 大K止盈, 盘中 SL 之后、其余收盘类出场之前 (最高优先)。
                        # 等待期 rsn=BKHOLD 压住整条出场链与各 pend 登记; 执行块对 BKHOLD 跳过不平仓。
                        if (BK_K > 0 or BK_TPK > 0) and hm != "15:55":
                            if pos.get("bkw") is not None:
                                _b0, _bbody, _bclose, _bw, _br = pos["bkw"]
                                if (C[gi] - _bclose) * dr >= _br * _bbody:
                                    rsn = "BKWR"   # 弹回达标: 平
                                elif gi - _b0 >= _bw:
                                    rsn = "BKWX"   # 等满未达标: 平
                                else:
                                    rsn = "BKHOLD"  # 继续等
                            elif BK_K > 0 and (gi - i0) >= 10 and atr_bk[gi] > 0 and (
                                    ((C[gi] - O[gi]) * dr < 0 and (H[gi] - L[gi]) >= BK_K * atr_bk[gi]) if BK_RANGE > 0
                                    else (C[gi] - O[gi]) * dr <= -BK_K * atr_bk[gi]) and (
                                    BK_MINB <= 0 or (gi - i0) >= BK_MINB_T
                                    or ((H[gi] - L[gi]) if BK_RANGE > 0 else abs(C[gi] - O[gi])) >= BK_MINB):
                                _bb = (H[gi] - L[gi]) if BK_RANGE > 0 else abs(C[gi] - O[gi])
                                _m = _bb / atr_bk[gi]
                                _bw, _br = BK_W, BK_R
                                if BK_K3 > 0 and _m >= BK_K3:
                                    _bw = BK_W3 if BK_W3 > 0 else BK_W
                                    _br = BK_R3 if BK_R3 >= 0 else BK_R
                                elif BK_K2 > 0 and _m >= BK_K2:
                                    _bw = BK_W2 if BK_W2 > 0 else BK_W
                                    _br = BK_R2 if BK_R2 >= 0 else BK_R
                                pos["bkw"] = (gi, _bb, float(C[gi]), _bw, _br)
                                rsn = "BKHOLD"
                                BK_WAIT_N += 1
                                if BK_LOG:
                                    with open(BK_LOG, "a") as _lf:
                                        _lf.write("%.3f\n" % _m)
                            if rsn is None and BK_TPK > 0:
                                if pos.get("bktp") is not None and gi >= pos["bktp"]:
                                    rsn = "BKTP"
                                elif pos.get("bktp") is None and (gi - i0) >= 10 and atr_bk[gi] > 0 and (C[gi] - O[gi]) * dr >= BK_TPK * atr_bk[gi]:
                                    pos["bktp"] = gi + BK_TP_M
                                    BK_TP_N += 1
                        if pos.get("ctr"):
                            # 逆势单特殊退场 (user 2026-11-24): 只吃本支 —— 特殊衰减 exit
                            # (自己波同向柱变短到 <=前根 90%; confirm 按 dec_pend 同款确认规则
                            # 等确认、direct 触发根即定) + 波浪管理 HB 回补平 + 新波反向
                            # |hist|>3 平 + EOD。DECAY/D4/BG/转色 FLIP 不管逆势单 (下方各支
                            # 已加 not ctr 守卫); 止损 SL 在本支之前、与全策略同款。
                            if CTR_DIE_K > 0 and gi > pos["eb"]:
                                # 波死亡门驻留计数: 持仓根 |hist|<=Z 连数, 达 K 根 latch 波死
                                if abs(hist[gi]) <= CTR_DIE_Z:
                                    pos["dwell"] = pos.get("dwell", 0) + 1
                                    if pos["dwell"] >= CTR_DIE_K:
                                        pos["wdead"] = 1
                                else:
                                    pos["dwell"] = 0
                            if CTR_STALL_N > 0 and pos.get("stall_ref") and gi > pos["trig"]:
                                # 衰减停滞平 (CTR_STALL 试): 对面波连续 N 根 |hist| >= 登记/触发根 x R -> 只平
                                if hist[gi] * pos["stall_wv"] > 0 and abs(hist[gi]) >= CTR_STALL_R * pos["stall_ref"]:
                                    pos["stall_cnt"] = pos.get("stall_cnt", 0) + 1
                                else:
                                    pos["stall_cnt"] = 0
                                if pos["stall_cnt"] >= CTR_STALL_N:
                                    rsn = "STALL"
                                    CTR_STALL_N_FIRED += 1
                            if rsn is None and ctr_xpend is not None:
                                _th = ctr_xpend[1]
                                _hv = hist[gi]
                                if _hv * dr < 0 or abs(_hv) <= CTRX_CR * _th:
                                    rsn = "CTRX"
                                    ctr_xpend = None
                                elif _hv * dr > 0 and abs(_hv) > _th:
                                    ctr_xpend = None  # 等待中反长超触发根 -> 作废 (与 dec_pend 同规)
                            if rsn is None and ctr_hbpend is not None:
                                # HB 回补平确认 (CTR_HB_CONF): 只等一根, 看次根是不是真的
                                # unfavor (对持仓不利), 口径由 CTR_HBC_MODE 定 (见 env 注释)
                                _hth = ctr_hbpend[1]
                                if CTR_HBC_MODE == "adv3":
                                    _hcf = hist[gi] * dr < 0 and abs(hist[gi]) > 3
                                elif CTR_HBC_MODE == "adv09":
                                    _hcf = hist[gi] * dr < 0 and abs(hist[gi]) >= 0.9 * _hth
                                elif CTR_HBC_MODE == "adv100":
                                    _hcf = hist[gi] * dr < 0 and abs(hist[gi]) >= _hth
                                else:
                                    _hcf = _hb_true_w(gi, -dr)
                                if _hcf:
                                    rsn = "HB"
                                    CTR_HBC_FIRE += 1
                                else:
                                    CTR_HBC_CAN += 1
                                ctr_hbpend = None
                            if rsn is None and _hb_trigger(gi, -dr, pos.get("marker", 0.0), HB_EXIT_MULT, gmin=HB_EXIT_GRAY):
                                if CTR_HB_CONF:
                                    if ctr_hbpend is None:
                                        ctr_hbpend = (gi, abs(hist[gi]))
                                        CTR_HBC_REG += 1
                                else:
                                    rsn = "HB"
                            if rsn is None and CTR_FASTX_R > 0 and gi - 2 >= i0 \
                                    and hist[gi] * dr < 0 and hist[gi - 1] * dr < 0 and hist[gi - 2] * dr < 0 \
                                    and abs(hist[gi]) > abs(hist[gi - 1]) > abs(hist[gi - 2]) \
                                    and abs(hist[gi]) >= CTR_FASTX_R * max(abs(hist[gi - 2]), CTR_FASTX_CLAMP):
                                rsn = "FASTX"  # 快速回补 (CTR_FASTX 试): 不利向三连严格递增 + 第三根达 clamp 后倍数 -> 只平不开
                                CTR_FASTX_FIRED += 1
                            if rsn is None and ctr_hbpend is None and hist[gi] * dr < 0 and abs(hist[gi]) > 3:
                                _same_w = (WAVE_ID2[gi] == pos.get("src_wave2", -2)) if CTR_BRK3 else (WAVE_ID[gi] == pos.get("src_wave", -1))
                                if NWG_T > 0 and abs(hist[gi]) >= NWG_T:
                                    rsn = "FLIP"
                                    NWG_FIRE_CTR += 1  # 大反向柱绕过同波门 (NWG 试)
                                elif WM_FLIP and _same_w and CTR_DIE_K > 0 and pos.get("wdead") and abs(hist[gi]) >= CTR_DIE_T:
                                    rsn = "FLIP"  # 波死亡门: 来源波已贴零驻留判死, 同波内重新长成的不利柱认新波 (只平不开, 与 FLIP 同口径)
                                    CTR_DIE_FIRE += 1
                                elif WM_FLIP and _same_w:
                                    CTR_WM_BLOCK += 1  # 与开仓同一根波 (fav 波账): 不认「新波反向」 (与 REV 的 WM_FLIP 同规; user 2026-11-24 截图指出逆势单漏了这道门)
                                else:
                                    rsn = "FLIP"  # CTR_HB_CONF 登记根不让 FLIP 抢 (触发根的反向>3 柱就是回补柱本身); 确认/作废自次根起恢复
                            if rsn is None and CTR_ADV3_ON and gi - 2 >= i0 \
                                    and hist[gi] * dr < 0 and hist[gi - 1] * dr < 0 and hist[gi - 2] * dr < 0 \
                                    and abs(hist[gi]) > abs(hist[gi - 1]) > abs(hist[gi - 2]) \
                                    and abs(hist[gi]) >= abs(hist[gi - 2]) * (1.0 + CTR_ADV3_G):
                                rsn = "ADV3"  # 逆势单专属: 不利波 3 根连递增 (幅度 >= G) -> 只平不开
                            if rsn is None and hm == "15:55":
                                rsn = "EOD"
                            if rsn is None and ctr_xpend is None and gi - 1 >= i0 \
                                    and hist[gi] * dr > 0 and hist[gi - 1] * dr > 0 \
                                    and abs(hist[gi]) <= CTRX_TR * abs(hist[gi - 1]):
                                if CTR_EXIT == "direct" or (CTR_GLK_FASTX and pos.get("glk")):
                                    rsn = "CTRX"
                                else:
                                    ctr_xpend = (gi, abs(hist[gi]))
                        # 早盘快出 FWX (试, user 2026-11-26): 开盘窗口内 (gi-i0 < FWX_W) 自己波
                        # 连续严格递减 >= FWX_S 步、且当根缩到递减段首根 x FWX_R -> 只平不翻,
                        # 不看衰减触发线 (开盘波峰被跳空灌高时触发线够不着, 形态本身就是信号);
                        # 逆势单不走本路 (自有 CTRX/HB/FLIP 栈)
                        if rsn is None and FWX_W > 0 and not pos.get("ctr") and (gi - i0) < FWX_W:
                            _s = 0
                            _j = gi
                            while _j > i0 and hist[_j] * dr > 0 and hist[_j - 1] * dr > 0 \
                                    and abs(hist[_j]) < abs(hist[_j - 1]):
                                _s += 1
                                _j -= 1
                            _pk = 0.0
                            _pki = i0
                            for _k in range(i0, gi + 1):
                                if hist[_k] * dr > 0 and abs(hist[_k]) > _pk:
                                    _pk = abs(hist[_k])
                                    _pki = _k
                            _h0x = FWX_H0R if dr < 0 else FWX_H0B
                            _rx = FWX_RR if dr < 0 else FWX_RB
                            _ref = _pk if FWX_RBASE == 1 else abs(hist[gi - _s])
                            if _s >= FWX_S and _pk >= FWX_P and abs(hist[gi]) <= _rx * _ref \
                                    and (_h0x <= 0 or hist[i0] * dr > _h0x):
                                rsn = "FWX"
                                FWX_FIRE += 1
                                # 仪表化 (只读): 触发根特征存进 pos 随单落盘, 供砍对/砍错人群分离分析
                                pos["fx_h0"] = float(abs(hist[i0]))       # 当日第一根 |hist|
                                pos["fx_pk"] = float(_pk)                # 触发时已见峰值
                                pos["fx_pkbar"] = int(_pki - i0)         # 峰值根距开盘根数
                                pos["fx_hgi"] = float(abs(hist[gi]))     # 触发根 |hist|
                                pos["fx_htrig"] = float(abs(hist[pos["trig"]]))  # 进场触发根 |hist|
                        # FWX2 (试, user 2026-11-26 改版): 只管进场后 FWX2_W 根内 (不限开盘窗);
                        # 峰 = 进场触发根以来自己波已见峰 (因果) >= FWX_P; 连缩 >= FWX_S 步
                        # (缩序列不越过进场执行根往前数) 且当根 <= 段首 x FWX_R -> 只平不翻。
                        if rsn is None and FWX2_W > 0 and not pos.get("ctr") and (gi - pos["eb"]) < FWX2_W:
                            _s = 0
                            _j = gi
                            while _j > pos["eb"] and hist[_j] * dr > 0 and hist[_j - 1] * dr > 0 \
                                    and abs(hist[_j]) < abs(hist[_j - 1]):
                                _s += 1
                                _j -= 1
                            _pk = 0.0
                            for _k in range(pos["trig"], gi + 1):
                                if hist[_k] * dr > 0 and abs(hist[_k]) > _pk:
                                    _pk = abs(hist[_k])
                            if _s >= FWX_S and _pk >= FWX_P and abs(hist[gi]) <= FWX_R * abs(hist[gi - _s]):
                                rsn = "FWX2"
                                FWX2_FIRE += 1
                                pos["fx2_pk"] = float(_pk)
                        # 回补速败 (HBQ 试, user 2026-11-26): 只管 HB 回补单 — 进场后头
                        # HBQ_D 根内, 自己波连缩 HBQ_N 步 (每步 <= 前根 x HBQ_R, 缩步不越过
                        # 进场触发根) -> 判回补失败: MODE=1 只平 (rsn=HBQ 走统一执行),
                        # MODE=2 平+反向开 (翻仓在下方 exited 段执行, src=HBQ)。
                        if rsn is None and HBQ_MODE > 0 and not pos.get("ctr") and _pos_src == "HB" \
                                and (gi - pos["eb"]) <= HBQ_D:
                            _run = 0
                            _j = gi
                            while _j > pos["trig"] and hist[_j] * dr > 0 and hist[_j - 1] * dr > 0 \
                                    and abs(hist[_j]) <= HBQ_R * abs(hist[_j - 1]):
                                _run += 1
                                _j -= 1
                            if _run >= HBQ_N:
                                rsn = "HBQ"
                                HBQ_FIRE += 1
                        # 衰减出场 (user 定版衰减函数, 只出场不翻仓): 次根确认
                        if dec_pend is not None:
                            _th = dec_pend[1]
                            _hv = hist[gi]
                            # 确认根 (user 2026-11-22): 反号过零直接确认; 同号须比触发根再衰减>=10%
                            # 不确认不清零 -> 继续等下一根 (user 2026-11-22)
                            if _hv * dr < 0 or abs(_hv) <= DEC_CONF * _th:
                                rsn = "DECAY"
                                dec_pend = None
                            elif _hv * dr > 0 and abs(_hv) > _th:
                                dec_pend = None  # 等待中变长超过触发根 -> 作废不再等 (user 2026-11-22)
                                DEC_CAN += 1
                                if GRACE_ON:
                                    # 取消宽限 (试, user 2026-11-23): 作废点不清零, 改进宽限期;
                                    # 期内任一根递减即按原 pending 性质 DECAY 平, 满期无递减才真作废
                                    dec_grace = [_th, GRACE_G]
                        elif GRACE_ON and dec_grace is not None:
                            # 宽限期判定 (占 dec_pend 同一优先级槽位; 不递减消耗一根宽限;
                            # 其他出场 FLIP/D4/BG 等在本块之后照原优先级判, 先生效者为准)
                            _gth, _gl = dec_grace
                            _dec_ok = abs(hist[gi]) < _gth if GRACE_BASE == "A" else abs(hist[gi]) < abs(hist[gi - 1])
                            if _dec_ok:
                                rsn = "DECAY"
                                grace_hit = True
                                dec_grace = None
                                GRACE_FIRE += 1
                            else:
                                _gl -= 1
                                if _gl <= 0:
                                    dec_grace = None
                                    GRACE_EXP += 1
                                else:
                                    dec_grace = [_gth, _gl]
                        # LEASH 短绳确认支 (LEASH_MODE=conf): 与 dec_pend 完全同一确认规则,
                        # 确认即只平不翻 (rsn=LEASH); 等待中同号反长超挂绳根 -> 作废 (与 dec_pend 同规)
                        if rsn is None and LEASH_ON and pos.get("leash") and leash_pend is not None:
                            _th = leash_pend[1]
                            _hv = hist[gi]
                            if _hv * dr < 0 or abs(_hv) <= 0.9 * _th:
                                rsn = "LEASH"
                                leash_pend = None
                            elif _hv * dr > 0 and abs(_hv) > _th:
                                leash_pend = None
                                LEASH_CAN += 1
                        # SP 等确认支 (SP_MODE=conf): 与 dec_pend 完全同一确认规则, 确认只平不翻
                        if rsn is None and sp_pend is not None:
                            _th = sp_pend[1]
                            _hv = hist[gi]
                            if _hv * dr < 0 or abs(_hv) <= 0.9 * _th:
                                rsn = "SP"
                                sp_pend = None
                            elif _hv * dr > 0 and abs(_hv) > _th:
                                sp_pend = None  # 等待中变长超过触发根 -> 作废不再等
                                SP_CAN += 1
                        if rsn is None and not pos.get("ctr") and (SDC_TT > 0 or SDC_TG > 0):
                            # 短衰减平 v2: 只 check 同向柱; 先更新持仓期同向峰值, 峰值曾过
                            # 对应阈值且当根衰减到 <= 阈值才平 (刚开仓的小波没过门不误杀);
                            # 真色柱/灰柱各自阈值 (user 2026-11-24: 灰 5、真色 4 一带)
                            if hist[gi] * dr > 0:
                                if abs(hist[gi]) > pos.get("sdc_pk", 0.0):
                                    pos["sdc_pk"] = abs(hist[gi])
                                _pk = pos.get("sdc_pk", 0.0)
                                if qcol[gi] == dr:
                                    if SDC_TT > 0 and _pk > SDC_TT and abs(hist[gi]) <= SDC_TT:
                                        rsn = "SDC"; sdc_kind = "T"
                                elif qcol[gi] == 0:
                                    if SDC_TG > 0 and _pk > SDC_TG and abs(hist[gi]) <= SDC_TG:
                                        rsn = "SDC"; sdc_kind = "G"
                        if not pos.get("ctr") and FAIL_W > 0 \
                                and ((FAIL_MODE == "both") or (FAIL_MODE == "std" and _pos_src == "STD")
                                     or (FAIL_MODE == "hb" and _pos_src == "HB")):
                            # 跟随失败/回补失败 (试, user 2026-11-24 晚; 相对口径 23:14 修订;
                            # 等一根确认 23:58 修订): 开仓后 FAIL_W 根内 (含执行根) 有利波相对
                            # 开仓决策根 |hist| 衰减到 <= FAIL_R 倍 -> 触发。FAIL_CONF 时只登记,
                            # 次根有利波涨回 失败线x(1+FAIL_G) 以上作废、否则 exit (只平不开)。
                            _fl = FAIL_R * abs(hist[pos["trig"]])
                            if pos.get("fail_pend") is not None:
                                if gi == pos["fail_pend"] + 1:
                                    if rsn is None and hist[gi] * dr <= _fl * (1.0 + FAIL_G):
                                        rsn = "FAIL"
                                    pos["fail_pend"] = None
                            elif gi - pos["eb"] < FAIL_W and hist[gi] * dr <= _fl:
                                if FAIL_CONF:
                                    pos["fail_pend"] = gi
                                elif rsn is None:
                                    rsn = "FAIL"
                        if rsn is None and not pos.get("ctr") and abs(hist[gi]) < D4_T and gi - 3 >= i0:
                            # 连减4根 exit (user 2026-11-22 令, 适用于所有单子): 持仓方向波
                            # 连续 4 根一根比一根短 (严格递减) 且当前 |hist| < D4_T -> 平仓
                            _d4 = all(hist[_j] * dr > 0 for _j in range(gi - 3, gi + 1)) and \
                                all(abs(hist[_j]) < abs(hist[_j - 1]) for _j in range(gi - 2, gi + 1))
                            if _d4:
                                rsn = "D4"
                        if rsn is None and pos.get("wave"):
                            # 衰减单波浪管理 (user 2026-11-22 定版): 自己波衰减信号 (上方 dec_pend)
                            # 平仓 + 新波反向 (反向 |hist|>3) 平 + 回补门槛平; 不看转灰/背景。
                            # 纯衰减版 (只等自己波衰减) 三年总账虽高 +2,547.8, 但会抱着单子穿
                            # 整段反向波 (2026-11-19 REV Call 10:05 进、红波 -25 压过全程、
                            # 11:37 才出 -74.5%), user 斥后废除, 波浪管理以本版为准。
                            if _hb_trigger(gi, -dr, pos.get("marker", 0.0), HB_EXIT_MULT, gmin=HB_EXIT_GRAY):
                                rsn = "HB"
                            elif hist[gi] * dr < 0 and abs(hist[gi]) > 3:
                                if NO_FLIP:
                                    pass  # 对照格: 衰减单无 FLIP 出口 (HB/DECAY/D4/SL/EOD 照常)
                                elif NWG_T > 0 and abs(hist[gi]) >= NWG_T:
                                    rsn = "FLIP"
                                    NWG_FIRE_REV += 1  # 大反向柱绕过同波门 (NWG 试)
                                    if WM_FLIP:
                                        WM_FIRE_NEW += 1
                                elif WM_FLIP and WAVE_ID[gi] == pos.get("src_wave", -1):
                                    WM_BLOCK += 1  # 与开仓信号同一根波: 不认「新波反向」
                                else:
                                    rsn = "FLIP"
                                    if WM_FLIP:
                                        WM_FIRE_NEW += 1
                        elif rsn is None and not pos.get("ctr") and ecol[gi] == -dr and ecol[gi] != 0:
                            rsn = "FLIP"
                        # 转灰 exit 已删除 (user 2026-11-22 定版): 三年顺势 Δ +1,381.0 点,
                        # 原被转灰平掉的单大多骑到自己波衰减出场; 全策略不再有 GREY 出场
                        if rsn is None and not pos.get("ctr") and (bg_e[gi] if BG_EXIT_SOFT else bg[gi]) != dr and not pos.get("wave") and not BG_OFF:
                            rsn = "BG"  # 衰减单只看波浪管理 exit, 不吃 BG (user 2026-11-22 令); 跟随换身份后恢复
                        if rsn is None and hm == "15:55":
                            rsn = "EOD"
                        if rsn is None and LEASH_ON and pos.get("leash") and leash_pend is None:
                            # 短绳登记: 自己波 (hist 与持仓同号) 任一根 |hist| 比前根小即挂 pend,
                            # 不看峰>=12/衰减幅度/深度比; now 模式当根即定 LEASH (走下方统一执行, 次根开盘只平)
                            if hist[gi] * dr > 0 and gi > i0 and abs(hist[gi]) < abs(hist[gi - 1]):
                                if LEASH_MODE == "now":
                                    rsn = "LEASH"
                                else:
                                    leash_pend = (gi, abs(hist[gi]))
                                    LEASH_REG += 1
                        if rsn is None and not pos.get("ctr") and not (LEASH_ON and pos.get("leash")):
                            _sig = (dec_up if dr == 1 else dec_dn).get(gi)
                            if _sig is not None and _sig >= DEC_PEAK_MIN and dec_pend is None:
                                # 加速通道 (user 2026-11-22): 触发根跌到峰值一半以下 且 最近三根|hist|严格递减 -> 不等确认
                                if abs(hist[gi]) <= 0.5 * _sig and abs(hist[gi]) < abs(hist[gi - 1]) < abs(hist[gi - 2]):
                                    rsn = "DECAYF"
                                else:
                                    dec_pend = (gi, abs(hist[gi]))
                                    dec_grace = None  # 新登记覆盖宽限状态
                        if rsn is None and not pos.get("ctr") and SP_ON and dec_pend is None and sp_pend is None and not (LEASH_ON and pos.get("leash")):
                            # 短峰衰减只平 (试): 峰 ∈[SP_LO,12) 的自己波衰减信号, 现行口径在上方 >=12 门被丢弃;
                            # 过附加深度门后: now=当根定 SP (走下方统一执行, 次根开盘平, 不开反向仓),
                            # conf=登记 sp_pend 等同一确认规则。dec_pend 已挂时不叠加 (与正常路同规)。
                            _sig = (dec_up if dr == 1 else dec_dn).get(gi)
                            if _sig is not None and SP_LO <= _sig < DEC_PEAK_MIN and abs(hist[gi]) <= SP_DEPTH * _sig:
                                SP_REG += 1
                                if SP_MODE == "conf":
                                    sp_pend = (gi, abs(hist[gi]))
                                else:
                                    rsn = "SP"
                        if rsn is not None and rsn != "BKHOLD":
                            xb = gi + 1 if gi + 1 <= i1 else gi
                            xp = O[xb] if gi + 1 <= i1 else C[gi]
                            if rsn == "EOD":
                                xb, xp = gi, O[gi]
                            _td = {**pos, "xb": xb, "xp": xp, "rsn": rsn, "r": roi(dr, pos["ep"], xp)}
                            if grace_hit:
                                _td["gx"] = 1  # 仪表化: 本单由宽限递减平 (仅 GRACE_ON 且触发时出现)
                            if sdc_kind:
                                _td["sdck"] = sdc_kind  # 仪表化: SDC 触发柱型 T=真色 / G=灰柱
                            if pos.get("src") == "CTR" and not MID_ON[pos["trig"]]:
                                _td["glk"] = 1  # 仪表化: 本逆势单开在斜率门锁窗内 (仅 CTR_GATE_EXEMPT 时出现)
                            trades.append(_td)
                            if rsn == "BG":
                                last_bg_gi = gi  # BGFRZ 冻结起点 (BG 决策根)
                            if rsn in ("FWX", "FWX2") and FWX2_RE:
                                fwx2_watch = (dr, int(WAVE_ID[gi]), len(trades))  # 砍后监视: 同波递增重开; 第 3 元 = 登记时当日已平笔数, 其后任何一笔平仓 (=中间有别的操作) 即作废 (user 2026-11-26: 重开不许管太宽)
                            pos = None; exited = True
                    if pos is not None and pos.get("wave"):
                        # 跟随进场信号出现 -> 换身份 (user 2026-11-22 令): 持衰减单时同向跟随触发
                        # (conj + W5, 与空仓跟随进场同条件) 成立, 这笔不再是衰减单, 自次根起
                        # 按顺势单管理 (BG 出场恢复)
                        _hy2 = True
                        if HY_W > 0:
                            _hy2 = all(hama1_col[_j] != 0 for _j in range(max(0, gi - HY_W + 1), gi + 1))
                        if (_bge == dr and ecol[gi] == dr and _hy2
                                and abs(hama1_shade[gi]) >= HS_MIN and ENTRY_START <= hm <= "15:30"):
                            _w5d = 0.0
                            for _j in range(max(i0, gi - 5), gi):
                                if ecol[_j] == dr:
                                    _w5d = max(_w5d, abs(hist[_j]))
                            if _w5d > 0 and abs(hist[gi]) >= _w5d:
                                pos["wave"] = False
                                pos["conv"] = True
                    if pos is not None and pos.get("ctr"):
                        # 逆势单身份转换 (user 2026-11-24): 背景三件套 (bg) 转到持仓同边 ->
                        # 转普通顺势单, 自次根起按标准退场管理 (DECAY/D4/BG/FLIP 恢复)
                        if bg[gi] == dr:
                            pos["ctr"] = False
                            pos["conv"] = True
                            pos["conv_gi"] = gi  # 转身份决策根 (全局帧; 输出时转日局部) — 回吐层因果口径用 (user 2026-11-27: 不许用最终身份倒推整笔不挂)
                            ctr_xpend = None
                            ctr_hbpend = None
                            CTR_CONV += 1
                    if exited and CTR_ON and CTR_FLIP_ON and pos is None and rsn in ("DECAY", "DECAYF") and _pos_src in ("STD", "HB"):
                        # 衰减平仓同根翻逆势: 决策根 gi 上背景 (bg_r) 没齐到反方向才翻;
                        # 执行与平仓同为次根开盘 (eb=gi+1), 即真翻仓。窗口/午间门/长度门同款。
                        _ed = -dr
                        _fpg = DEC_PEAK_GREY.get(gi if rsn == "DECAYF" else (_dp_t0 if _dp_t0 is not None else gi), False)
                        if _BLK_ON and not (CTR_PKB and _fpg) and bg_r[gi] != _ed and CTR_START <= hm <= ENTRY_END \
                                and CTR_MID_ALL_NB[gi] and not CTR_MID_ALL[gi] and CTR_S10[gi] and _ctr_len_ok(gi):
                            _blue_rec(gi, _ed)
                        if CTR_PKB and _fpg:
                            CTR_PKB_BLOCK += 1  # 峰值根灰柱: 只平不翻 (CTR_PKB 试)
                        elif bg_r[gi] != _ed and CTR_START <= hm <= ENTRY_END and CTR_MID_ALL[gi] and CTR_S10[gi] and _ctr_len_ok(gi):
                            eb = gi + 1
                            if eb <= i1:
                                stop = float(O[eb] - STOP_K * atr_stop[gi]) if _ed == 1 else float(O[eb] + STOP_K * atr_stop[gi])
                                if rsn == "DECAYF":
                                    _csub, _sw = "DF", int(WAVE_ID[gi])
                                    _sw2 = int(WAVE_ID2[gi])
                                else:
                                    _csub, _sw = "D", int(WAVE_ID[_dp_t0]) if _dp_t0 is not None else int(WAVE_ID[gi])
                                    _sw2 = int(WAVE_ID2[_dp_t0]) if _dp_t0 is not None else int(WAVE_ID2[gi])
                                pos = {"dir": _ed, "trig": gi, "eb": eb, "ep": float(O[eb]), "stop": stop,
                                       "grey": bool(qcol[gi] == 0), "src": "CTR", "ctr": True, "ctr0": True, "glk": (0 if MID_ON[gi] else 1),
                                       "csub": _csub, "marker": float(abs(hist[eb])), "src_wave": _sw, "src_wave2": _sw2, "flipborn": True,
                                       "stall_ref": float(abs(hist[gi])) if _csub == "DF" else float(dec_pend[1]) if dec_pend else float(abs(hist[gi])),
                                       "stall_wv": -_ed, "stall_cnt": 0}
                                CTR_OPEN += 1
                                CTR_FLIP_OPEN += 1
                                rev_pend = None
                    if exited and HBQ_MODE == 2 and pos is None and rsn == "HBQ":
                        # 回补速败翻仓 (HBQ MODE=2): 平仓同根反向开 (次根开盘一边平一边开),
                        # 新仓按普通顺势单管理 (src=HBQ), 不另设背景门 (与衰减翻仓同规)。
                        _ed = -dr
                        if ENTRY_START <= hm <= ENTRY_END:
                            eb = gi + 1
                            if eb <= i1:
                                stop = float(O[eb] - STOP_K * atr_stop[gi]) if _ed == 1 else float(O[eb] + STOP_K * atr_stop[gi])
                                pos = {"dir": _ed, "trig": gi, "eb": eb, "ep": float(O[eb]), "stop": stop,
                                       "grey": bool(qcol[gi] == 0), "src": "HBQ"}
                    if exited:
                        dec_pend = None
                        dec_grace = None
                        sp_pend = None
                        leash_pend = None
                        ctr_xpend = None
                        ctr_hbpend = None
                        if EXIT_REOPEN_ALL:
                            # 所有平仓根全放行: 任意持仓的平仓决策根整根按空仓根处理。
                            EXIT_REOPEN_ALL_BAR += 1
                        elif CTR_REOPEN_STD and _pos_src == "CTR":
                            # 只放行顺势三路: 不设 _exit_ctr_bar (STD/REV/HB 照常跑),
                            # 另设 _exit_no_ctr 让 CTR 块本根跳过。
                            _exit_no_ctr = True
                            CTR_REOPEN_STD_BAR += 1
                        elif CTR_REOPEN_ALL and _pos_src == "CTR":
                            # 全放行 (user 2026-11-24 追加): 本根整根按空仓根处理, 不设
                            # _exit_ctr_bar 守卫, STD/REV/HB/CTR 全部进场路照常跑。
                            CTR_REOPEN_ALL_BAR += 1
                        elif CTR_REOPEN and _pos_src == "CTR":
                            # 扩口子 (user 2026-11-24): 逆势单平仓根不占仓位 —— 本根按空仓根
                            # 只放行逆势路: ctr_pend 不清, 落到进场段由 CTR 块处理 (登记/确认/
                            # 开仓); STD/REV/HB 由 _exit_ctr_bar 守卫跳过。其余平仓根维持整根跳过。
                            _exit_ctr_bar = True
                            CTR_REOPEN_BAR += 1
                        else:
                            ctr_pend = None
                            continue
                _hbf_closed = False
                if pos is not None and HB_FLIP and hb_pend is None and pos["eb"] <= gi:
                    # 回补翻仓 (HB_FLIP 试): 持仓根上回补触发成立且仓里是反向单 -> 当根判定、
                    # 次根开盘平旧开新 (与衰减翻仓同执行口径); 旧单 rsn=HB 带 hbflip 标,
                    # 新回补单同样带 hbflip 标, 供归因。触发门与空仓开仓完全同款。
                    # 必须放在进场段总闸 (持仓根 continue) 之前: 进场段只在空仓根跑,
                    # 放在回补进场块里永远够不着持仓根。pos["eb"]<=gi 守卫: 本根管理段
                    # 刚挂上的待开仓 (eb=gi+1, 如衰减翻仓刚建的逆势单) 不许同根再翻。
                    # HB_FLIP=3: 只平不开, 挂 hb_fpend 等次根递增确认 (HB 段处理),
                    # 本根按平仓根收尾 (continue 跳过进场段, 与普通平仓根同规)。
                    for _s in (1, -1):
                        if pos["dir"] != -_s:
                            continue
                        if HB_FLIP in (2, 4) and not pos.get("ctr"):
                            continue
                        if _BLK_ON and (hb_arm[_s] is not None and bg[gi] == _s
                                and abs(hist[gi]) >= _hb_floor(_s)
                                and _hb_entry_ok(gi, _s)
                                and abs(hama1_shade[gi]) >= HS_MIN and ENTRY_START <= hm <= ENTRY_END and MID_ON_NB[gi] and not MID_ON[gi] and _mid_hist_ok(gi, "HB")):
                            _blue_rec(gi, _s)
                        if (hb_arm[_s] is not None and bg[gi] == _s
                                and abs(hist[gi]) >= _hb_floor(_s)
                                and _hb_entry_ok(gi, _s)
                                and abs(hama1_shade[gi]) >= HS_MIN and ENTRY_START <= hm <= ENTRY_END and MID_ON[gi] and _mid_hist_ok(gi, "HB")):
                            eb = gi + 1
                            if eb <= i1:
                                trades.append({**pos, "xb": eb, "xp": float(O[eb]), "rsn": "HB",
                                               "r": roi(pos["dir"], pos["ep"], float(O[eb])), "hbflip": 1})
                                hb_arm[_s] = None
                                dec_pend = None
                                rev_pend = None
                                if HB_FLIP == 3:
                                    hb_fpend = (_s, gi, abs(hist[gi]))
                                    pos = None
                                    _hbf_closed = True
                                elif HB_FLIP == 4:
                                    pos = None
                                    _hbf_closed = True
                                else:
                                    stop = float(O[eb] - STOP_K * atr_stop[gi]) if _s == 1 else float(O[eb] + STOP_K * atr_stop[gi])
                                    pos = {"dir": _s, "trig": gi, "eb": eb, "ep": float(O[eb]), "stop": stop,
                                           "grey": bool(qcol[gi] == 0), "src": "HB", "hbflip": 1, "hbpk": hb_peak[_s], "hbwl": hb_wlen[_s]}
                            break
                if _hbf_closed:
                    continue
                if XW_ON and XW_FLIP and pos is not None and pos["eb"] <= gi and XW_OK[gi]:
                    # 续波跟随翻仓 (XW 试): 持反向仓且续波信号成立 -> 当根判定、次根
                    # 开盘平旧开新 (与回补翻仓同执行口径); 旧单 rsn=XWF 带 xwflip 标。
                    _s = int(XW_PDIR[gi])
                    if (pos["dir"] == -_s and bg[gi] != _s and abs(hist[gi]) >= XW_H
                            and CTR_START <= hm <= ENTRY_END and CTR_MID_F[gi] and CTR_S10[gi]):
                        eb = gi + 1
                        if eb <= i1:
                            trades.append({**pos, "xb": eb, "xp": float(O[eb]), "rsn": "XWF",
                                           "r": roi(pos["dir"], pos["ep"], float(O[eb])), "xwflip": 1})
                            stop = float(O[eb] - STOP_K * atr_stop[gi]) if _s == 1 else float(O[eb] + STOP_K * atr_stop[gi])
                            pos = {"dir": _s, "trig": gi, "eb": eb, "ep": float(O[eb]), "stop": stop,
                                   "grey": False, "src": "CTR", "ctr": True, "ctr0": True, "glk": (0 if MID_ON[gi] else 1),
                                   "csub": "XW", "marker": float(abs(hist[eb])),
                                   "src_wave": int(WAVE_ID[gi]), "src_wave2": int(WAVE_ID2[gi]), "xwflip": 1}
                            CTR_OPEN += 1
                            XW_OPEN += 1
                            XW_FLIP_OPEN += 1
                            dec_pend = None
                            rev_pend = None
                            ctr_pend = None
                if pos is not None and not (CTR_OW and pos.get("ctr")):
                    continue
                # ---- FWX2 砍后递增重开 (试): 监视中且本根自己波真色柱严格递增于前根 ->
                # 同向开回来 (次根开盘执行, src=FWXR); 波 id 变了 (波断/新波) -> 监视作废。
                if FWX2_RE and fwx2_watch is not None and pos is None:
                    _wd, _wv, _wn = fwx2_watch
                    if len(trades) != _wn:
                        fwx2_watch = None  # 砍后中间有过别的操作 (任何一笔平仓) -> 重开权作废
                    elif int(WAVE_ID[gi]) != _wv:
                        fwx2_watch = None
                    elif ecol[gi] == _wd and gi > i0 and abs(hist[gi]) > FWXR_K * abs(hist[gi - 1]) \
                            and ENTRY_START <= hm <= ENTRY_END and MID_ON[gi]:
                        eb = gi + 1
                        if eb <= i1:
                            stop = float(O[eb] - STOP_K * atr_stop[gi]) if _wd == 1 else float(O[eb] + STOP_K * atr_stop[gi])
                            pos = {"dir": _wd, "trig": gi, "eb": eb, "ep": float(O[eb]), "stop": stop,
                                   "grey": bool(qcol[gi] == 0), "src": "FWXR"}
                            FWX2_RE_OPEN += 1
                            fwx2_watch = None
                            dec_pend = None
                            rev_pend = None
                # ---- 触发: 汇合集刚成立 -> 进; 汇合集持续中空仓时, QQE 同色递增 -> 也进 (user 2026-11-22 令) ----
                # W5 再进 (不要求严格递增): 触发根为前5根内同向最长即可
                _w5 = 0.0
                for _j in range(max(i0, gi - 5), gi):
                    if ecol[_j] == _bge:
                        _w5 = max(_w5, abs(hist[_j]))
                incr = ecol[gi] == _bge and _w5 > 0 and abs(hist[gi]) >= _w5
                # 跟随窗口无黄 (user 2026-11-22 试): 触发根往回 HY_W 根内 HAMA 不许有黄根 (翻转根)
                _hy = True
                if HY_W > 0:
                    _hy = all(hama1_col[_j] != 0 for _j in range(max(0, gi - HY_W + 1), gi + 1))
                _first = edge or (hm == ENTRY_START and conj_s)
                if HY_ALL:
                    _first = _first and _hy
                # 同波再进不认段首 (FW5, user 2026-11-26): 本波今日已开过同向仓 (查当日
                # 已平 trades 的 trig 波 id) -> 这根就算被灰柱闪断造出 edge, 也不是段首,
                # _first 作废: 段首路 (含 FIRST_PR) 不走, 只剩 W5 再进路 (conj+incr+_hy)。
                if FW5_ON and _first and int(WAVE_ID[gi]) >= 0:
                    _wv = int(WAVE_ID[gi])
                    for _pt in trades:
                        if _pt["dir"] == _bge and int(WAVE_ID[_pt["trig"]]) == _wv:
                            _first = False
                            FW5_BLOCK += 1
                            break
                # 段首单 W 递增门 (FIRST_W>0 时): 与 incr 完全同构, 只换窗宽
                _first_ok = True
                if FIRST_W > 0 and _first:
                    _wf = 0.0
                    for _j in range(max(i0, gi - FIRST_W), gi):
                        if ecol[_j] == _bge:
                            _wf = max(_wf, abs(hist[_j]))
                    _first_ok = ecol[gi] == _bge and _wf > 0 and abs(hist[gi]) >= _wf
                    _fw_block = (not _first_ok) and abs(hama1_shade[gi]) >= HS_MIN and ENTRY_START <= hm <= "15:30" and MID_ON[gi]
                # 段首单 >前根门 (FIRST_GT1 时): 当根 |hist| 须严格大于同日前一根 (gi==i0 不满足)
                _first_gt_ok = True
                if FIRST_GT1 and _first:
                    _first_gt_ok = gi > i0 and abs(hist[gi]) > abs(hist[gi - 1])
                    _gt_block = (not _first_gt_ok) and abs(hama1_shade[gi]) >= HS_MIN and ENTRY_START <= hm <= "15:30" and MID_ON[gi]
                # 段首单峰值衰减过滤 (FIRST_PR>0 时): 当根 |hist| 占同向 LB3 峰值 (当根及前 2 根、
                # 只算同日、sign(hist)==进场方向、灰柱按符号算) 的比值 < 门槛 -> 段首路不开;
                # 窗口内除当根外无同号 bar 时峰值=当根自身、比值=1.0 自然通过。只挡 _first 路,
                # 同根 W5 再进路 (conj and incr and _hy) 不受影响。
                _pr_ok = True
                if FIRST_PR > 0 and _first:
                    _pk = abs(hist[gi])
                    for _j in range(max(i0, gi - 2), gi):
                        if hist[_j] * _bge > 0:
                            _pk = max(_pk, abs(hist[_j]))
                    _pr_ok = _pk <= 0 or (abs(hist[gi]) / _pk) >= FIRST_PR
                    _pr_block = (not _pr_ok) and abs(hama1_shade[gi]) >= HS_MIN and ENTRY_START <= hm <= "15:30" and MID_ON[gi]
                    # 递增豁免 (FIRST_PR_WAIVE): 被峰值比挡的当根, |hist| 严格大于同日前一根 (原始长度不分颜色) -> 放行
                    if FIRST_PR_WAIVE and _pr_block and gi > i0 and abs(hist[gi]) > abs(hist[gi - 1]):
                        _pr_ok = True
                        WAIVED_PR += 1
                _std_pre = ((_first and _first_ok and _first_gt_ok and _pr_ok) or (conj and incr and _hy)) and abs(hama1_shade[gi]) >= HS_MIN and ENTRY_START <= hm <= ENTRY_END and (MID_ON[gi] or LEASH_ON)
                _bgfrz = BGFRZ_N > 0 and (gi - last_bg_gi) <= BGFRZ_N
                _bknf_std = BK_NFK > 0 and (gi - bk_big_gi) <= BK_NF_W
                _bknf_f = _bknf_std and BK_NF_SCOPE == "all"
                if _std_pre and _bgfrz:
                    BGFRZ_BLOCK += 1
                if _std_pre and _bknf_std:
                    BK_NF_BLOCK += 1
                _gapw = GAPF_W > 0 and DAY_GAP[gi] >= GAPF_T and (gi - i0) < GAPF_W
                if _std_pre and _gapw:
                    GAPF_BLOCK += 1
                _dec_block = False
                if DECENT_ON and _std_pre:
                    if DECENT_PR > 0:
                        _pk2 = SEGPK_UP[gi] if _bge == 1 else SEGPK_DN[gi]
                        _ln = DECENT_PR * _pk2 if _pk2 >= 6 else -1.0
                    else:
                        _ln = DECLINE_UP[gi] if _bge == 1 else DECLINE_DN[gi]
                    if abs(hist[gi]) <= _ln:
                        _exc = DECENT_G >= 0 and gi > i0 and abs(hist[gi]) >= (1.0 + DECENT_G) * abs(hist[gi - 1])
                        if DECENT_H > 0 and abs(hist[gi]) >= DECENT_H:
                            _exc = True
                        if DECENT_AVG > 0 and (SEGAVG_UP[gi] if _bge == 1 else SEGAVG_DN[gi]) >= DECENT_AVG:
                            _exc = True
                        if not _exc:
                            _dec_block = True
                            DECENT_BLOCK += 1
                if _std_pre and not _mid_hist_ok(gi, "STD"):
                    MID_BLOCKED["STD"] += 1
                _std_go = _std_pre and _mid_hist_ok(gi, "STD") and not STD_OFF and not _exit_ctr_bar and not _bgfrz and not _gapw and not _bknf_std and not _dec_block \
                        and not (pos is not None and _bge == pos["dir"]) \
                        and not (pos is not None and (gi - pos["eb"]) < CTR_OW_MINH)
                if _BLK_ON and not _std_go and gi + 1 <= i1 \
                        and ((_first and _first_ok and _first_gt_ok and _pr_ok) or (conj and incr and _hy)) \
                        and abs(hama1_shade[gi]) >= HS_MIN and ENTRY_START <= hm <= ENTRY_END and (MID_ON_NB[gi] or LEASH_ON) \
                        and _mid_hist_ok(gi, "STD") and not STD_OFF and not _exit_ctr_bar and not _bgfrz and not _gapw and not _bknf_std and not _dec_block \
                        and not (pos is not None and _bge == pos["dir"]) \
                        and not (pos is not None and (gi - pos["eb"]) < CTR_OW_MINH):
                    _blue_rec(gi, _bge)
                if _std_go:
                    dr = _bge
                    eb = gi + 1
                    if eb <= i1:
                        if pos is not None:
                            # CTR_OW 覆盖: 反向顺势信号接管 —— 逆势单同决策根定平仓、
                            # 次根开盘与新顺势单同价执行 (真翻仓); 同向已被上方条件挡掉。
                            _xp = float(O[eb])
                            _cr = roi(pos["dir"], pos["ep"], _xp)
                            trades.append({**pos, "xb": eb, "xp": _xp, "rsn": "OW", "r": _cr})
                            CTR_OW_N += 1
                            CTR_OW_SUM += _cr
                            ctr_xpend = None
                            ctr_hbpend = None
                            pos = None
                        stop = float(O[eb] - STOP_K * atr_stop[gi]) if dr == 1 else float(O[eb] + STOP_K * atr_stop[gi])
                        pos = {"dir": dr, "trig": gi, "eb": eb, "ep": float(O[eb]), "stop": stop,
                               "grey": bool(qcol[gi] == 0), "src": "STD"}
                        if LEASH_ON and not MID_ON[gi]:
                            pos["leash"] = 1  # 锁窗内放行的跟随单: 终身走短绳衰减出场
                            LEASH_OPEN += 1
                        if (_first and _first_ok and _first_gt_ok) and edge and gi - 1 >= i0 \
                                and qcol[gi - 1] == 0 and abs(hist[gi - 1]) < 10 \
                                and np.sign(hist[gi - 1]) == bg[gi] and bg[gi] != 0:
                            edge_grey_trigs.add(gi)  # 仪表化: 同号小灰柱断段人群 (只读, 不改逻辑)
                            if not (conj and incr and _hy):
                                edge_grey_trigs_noincr.add(gi)
                        dec_pend = None
                        rev_pend = None
                # ---- 反转进场通道 REV (user 2026-11-22 试): 对方波衰减当 trigger 反向进场 ----
                # 红波衰减 -> Call, 蓝波衰减 -> Put; 须双确认: QQE 衰减确认 (过零/再衰减>=10%, 不确认继续等,
                # 衰减波反长作废) + 背景确认 (SSL/HAMA 背景翻到进场方向); 先到的等后到的, 都齐才进。
                # 深度衰减 (<=50%峰+三根递减) 免 QQE 确认, 但背景确认仍须齐。
                if REV_ON and pos is None and not _exit_ctr_bar:
                    if rev_pend is not None:
                        _t0, _th, _wv, _qc = rev_pend
                        _hv = hist[gi]
                        if _hv * _wv > 0 and abs(_hv) > _th:
                            rev_pend = None  # 衰减波反长超过触发根 -> 作废
                        else:
                            if not _qc and (_hv * _wv < 0 or abs(_hv) <= DEC_CONF * _th):
                                _qc = True
                            if _qc and bg_r[gi] == -_wv and ENTRY_START <= hm <= ENTRY_END and MID_ON[gi] and not _mid_hist_ok(gi, "REV"):
                                MID_BLOCKED["REV"] += 1
                            if _BLK_ON and _qc and bg_r[gi] == -_wv and ENTRY_START <= hm <= ENTRY_END and MID_ON_NB[gi] and not MID_ON[gi] and _mid_hist_ok(gi, "REV"):
                                _blue_rec(gi, -_wv)
                            if _qc and bg_r[gi] == -_wv and ENTRY_START <= hm <= ENTRY_END and MID_ON[gi] and _mid_hist_ok(gi, "REV"):
                                _ed = -_wv
                                _wilt = _wilt_check(gi, _ed, i0) if WILT_ON else (False, 0.0, [])
                                if _wilt[0]:
                                    # 新波已蔫门挡下: 不开, pending 作废 (rev_pend 在下方统一置 None)
                                    WILT_BLOCKED += 1
                                    WILT_EVENTS.append({"date": d, "cf": int(gi), "hm": hm, "dir": int(_ed),
                                                        "trig": int(_t0), "hist_cf": round(float(hist[gi]), 4),
                                                        "base": round(_wilt[1], 4), "prev": [round(v, 4) for v in _wilt[2]],
                                                        "R": WILT_R, "route": "REV"})
                                else:
                                    eb = gi + 1
                                    if eb <= i1:
                                        stop = float(O[eb] - STOP_K * atr_stop[gi]) if _ed == 1 else float(O[eb] + STOP_K * atr_stop[gi])
                                        pos = {"dir": _ed, "trig": _t0, "eb": eb, "ep": float(O[eb]), "stop": stop,
                                               "grey": bool(qcol[_t0] == 0), "src": "REV", "wave": True,
                                               "marker": float(abs(hist[eb]))}
                                        if WM_FLIP:
                                            pos["src_wave"] = int(WAVE_ID[_t0])  # 来源波 = 登记根所属波
                                        dec_pend = None
                                rev_pend = None
                            else:
                                rev_pend = (_t0, _th, _wv, _qc)
                    if pos is None:
                        # 新衰减信号覆盖旧登记 (user 2026-11-22 个案 10-22 10:06: 09:54 红波衰减的
                        # Call 登记一直占位, 把 10:05 蓝波衰减的 Put 登记挡死; trigger 取最新衰减)
                        for _wv, _sg in ((1, dec_up.get(gi)), (-1, dec_dn.get(gi))):
                            if _sg is not None and _sg >= DEC_PEAK_MIN:
                                _ed = -_wv
                                if _BLK_ON and (abs(hist[gi]) <= 0.5 * _sg and abs(hist[gi]) < abs(hist[gi - 1]) < abs(hist[gi - 2])
                                        and bg_r[gi] == _ed and ENTRY_START <= hm <= ENTRY_END and MID_ON_NB[gi] and not MID_ON[gi] and _mid_hist_ok(gi, "REVF")):
                                    _blue_rec(gi, _ed)
                                if (abs(hist[gi]) <= 0.5 * _sg and abs(hist[gi]) < abs(hist[gi - 1]) < abs(hist[gi - 2])
                                        and bg_r[gi] == _ed and ENTRY_START <= hm <= ENTRY_END and MID_ON[gi] and not _mid_hist_ok(gi, "REVF")):
                                    MID_BLOCKED["REVF"] += 1
                                if (abs(hist[gi]) <= 0.5 * _sg and abs(hist[gi]) < abs(hist[gi - 1]) < abs(hist[gi - 2])
                                        and bg_r[gi] == _ed and ENTRY_START <= hm <= ENTRY_END and MID_ON[gi] and _mid_hist_ok(gi, "REVF")):
                                    _wilt = _wilt_check(gi, _ed, i0) if WILT_ON else (False, 0.0, [])
                                    if _wilt[0]:
                                        # 快速支信号根 hist 恒在旧波一侧, 此分支构造上不触发; 万一触发同 REV 口径: 不开
                                        WILT_BLOCKED += 1
                                        WILT_EVENTS.append({"date": d, "cf": int(gi), "hm": hm, "dir": int(_ed),
                                                            "trig": int(gi), "hist_cf": round(float(hist[gi]), 4),
                                                            "base": round(_wilt[1], 4), "prev": [round(v, 4) for v in _wilt[2]],
                                                            "R": WILT_R, "route": "REVF"})
                                    else:
                                        eb = gi + 1
                                        if eb <= i1:
                                            stop = float(O[eb] - STOP_K * atr_stop[gi]) if _ed == 1 else float(O[eb] + STOP_K * atr_stop[gi])
                                            pos = {"dir": _ed, "trig": gi, "eb": eb, "ep": float(O[eb]), "stop": stop,
                                                   "grey": bool(qcol[gi] == 0), "src": "REVF", "wave": True,
                                                   "marker": float(abs(hist[eb]))}
                                            if WM_FLIP:
                                                pos["src_wave"] = int(WAVE_ID[gi])  # 来源波 = 信号根所属波
                                            dec_pend = None
                                else:
                                    rev_pend = (gi, abs(hist[gi]), _wv, False)
                                break
                # ---- 回补进场路 (HB_OPEN 定版): 任一方向波衰减登记后, 同款 _hb_trigger 触发
                # (marker 全局等价物见登记段) + 背景 bg 同向 + 空仓 -> 按该方向开仓。
                # 身份按 STD 顺势单 (不带 wave): 吃 DECAY/DECAYF/D4/BG/FLIP/EOD, 不吃波浪管理。
                # STD/REV 定版通道在本路之前已处理, 本路只补空位; 持仓时不新增任何动作。
                # HB_CONF: 触发当根只挂一根 (hb_pend), 次根 |hist| 严格大于触发根且仍空仓/
                # 背景同向/共同门成立才进; 次根不达标即取消、不顺延 (新触发另行重新挂)。
                if HB_OPEN and not _exit_ctr_bar and not (CTR_OW and pos is not None and pos.get("ctr")):
                    if hb_pend is not None:
                        _pd, _pt, _pth = hb_pend
                        hb_pend = None
                        if (pos is None and bg[gi] == _pd and abs(hist[gi]) > _pth
                                and abs(hama1_shade[gi]) >= HS_MIN and ENTRY_START <= hm <= ENTRY_END and MID_ON[gi] and not _mid_hist_ok(gi, "HB")):
                            MID_BLOCKED["HB"] += 1
                        if (pos is None and bg[gi] == _pd and abs(hist[gi]) > _pth
                                and abs(hama1_shade[gi]) >= HS_MIN and ENTRY_START <= hm <= ENTRY_END and MID_ON[gi] and _mid_hist_ok(gi, "HB")):
                            eb = gi + 1
                            if eb <= i1:
                                stop = float(O[eb] - STOP_K * atr_stop[gi]) if _pd == 1 else float(O[eb] + STOP_K * atr_stop[gi])
                                pos = {"dir": _pd, "trig": gi, "eb": eb, "ep": float(O[eb]), "stop": stop,
                                       "grey": bool(qcol[gi] == 0), "src": "HB"}
                                hb_arm[_pd] = None
                                dec_pend = None
                                rev_pend = None
                    if hb_fpend is not None:
                        # HB_FLIP=3 的递增确认: 次根 |hist| 严格大于触发根且仍空仓/背景
                        # 同向/共同门成立才开回补; 不达标即取消、不顺延 (与 HB_CONF 同规)。
                        _pd, _pt, _pth = hb_fpend
                        hb_fpend = None
                        if (pos is None and bg[gi] == _pd and abs(hist[gi]) > _pth
                                and abs(hama1_shade[gi]) >= HS_MIN and ENTRY_START <= hm <= ENTRY_END and MID_ON[gi] and _mid_hist_ok(gi, "HB")):
                            eb = gi + 1
                            if eb <= i1:
                                stop = float(O[eb] - STOP_K * atr_stop[gi]) if _pd == 1 else float(O[eb] + STOP_K * atr_stop[gi])
                                pos = {"dir": _pd, "trig": gi, "eb": eb, "ep": float(O[eb]), "stop": stop,
                                       "grey": bool(qcol[gi] == 0), "src": "HB", "hbflip": 1, "hbpk": hb_peak[_pd], "hbwl": hb_wlen[_pd]}
                                dec_pend = None
                                rev_pend = None
                    if pos is None and hb_pend is None:
                        for _s in (1, -1):
                            if _BLK_ON and (hb_arm[_s] is not None and bg[gi] == _s
                                    and abs(hist[gi]) >= _hb_floor(_s)
                                    and _hb_entry_ok(gi, _s)
                                    and abs(hama1_shade[gi]) >= HS_MIN and ENTRY_START <= hm <= ENTRY_END and MID_ON_NB[gi] and not MID_ON[gi] and _mid_hist_ok(gi, "HB")):
                                _blue_rec(gi, _s)
                            if (hb_arm[_s] is not None and bg[gi] == _s
                                    and abs(hist[gi]) >= _hb_floor(_s)
                                    and _hb_entry_ok(gi, _s)
                                    and abs(hama1_shade[gi]) >= HS_MIN and ENTRY_START <= hm <= ENTRY_END and MID_ON[gi] and not _mid_hist_ok(gi, "HB")):
                                MID_BLOCKED["HB"] += 1
                            if (hb_arm[_s] is not None and bg[gi] == _s
                                    and abs(hist[gi]) >= _hb_floor(_s)
                                    and _hb_entry_ok(gi, _s)
                                    and abs(hama1_shade[gi]) >= HS_MIN and ENTRY_START <= hm <= ENTRY_END and MID_ON[gi] and _mid_hist_ok(gi, "HB")):
                                if HB_CONF:
                                    hb_pend = (_s, gi, abs(hist[gi]))
                                else:
                                    eb = gi + 1
                                    if eb <= i1:
                                        stop = float(O[eb] - STOP_K * atr_stop[gi]) if _s == 1 else float(O[eb] + STOP_K * atr_stop[gi])
                                        pos = {"dir": _s, "trig": gi, "eb": eb, "ep": float(O[eb]), "stop": stop,
                                               "grey": bool(qcol[gi] == 0), "src": "HB", "hbpk": hb_peak[_s], "hbwl": hb_wlen[_s]}
                                        hb_arm[_s] = None
                                        dec_pend = None
                                        rev_pend = None
                                break
                # ---- 逆势进场路 CTR (试, 默认关; user 2026-11-24): 标准 QQE 信号出现但
                # 背景不允许顺势开时照开、打逆势身份。STD/REV/HB 已在本路之前处理, 本路只补空位;
                # 开仓窗/午间斜率门与各路同款, FIRST_PR/WILT/HS_MIN 不套本路。
                _co0 = CTR_OPEN
                if CTR_ON and pos is None and not _exit_no_ctr:
                    # (a) 衰减翻仓支: ctr_pend 与 rev_pend 同款状态机 (登记峰>=12、反长超
                    # 登记根作废、过零或再衰减>=10% 确认), 差别只在背景条件取反 —— 确认时
                    # 背景 (bg_r) 已齐到进场方向 -> 归 REV 路 (本路清 pend 不抢); 没齐 -> 逆势开。
                    if ctr_pend is not None:
                        _t0, _th, _wv, _pgrey = ctr_pend
                        _hv = hist[gi]
                        if _hv * _wv > 0 and abs(_hv) > _th:
                            ctr_pend = None  # 衰减波反长超过登记根 -> 作废 (与 REV 同规)
                        elif _hv * _wv < 0 or abs(_hv) <= DEC_CONF * _th:
                            _ed = -_wv
                            if bg_r[gi] == _ed:
                                ctr_pend = None  # 背景已允许 -> 归 REV 路, 逆势路不接
                            elif CTR_START <= hm <= ENTRY_END and CTR_MID_ALL[gi] and CTR_S10[gi]:
                                if CTR_PKB and _pgrey:
                                    CTR_PKB_BLOCK += 1
                                    ctr_pend = None  # 峰值根是灰柱: 不开逆势衰减翻仓 (CTR_PKB 试)
                                elif not _ctr_len_ok(gi):
                                    CTR_LEN_BLOCK["D"] += 1
                                    ctr_pend = None  # 确认根太短: 本次衰减 setup 作废 (与 WILT 挡下同规)
                                else:
                                    eb = gi + 1
                                    if eb <= i1:
                                        stop = float(O[eb] - STOP_K * atr_stop[gi]) if _ed == 1 else float(O[eb] + STOP_K * atr_stop[gi])
                                        pos = {"dir": _ed, "trig": gi, "eb": eb, "ep": float(O[eb]), "stop": stop,
                                               "grey": bool(qcol[gi] == 0), "src": "CTR", "ctr": True, "ctr0": True, "glk": (0 if MID_ON[gi] else 1),
                                               "csub": "D", "marker": float(abs(hist[eb])),
                                               "src_wave": int(WAVE_ID[_t0]), "src_wave2": int(WAVE_ID2[_t0]),
                                               "stall_ref": float(_th), "stall_wv": int(_wv), "stall_cnt": 0}
                                        CTR_OPEN += 1
                                        dec_pend = None
                                        rev_pend = None
                                    ctr_pend = None
                            elif _BLK_ON and CTR_START <= hm <= ENTRY_END and CTR_MID_ALL_NB[gi] and not CTR_MID_ALL[gi] and CTR_S10[gi]:
                                _blue_rec(gi, _ed)
                            # 开仓窗/午间门挡住: pend 留着等下一根 (与 REV 等背景同形态)
                    if pos is None:
                        # (b) 登记/快速支: 与 REV 同点 (衰减信号峰>=12); 深度衰减快速支
                        # (<=50% 峰 + 三根递减) 在背景 (bg_r) 不允许时当根直接开 (允许归 REVF)。
                        for _wv, _sg in ((1, dec_up.get(gi)), (-1, dec_dn.get(gi))):
                            if _sg is not None and _sg >= CTR_PEAK_MIN:
                                _ed = -_wv
                                _ft = (abs(hist[gi]) <= 0.5 * _sg and abs(hist[gi]) < abs(hist[gi - 1]) < abs(hist[gi - 2])
                                        and bg_r[gi] != _ed and CTR_START <= hm <= ENTRY_END and CTR_MID_ALL[gi] and CTR_S10[gi])
                                if _ft and not _ctr_len_ok(gi):
                                    CTR_LEN_BLOCK["DF"] += 1  # 快速支触发根太短: 不当根开, 落到下方登记 pend 等确认支
                                    _ft = False
                                if _ft and CTR_PKB and DEC_PEAK_GREY.get(gi, False):
                                    _ft = False  # 峰值根灰柱: 快速支不开, 降级登记 (确认支同旗标再挡)
                                if _BLK_ON and not _ft \
                                        and (abs(hist[gi]) <= 0.5 * _sg and abs(hist[gi]) < abs(hist[gi - 1]) < abs(hist[gi - 2])
                                             and bg_r[gi] != _ed and CTR_START <= hm <= ENTRY_END and CTR_MID_ALL_NB[gi] and not CTR_MID_ALL[gi] and CTR_S10[gi]) \
                                        and _ctr_len_ok(gi) and not (CTR_PKB and DEC_PEAK_GREY.get(gi, False)):
                                    _blue_rec(gi, _ed)
                                if _ft:
                                    eb = gi + 1
                                    if eb <= i1:
                                        stop = float(O[eb] - STOP_K * atr_stop[gi]) if _ed == 1 else float(O[eb] + STOP_K * atr_stop[gi])
                                        pos = {"dir": _ed, "trig": gi, "eb": eb, "ep": float(O[eb]), "stop": stop,
                                               "grey": bool(qcol[gi] == 0), "src": "CTR", "ctr": True, "ctr0": True, "glk": (0 if MID_ON[gi] else 1),
                                               "csub": "DF", "marker": float(abs(hist[eb])),
                                               "src_wave": int(WAVE_ID[gi]), "src_wave2": int(WAVE_ID2[gi]),
                                               "stall_ref": float(abs(hist[gi])), "stall_wv": int(_wv), "stall_cnt": 0}
                                        CTR_OPEN += 1
                                        dec_pend = None
                                        rev_pend = None
                                else:
                                    ctr_pend = (gi, abs(hist[gi]), _wv, DEC_PEAK_GREY.get(gi, False))
                                break
                    if pos is None:
                        # (c) 标准跟随支 (3m QQE 基线同款): 连续两根真色柱 |hist|>=8、第二根
                        # 更长; 严格背景 (bg 三件套) 没站到波方向 -> 逆势开 (站到了归 STD 路)。
                        _s = qcol[gi]
                        _f_via_flex = False
                        if (CTR_FLEX or CTR_FLEX_A > 0) and _s != 0 and gi - 1 >= i0 and qcol[gi - 1] == _s:
                            _a1, _a2 = abs(hist[gi - 1]), abs(hist[gi])
                            if CTR_FLEX_A > 0 and CTR_FLEX_B > 0:
                                _f_via_flex = (_a2 > _a1 and not (_a1 >= 8) and _a1 >= CTR_FLEX_A and _a2 >= CTR_FLEX_B
                                               and (CTR_FLEX_AHI <= 0 or _a1 < CTR_FLEX_AHI))
                                if not _f_via_flex and CTR_FLEX_A2 > 0 and CTR_FLEX_B2 > 0:
                                    _f_via_flex = (_a2 > _a1 and not (_a1 >= 8) and _a1 >= CTR_FLEX_A2 and _a2 >= CTR_FLEX_B2)
                            else:
                                _f_via_flex = (_a2 > _a1 and not (_a1 >= 8)
                                               and ((CTR_FLEX in ("69", "both") and _a1 >= 6 and _a2 >= 9)
                                                    or (CTR_FLEX in ("510", "both") and _a1 >= 5 and _a2 >= 10)
                                                    or (CTR_FLEX == "59" and _a1 >= 5 and _a2 >= 9)))
                        _f_ev = (_s != 0 and gi - 1 >= i0 and qcol[gi - 1] == _s
                                and ((abs(hist[gi - 1]) >= 8 and abs(hist[gi]) > abs(hist[gi - 1])) or _f_via_flex)
                                and bg[gi] != _s and CTR_START <= hm <= ENTRY_END and CTR_MID_F[gi] and CTR_S10[gi])
                        if _BLK_ON and not _f_ev and _ctr_len_ok(gi) and not _bknf_f and _fw_ok(gi) \
                                and (_s != 0 and gi - 1 >= i0 and qcol[gi - 1] == _s
                                     and ((abs(hist[gi - 1]) >= 8 and abs(hist[gi]) > abs(hist[gi - 1])) or _f_via_flex)
                                     and bg[gi] != _s and CTR_START <= hm <= ENTRY_END and CTR_MID_F_NB[gi] and not CTR_MID_F[gi] and CTR_S10[gi]):
                            _blue_rec(gi, _s)
                        if _f_ev and not _ctr_len_ok(gi):
                            CTR_LEN_BLOCK["F"] += 1
                        elif _f_ev and _bknf_f:
                            BK_NF_BLOCK += 1
                        elif _f_ev and not _fw_ok(gi):
                            FW_BLOCK += 1
                        elif _f_ev:
                            eb = gi + 1
                            if eb <= i1:
                                stop = float(O[eb] - STOP_K * atr_stop[gi]) if _s == 1 else float(O[eb] + STOP_K * atr_stop[gi])
                                pos = {"dir": _s, "trig": gi, "eb": eb, "ep": float(O[eb]), "stop": stop,
                                       "grey": False, "src": "CTR", "ctr": True, "ctr0": True, "glk": (0 if MID_ON[gi] else 1),
                                       "csub": "F", "marker": float(abs(hist[eb])),
                                       "src_wave": int(WAVE_ID[gi]), "src_wave2": int(WAVE_ID2[gi])}
                                if _f_via_flex:
                                    pos["flexf"] = 1
                                CTR_OPEN += 1
                                _FW_ANCHOR[int(WAVE_ID[gi])] = abs(hist[gi])  # 递进门锚链式更新 (触发根口径)
                                dec_pend = None
                                rev_pend = None
                                ctr_pend = None
                    if pos is None and CTR_FASTF_T > 0:
                        # (d) 快速跟随支 (CTR_FASTF 试): 新波第一根 (WAVE_ID 跳变) 即真色
                        # 大柱 |hist|>=T, 背景没站到波方向 -> 当根逆势开; 门/窗/FW 与 F 支同款。
                        _s = qcol[gi]
                        _ff_ev = (_s != 0 and gi >= 1 and abs(hist[gi]) >= CTR_FASTF_T
                                and int(WAVE_ID[gi]) != int(WAVE_ID[gi - 1])
                                and bg[gi] != _s and CTR_START <= hm <= ENTRY_END and CTR_MID_F[gi] and CTR_S10[gi])
                        if _ff_ev and not _ctr_len_ok(gi):
                            CTR_LEN_BLOCK["FF"] = CTR_LEN_BLOCK.get("FF", 0) + 1
                        elif _ff_ev and _bknf_f:
                            BK_NF_BLOCK += 1
                        elif _ff_ev and not _fw_ok(gi):
                            FW_BLOCK += 1
                        elif _ff_ev:
                            eb = gi + 1
                            if eb <= i1:
                                stop = float(O[eb] - STOP_K * atr_stop[gi]) if _s == 1 else float(O[eb] + STOP_K * atr_stop[gi])
                                pos = {"dir": _s, "trig": gi, "eb": eb, "ep": float(O[eb]), "stop": stop,
                                       "grey": False, "src": "CTR", "ctr": True, "ctr0": True, "glk": (0 if MID_ON[gi] else 1),
                                       "csub": "FF", "marker": float(abs(hist[eb])),
                                       "src_wave": int(WAVE_ID[gi]), "src_wave2": int(WAVE_ID2[gi])}
                                CTR_OPEN += 1
                                CTR_FASTF_OPEN += 1
                                _FW_ANCHOR[int(WAVE_ID[gi])] = abs(hist[gi])  # 与 F 支同款递进门锚
                                dec_pend = None
                                rev_pend = None
                                ctr_pend = None
                    if pos is None and XW_ON and XW_OK[gi]:
                        # (e) 续波跟随支 (XW 试): 新真色段前三根 + 10 根内同向长段 ->
                        # 背景没站到波方向时不等跟随确认, 当根逆势开 (次根开盘执行);
                        # 门/窗/斜率门与 F 支同款。
                        _s = int(XW_PDIR[gi])
                        if (bg[gi] != _s and abs(hist[gi]) >= XW_H
                                and CTR_START <= hm <= ENTRY_END and CTR_MID_F[gi] and CTR_S10[gi]):
                            eb = gi + 1
                            if eb <= i1:
                                stop = float(O[eb] - STOP_K * atr_stop[gi]) if _s == 1 else float(O[eb] + STOP_K * atr_stop[gi])
                                pos = {"dir": _s, "trig": gi, "eb": eb, "ep": float(O[eb]), "stop": stop,
                                       "grey": False, "src": "CTR", "ctr": True, "ctr0": True, "glk": (0 if MID_ON[gi] else 1),
                                       "csub": "XW", "marker": float(abs(hist[eb])),
                                       "src_wave": int(WAVE_ID[gi]), "src_wave2": int(WAVE_ID2[gi])}
                                CTR_OPEN += 1
                                XW_OPEN += 1
                                dec_pend = None
                                rev_pend = None
                                ctr_pend = None
                    if pos is None and SF_ON:
                        # (f) 强跟随移植支 (SF 试, user 2026-11-28): 趋势门 = 带遗忘累计
                        # 斜率与波同向且 |S|>=SF_TH; 触发 = QQE 新波两根跟随 (前一根过
                        # +-3 且是本波第一根过 +-3 的柱, 本根 >=8 且更长; 灰柱过 +-3 算数);
                        # 身份看进场侧背景 _bge: 同向开 STD, 否则开 CTR (后续全走现成)。
                        _s = 1 if hist[gi] > 0 else (-1 if hist[gi] < 0 else 0)
                        if SF_CS10:
                            _csv = _SF_CS[gi]
                            _sf_gate = (_csv == _csv) and ((_s == 1 and _csv >= SF_CSUP) or (_s == -1 and _csv <= -SF_CSDN))
                        else:
                            _sf_gate = _s * _SF_S[gi] >= SF_TH
                        if (_s != 0 and gi - 1 >= i0 and ENTRY_START <= hm <= ENTRY_END
                                and (not SF_WIN or ("11:00" <= hm < "15:00"))
                                and _s * hist[gi - 1] > 3 and abs(hist[gi]) >= 8
                                and abs(hist[gi]) > abs(hist[gi - 1])
                                and (gi - 2 < i0 or _s * hist[gi - 2] <= 3)
                                and _sf_gate):
                            eb = gi + 1
                            if eb <= i1:
                                stop = float(O[eb] - STOP_K * atr_stop[gi]) if _s == 1 else float(O[eb] + STOP_K * atr_stop[gi])
                                if _bge == _s:
                                    pos = {"dir": _s, "trig": gi, "eb": eb, "ep": float(O[eb]), "stop": stop,
                                           "grey": bool(qcol[gi] == 0), "src": "STD", "sf": 1}
                                    SF_STD += 1
                                else:
                                    pos = {"dir": _s, "trig": gi, "eb": eb, "ep": float(O[eb]), "stop": stop,
                                           "grey": bool(qcol[gi] == 0), "src": "CTR", "ctr": True, "ctr0": True, "glk": (0 if MID_ON[gi] else 1),
                                           "csub": "SF", "marker": float(abs(hist[eb])),
                                           "src_wave": int(WAVE_ID[gi]), "src_wave2": int(WAVE_ID2[gi]), "sf": 1}
                                    CTR_OPEN += 1
                                    SF_CTR += 1
                                SF_OPEN += 1
                                dec_pend = None
                                rev_pend = None
                                ctr_pend = None
                if _exit_ctr_bar:
                    CTR_REOPEN_OPEN += CTR_OPEN - _co0
                if (_fw_block or _gt_block) and pos is None:
                    BLOCKED_FIRST += 1
                if _pr_block and pos is None:
                    BLOCKED_PR += 1
            if pos is not None:  # 日终兜底
                gi = i1
                trades.append({**pos, "xb": gi, "xp": float(C[gi]), "rsn": "EOD",
                               "r": roi(pos["dir"], pos["ep"], float(C[gi]))})
            for t in trades:
                if t.get("src") == "STD" and t["trig"] in edge_grey_trigs:
                    EDGE_GREY_N += 1
                    EDGE_GREY_SUM += t["r"]
                if t.get("src") == "STD" and t["trig"] in edge_grey_trigs_noincr:
                    EDGE_GREY_NOINCR_N += 1
                    EDGE_GREY_NOINCR_SUM += t["r"]
            comp = 1.0
            for t in trades:
                comp *= (1 + t["r"] / 100.0)
            for t in trades:
                if t["rsn"] in ("SL", "EOD"):
                    t["xs"] = t["xb"]
                elif abs(t["xp"] - float(O[t["xb"]])) < 1e-9:
                    t["xs"] = t["xb"] - 1
                else:
                    t["xs"] = t["xb"]
            out["days"][d] = {"trades": [dict(t, date=d) for t in trades],
                              "sum": round(sum(t["r"] for t in trades), 2), "n": len(trades)} if SLIM else {
                "bars": [[HM[i], float(O[i]), float(H[i]), float(L[i]), float(C[i])] for i in ii],
                "ssl_mah": [None if np.isnan(ssl1_mah[i]) else round(float(ssl1_mah[i]), 2) for i in ii],
                "ssl_mal": [None if np.isnan(ssl1_mal[i]) else round(float(ssl1_mal[i]), 2) for i in ii],
                "ssl_st": [int(ssl1_st[i]) for i in ii],
                "ssl20_mah": [None if np.isnan(ssl20_mah[i]) else round(float(ssl20_mah[i]), 2) for i in ii],
                "ssl20_mal": [None if np.isnan(ssl20_mal[i]) else round(float(ssl20_mal[i]), 2) for i in ii],
                "ssl20_st": [int(ssl20_st[i]) for i in ii],
                "hama": [round(float(hama1_line[i]), 2) for i in ii],
                "hama_col": [int(hama1_col[i]) for i in ii],
                "hama3": [int(hama3_at[i]) for i in ii],
                "hama3_line": [None if np.isnan(hama3_line_at[i]) else round(float(hama3_line_at[i]), 2) for i in ii],
                "hama3_shade": [int(hama3_shade_at[i]) for i in ii],
                "hama_shade": [int(hama1_shade[i]) for i in ii],
                "bg": [int((bg_e if BG3_SOFT else bg)[i]) for i in ii],
                "hist": [round(float(hist[i]), 2) for i in ii],
                "qcol": [int(qcol[i]) for i in ii],
                "trades": [{k: (int(v) - int(i0) if k in ("trig", "eb", "xb", "xs", "conv_gi") else v) for k, v in t.items()} for t in trades],
                "comp": round((comp - 1) * 100, 2),
                "sum": round(sum(t["r"] for t in trades), 2),
                "n": len(trades),
            }
            print(d, "trades", len(trades), "sum", out["days"][d]["sum"], "comp", out["days"][d].get("comp", round((comp - 1) * 100, 2)))

        if _BLK_ON:
            _bb = {}
            for _r in BLUE_BLOCKED:
                _bb.setdefault(_r["d"], []).append([int(_r["gi"] - _day_first[_r["d"]]), _r["dir"]])
            out["blue_blocked"] = _bb  # 贴边屏蔽顺手记: {日: [[日局部信号根, 方向], ...]}
        return out
    finally:
        for _k, _v in _saved.items():
            if _v is None:
                _os.environ.pop(_k, None)
            else:
                _os.environ[_k] = _v

# ================= 节渲染 (研究 build_html.py 单日版) =================

_SECTION_CSS = """
#hamaSec{max-width:1150px;margin:14px auto;padding:0 8px;font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;color:#111}
#hamaSec .hamaTitle{font-size:15px;font-weight:bold;margin:2px 0 4px}
#hamaInfo{font-size:13px;margin:6px 0;line-height:1.5}
#hamaTrades{font-size:12.5px;margin-top:6px;line-height:1.65;color:#222}
#hamaCh{width:100%;height:640px}
#hamaSec .leg{font-size:12px;color:#555}
"""

_RENDER_JS = """
(function(){
  var dd = HAMA_DAY;
  var chart = echarts.init(document.getElementById('hamaCh'));
  var n = dd.bars.length;
  var xs = dd.bars.map(function(b){ return b[0]; });
  var close = dd.bars.map(function(b){ return b[4]; });
  var areas = [];
  dd.trades.forEach(function(t){ var al = Math.min(0.40, 0.05 + Math.abs(t.r) * 0.0075).toFixed(2);
    areas.push([{xAxis: t.eb, itemStyle: {color: t.r >= 0 ? 'rgba(22,163,74,' + al + ')' : 'rgba(220,38,38,' + al + ')'}}, {xAxis: t.xb}]); });
  var marks = [], xmarks = [];
  dd.trades.forEach(function(t){
    var isRev = t.src === 'REV' || t.src === 'REVF';
    var isCtr = !!t.ctr0;
    marks.push({coord: [t.trig, close[t.trig]], symbol: 'circle', symbolSize: 17,
      itemStyle: {color: t.dir === 1 ? '#16a34a' : '#dc2626', borderColor: isCtr ? '#3b82f6' : (isRev ? '#111' : '#fff'), borderWidth: isCtr ? 3 : (isRev ? 2.6 : 1.2)},
      label: {show: true, formatter: t.dir === 1 ? 'C' : 'P', color: '#fff', fontSize: 10, fontWeight: 700}});
    xmarks.push({coord: [t.xs, close[t.xs]], symbol: 'circle', symbolSize: 14,
      itemStyle: {color: '#6b7280', borderColor: '#fff', borderWidth: 1.2},
      label: {show: true, formatter: '平', color: '#fff', fontSize: 9}});
  });
  var qmarks = [], qxmarks = [];
  dd.trades.forEach(function(t){
    var isRevQ = t.src === 'REV' || t.src === 'REVF';
    var isCtrQ = !!t.ctr0;
    qmarks.push({coord: [t.trig, dd.hist[t.trig]], symbol: 'circle', symbolSize: 15,
      itemStyle: {color: t.dir === 1 ? '#16a34a' : '#dc2626', borderColor: isCtrQ ? '#3b82f6' : (isRevQ ? '#111' : '#fff'), borderWidth: isCtrQ ? 3 : (isRevQ ? 2.4 : 1.2)},
      label: {show: true, formatter: t.dir === 1 ? 'C' : 'P', color: '#fff', fontSize: 9, fontWeight: 700}});
    qxmarks.push({coord: [t.xs, dd.hist[t.xs]], symbol: 'circle', symbolSize: 12,
      itemStyle: {color: '#6b7280', borderColor: '#fff', borderWidth: 1.2},
      label: {show: true, formatter: '平', color: '#fff', fontSize: 8}});
  });
  function chanSeries(mahK, malK, stK, width, fillA) {
    var out = [];
    var cols = {1: '#089981', '-1': '#f23645', 0: '#9ca3af'};
    var s0 = 0;
    var rns = [];
    for (var i = 1; i <= n; i++) {
      if (i === n || dd[stK][i] !== dd[stK][s0]) { rns.push([s0, i - 1, dd[stK][s0]]); s0 = i; }
    }
    rns.forEach(function(run){ var a = run[0], b = run[1], sv = run[2];
      var ext = Math.min(b + 1, n - 1);
      var dH = dd.bars.map(function(b2, i){ return (i >= a && i <= ext) ? dd[mahK][i] : null; });
      var dL = dd.bars.map(function(b2, i){ return (i >= a && i <= ext) ? dd[malK][i] : null; });
      out.push({type: 'line', data: dH, symbol: 'none', lineStyle: {width: width, color: cols[sv]}, itemStyle: {color: cols[sv]}, xAxisIndex: 0, yAxisIndex: 0, silent: true});
      out.push({type: 'line', data: dL, symbol: 'none', lineStyle: {width: width, color: cols[sv]}, itemStyle: {color: cols[sv]}, xAxisIndex: 0, yAxisIndex: 0, silent: true});
      if (fillA > 0 && sv !== 0) {
        var base = dd.bars.map(function(b2, i){ return (i >= a && i <= b) ? dd[malK][i] : null; });
        var delt = dd.bars.map(function(b2, i){ return (i >= a && i <= b && dd[mahK][i] !== null) ? +(dd[mahK][i] - dd[malK][i]).toFixed(2) : null; });
        var stk = 'f' + mahK + a;
        out.push({type: 'line', data: base, stack: stk, symbol: 'none', lineStyle: {width: 0}, xAxisIndex: 0, yAxisIndex: 0, silent: true});
        out.push({type: 'line', data: delt, stack: stk, symbol: 'none', lineStyle: {width: 0}, areaStyle: {color: sv === 1 ? 'rgba(8,153,129,0.10)' : 'rgba(242,54,69,0.10)'}, xAxisIndex: 0, yAxisIndex: 0, silent: true});
      }
    });
    return out;
  }
  var sslSeries = chanSeries('ssl_mah', 'ssl_mal', 'ssl_st', 1.6, 0.10);
  var SHADE_C = {0: '#facc15', 1: '#66d95e', 2: '#2fbf2f', 3: '#00b300', '-1': '#ff8c42', '-2': '#ff4020', '-3': '#ff0000'};
  var hamaSeries = [];
  function pushHama(lineK, shadeK, width, nm) {
    var s = 0;
    var shadeRuns = [];
    for (var i = 1; i <= n; i++) {
      if (i === n || dd[shadeK][i] !== dd[shadeK][s]) { shadeRuns.push([s, i - 1, dd[shadeK][s]]); s = i; }
    }
    shadeRuns.forEach(function(run){ var a = run[0], b = run[1], sv = run[2];
      var data = dd.bars.map(function(b2, i){ return (i >= a && i <= Math.min(b + 1, n - 1)) ? dd[lineK][i] : null; });
      hamaSeries.push({name: nm, type: 'line', data: data, symbol: 'none',
        lineStyle: {width: width, color: SHADE_C[sv]}, itemStyle: {color: SHADE_C[sv]},
        xAxisIndex: 0, yAxisIndex: 0, silent: true});
    });
  }
  pushHama('hama', 'hama_shade', 2.6, 'HAMA');
  pushHama('hama3_line', 'hama3_shade', 1.6, 'HAMA3');
  var qqe = dd.bars.map(function(b, i){ return {value: dd.hist[i], itemStyle: {color: dd.qcol[i] === 1 ? '#2563eb' : (dd.qcol[i] === -1 ? '#dc2626' : '#9ca3af')}}; });
  // 悬浮窗浮盈四数 (与研究页同一算法, 2026-11-29 user 令): 每笔单从开仓根起逐根收盘算浮盈
  // (统一公式 9.88Δ + 0.311Δ², -100 口径), 盈利峰值/亏损峰值 = 开仓以来最高/最低浮盈;
  // 出场根用实际平仓价收尾。回吐比例 = (峰值-当前)/峰值, 峰值<=0 不定义;
  // 回弹比例 = (当前-亏损峰值)/|亏损峰值|, 亏损峰值>=0 不定义。只作显示。
  function roiJ(dir, ep, xp) { var dd = dir * (xp - ep); if (dd < 0) dd = Math.max(dd, -9.88 / (2 * 0.311)); var r = 9.88 * dd + 0.311 * dd * dd; return Math.max(r, -100.0); }
  var pkArr = new Array(n).fill(null), curArr = new Array(n).fill(null), trArr = new Array(n).fill(null), gbRaw = new Array(n).fill(null), rbRaw = new Array(n).fill(null);
  dd.trades.forEach(function(t){
    var pk = -1e9, tr = 1e9;
    for (var i = t.eb; i <= t.xb && i < n; i++) {
      var px = i < t.xb ? close[i] : t.xp;
      var r = roiJ(t.dir, t.ep, px);
      if (r > pk) pk = r;
      if (r < tr) tr = r;
      curArr[i] = +r.toFixed(2); pkArr[i] = +pk.toFixed(2); trArr[i] = +tr.toFixed(2);
      gbRaw[i] = pk > 0 ? +((pk - r) / pk * 100).toFixed(1) : null;
      rbRaw[i] = tr < 0 ? +((r - tr) / -tr * 100).toFixed(1) : null;
    }
  });
  var RSN_CN = {DECAY: '衰减出场', DECAYF: '衰减加速出场', FWX: '开盘波加速出场', CTRX: '逆势衰减出场', D4: '连减4根出场', GREY: 'QQE转灰', FLIP: '新波反向', HB: '回补门槛平仓', BG: '背景破', SL: '止损', EOD: '日终平仓'};
  var ev = {};
  dd.trades.forEach(function(t){
    var srcTxt = t.src === 'REV' ? '衰减trigger·等确认' : (t.src === 'REVF' ? '衰减trigger·加速' : (t.src === 'HB' ? '回补进场' : (t.src === 'FWXR' ? '开盘快出·砍后重开' : (t.src === 'CTR' ? '逆势·' + (t.csub === 'F' ? '标准跟随' : (t.csub === 'DF' ? '衰减快速' : '衰减翻仓')) : '顺势凑齐'))));
    (ev[t.trig] = ev[t.trig] || []).push('开' + (t.dir === 1 ? ' Call' : ' Put') + ' · ' + srcTxt);
    (ev[t.xs] = ev[t.xs] || []).push('平仓 · ' + (RSN_CN[t.rsn] || t.rsn) + ' · 本笔 ' + (t.r >= 0 ? '+' : '') + t.r.toFixed(2) + '%' + (t.conv ? ' · 中途转顺势单' : ''));
  });
  chart.setOption({
    animation: false,
    axisPointer: {link: [{xAxisIndex: 'all'}]},
    tooltip: {trigger: 'axis', axisPointer: {type: 'cross'},
      formatter: function(ps){
        var i = ps[0].dataIndex;
        var col = dd.qcol[i] === 1 ? '蓝' : (dd.qcol[i] === -1 ? '红' : '灰');
        var bg = dd.bg[i] === 1 ? '多头背景' : (dd.bg[i] === -1 ? '空头背景' : '无背景');
        return xs[i] + ' 收 ' + close[i].toFixed(2) + '<br>SSL ' + (dd.ssl_st[i] === 1 ? '绿' : (dd.ssl_st[i] === -1 ? '红' : '-')) +
          ' · HAMA ' + (dd.hama_col[i] === 1 ? '绿' : (dd.hama_col[i] === -1 ? '红' : '黄')) +
          ' · HAMA3 ' + (dd.hama3[i] === 1 ? '绿' : (dd.hama3[i] === -1 ? '红' : '黄')) +
          '<br>QQE ' + dd.hist[i].toFixed(1) + ' ' + col + '<br>' + bg +
          (curArr[i] !== null ? '<br>当前浮盈 ' + curArr[i].toFixed(1) + '%' +
            '<br>盈利峰值 ' + pkArr[i].toFixed(1) + '%' +
            '<br>回吐比例 ' + (gbRaw[i] !== null ? gbRaw[i].toFixed(1) + '%' : '-') +
            '<br>亏损峰值 ' + trArr[i].toFixed(1) + '%' +
            '<br>回弹比例 ' + (rbRaw[i] !== null ? rbRaw[i].toFixed(1) + '%' : '-') : '') +
          (ev[i] ? '<br><b>' + ev[i].join('</b><br><b>') + '</b>' : '');
      }},
    grid: [{left: 52, right: 14, top: 26, height: '62%'}, {left: 52, right: 14, top: '74%', height: '18%'}],
    xAxis: [{type: 'category', data: xs, gridIndex: 0, axisLabel: {interval: 29}},
            {type: 'category', data: xs, gridIndex: 1, axisLabel: {show: false}, tooltip: {show: true}}],
    yAxis: [{scale: true, gridIndex: 0}, {gridIndex: 1, splitLine: {show: false}}],
    dataZoom: [{type: 'inside', xAxisIndex: [0, 1]}],
    series: [
      {name: 'SPY', type: 'line', data: close, symbol: 'none', lineStyle: {width: 1.4, color: '#111'}, xAxisIndex: 0, yAxisIndex: 0,
       markArea: {silent: true, data: areas}, markPoint: {data: marks.concat(xmarks), tooltip: {show: false}}}
    ].concat(sslSeries).concat(hamaSeries).concat([
      {name: 'QQE', type: 'bar', data: qqe, xAxisIndex: 1, yAxisIndex: 1,
       markPoint: {data: qmarks.concat(qxmarks), tooltip: {show: false}}}
    ])
  }, true);
  var win = dd.trades.filter(function(t){ return t.r > 0; }).length;
  document.getElementById('hamaInfo').innerHTML =
    '<b>' + HAMA_DATE + '</b> | ' + dd.n + ' 单 · 胜 ' + win + ' 负 ' + (dd.n - win) +
    ' · 当日收益率 <b>' + (dd.sum >= 0 ? '+' : '') + dd.sum.toFixed(2) + '%</b> (逐笔相加, 非复利)' +
    ' <span class="leg">| 底纹: 每笔单开仓→平仓段, 绿=赚 红=亏, 深浅随盈亏幅度 · SSL: SMA200通道, 两线同为状态色 (绿=多头/红=空头) + 中间淡填充 · 粗线=HAMA 1m均线, 细线=HAMA 3m均线 (均 WMA55(hl2), NSDT渐变染色: 翻转根黄, 之后由浅到深) · 圈: 绿C/红P=触发根, 灰平=出场根 (价格图与QQE图同步画) · 黑边圈=QQE衰减trigger反转进场 · 蓝边圈=逆势单 (背景不允许顺势时按QQE信号开) · 进场背景: SSL+HAMA1m同向且HAMA3m不反向 (HAMA3黄色不卡进场) · 结算: 30%杠杆真0DTE口径</span>';
  document.getElementById('hamaTrades').innerHTML = dd.trades.map(function(t){
    return xs[t.trig] + ' 触发 → ' + xs[t.eb] + ' 开' + (t.dir === 1 ? ' Call' : ' Put') + ' @' + t.ep.toFixed(2) +
    ' → ' + xs[t.xb] + ' 平 @' + t.xp.toFixed(2) + ' <b>' + (t.r >= 0 ? '+' : '') + t.r.toFixed(2) + '%</b> (' + t.rsn + (t.src === 'HB' ? ', 回补进场' : (t.src === 'CTR' ? ', 逆势' + (t.csub === 'F' ? '·跟随' : (t.csub === 'DF' ? '·衰减快速' : '·衰减翻仓')) + (t.flipborn ? '·同根翻' : '') : (t.src === 'FWXR' ? ', 开盘快出重开' : (t.src && t.src !== 'STD' ? ', 衰减trigger' + (t.src === 'REVF' ? '·加速' : '') : '')))) + (t.conv ? ', 中途转顺势单' : '') + ', 止损位 ' + t.stop.toFixed(2) + ')';
  }).join('<br>');
})();
"""


def _adapt_days(frame, champ, only_day=None):
    """引擎输出 (冠军流, 一遍) -> 日页载荷: 补 atr (去跳空 Wilder,
    overlay 同构造)、WER10/蓝段延续/箱子 (与引擎贴边检验同口径, 供
    前端画禁开区)、贴边过滤 ✖ (引擎顺手记: 冠军流自带 blue_blocked,
    进场路被贴边折叠拦下时当场记的信号根+方向), 并叠冠军全栈 (条件
    补仓 4 号格 + 大柱留一手例外 + 双层头部 + 顺势午间止盈, 与研究
    champ_stack 逐项同参) 算每笔全栈收益/事件与当日三杠杆逐笔合计。"""
    from hama_overlay import (overlay_trade_both, ELParams, GBParams,
                              make_gamma_roi)
    O = frame["open"].to_numpy(float); H = frame["high"].to_numpy(float)
    L = frame["low"].to_numpy(float); C = frame["close"].to_numpy(float)
    DSTR = frame["dstr"].to_numpy(); HM = frame["hm"].to_numpy()
    N = len(frame)
    day_idx = {d: np.where(DSTR == d)[0] for d in sorted(set(DSTR.tolist()))}
    # 去跳空 ATR (overlay 口径) 与原始 ATR (贴边/禁开区口径), 均 Wilder 14
    _pc = np.empty(N); _pc[0] = C[0]; _pc[1:] = C[:-1]
    TR = np.maximum(H - L, np.maximum(np.abs(H - _pc), np.abs(L - _pc)))
    TR[0] = H[0] - L[0]
    _TRG = TR.copy()
    for i in range(1, N):
        if DSTR[i] != DSTR[i - 1]:
            _TRG[i] = max(H[i] - L[i], abs(H[i] - O[i]), abs(L[i] - O[i]))
    atr_gb = np.zeros(N); _a = float(_TRG[:14].mean())
    for i in range(N):
        _a = _TRG[i] if i == 0 else (_a * 13 + _TRG[i]) / 14
        atr_gb[i] = _a
    atr1m = np.zeros(N); _a = float(TR[:14].mean())
    for i in range(N):
        _a = TR[i] if i == 0 else (_a * 13 + TR[i]) / 14
        atr1m[i] = _a
    # WER10 / 原始蓝段 / 延续蓝段 / 箱子 (与 _sim_engine 内 BLUE 块同构造)
    _dcb = np.diff(C, prepend=C[0]); _dcb[0] = 0.0
    WER10 = np.full(N, np.nan)
    if N > 10:
        from numpy.lib.stride_tricks import sliding_window_view as _swvb
        _winb = _swvb(_dcb, 10)
        _wn = 0.98 ** np.arange(9, -1, -1, dtype=float)
        _wd = 0.96 ** np.arange(9, -1, -1, dtype=float)
        _num = np.abs(_winb @ _wn); _den = np.abs(_winb) @ _wd
        _vals = np.where(_den > 0, _num / np.where(_den > 0, _den, 1.0), 0.0)
        WER10[10:] = _vals[1:]
    _lowb = (WER10 < 0.55)
    BLUE_RAW = np.zeros(N, dtype=bool)
    BLUE_EXT = np.zeros(N, dtype=bool)
    BOX_HI = np.full(N, np.nan); BOX_LO = np.full(N, np.nan)
    for _d, _idxs in day_idx.items():
        _s0 = int(_idxs[0])
        _cs = np.cumsum(np.insert(_lowb[_idxs].astype(float), 0, 0.0))
        for _k, _i in enumerate(_idxs):
            _a2 = max(0, _k - 9)
            BLUE_RAW[_i] = bool(_lowb[_i]) and (_cs[_k + 1] - _cs[_a2]) >= 4
        _csr = np.cumsum(np.insert(BLUE_RAW[_idxs].astype(float), 0, 0.0))
        for _k, _i in enumerate(_idxs):
            _a2 = max(0, _k - 9)
            BLUE_EXT[_i] = (_csr[_k + 1] - _csr[_a2]) >= 1
            _b = max(_s0, _i - 25)
            if _i - _b >= 5:
                BOX_HI[_i] = float(np.max(H[_b:_i]))
                BOX_LO[_i] = float(np.min(L[_b:_i]))

    # ---- 冠军全栈 (与研究 champ_stack.py 逐项同参) ----
    EL_DEF = ELParams(gate=4.0, op_s=4, mode="rebound", re_pct=40.0,
                      re_k=1.0, re_on=False, re_cap=55.0)
    GB_DEF = GBParams(gate=7, fix=1.0, pct=10, re_k=1.0, win_on=True,
                      win_s=3, win_e=99)
    GB_TREND = GBParams(gate=11, fix=1.0, pct=5, re_k=1.0, win_on=False,
                        win_s=3, win_e=99)
    Q0, G, W = 0.10, 1.0, 10
    BIG_RNG, BIG_SHARE, BIG_LVL, BIG_D = 1.2, 0.6, 0.20, 0.5
    ROI30 = make_gamma_roi(30.0, 2.4)
    ROI20 = make_gamma_roi(20.0, 2.4 * (20 / 30) ** 2)
    ROI10 = make_gamma_roi(10.0, 2.4 * (10 / 30) ** 2)

    def _build_of(t, cl, at, op, hi, lo):
        if t["eb"] >= W:
            return None
        ab = None
        for i in range(t["eb"], t["xb"]):
            if at[i] and t["dir"] * (cl[i] - t["ep"]) >= G * at[i] \
                    and i + 1 < t["xb"]:
                ab = i + 1
                break
        if ab is None:
            return (Q0, None, None)
        s = ab - 1
        rng = hi[s] - lo[s]
        body = abs(cl[s] - op[s])
        if rng >= BIG_RNG and body >= BIG_SHARE * rng:
            ab2 = None
            for i in range(s + 1, t["xb"]):
                if at[i] and t["dir"] * (cl[i] - cl[s]) >= BIG_D * at[i] \
                        and i + 1 < t["xb"]:
                    ab2 = i + 1
                    break
            tr2 = [(ab, float(op[ab]), BIG_LVL - Q0)]
            if ab2 is not None:
                tr2.append((ab2, float(op[ab2]), 1.0 - BIG_LVL))
            return (Q0, tr2)
        return (Q0, ab, float(op[ab]))

    def _obtH(t, cl, at, nxt, roi, **kw):
        kw.setdefault("el_re_pct_pm", 30.0)
        if not t.get("ctr0") and 180 <= t["eb"] < 330:
            kw.update(gb=GB_TREND, gb_on=True, gb_atr_max=None,
                      gb_gate_m=None, gb_gate_cut=None, gb_mid_gi=None,
                      gb_mx_m=None, gb_until=None, conv_refill=False,
                      gb_gate_atr_pm=None)
        return overlay_trade_both(t, cl, at, nxt, roi, **kw)

    def _stack_call(t, cl, at, nxt, roi, ebd):
        return _obtH(t, cl, at, nxt, roi, gb=GB_DEF, gb_sell_frac=1.0,
                     gb_tranches=((1.0, 1.0),), gb_atr_max=0.4,
                     gb_gate_m=0.65, gb_gate_cut=60,
                     gb_mid_gi=t.get("mid_gi"), gb_mx_m=0.6,
                     el=EL_DEF, el_cut_frac=1.0, gb_on=bool(t.get("ctr0")),
                     gb_until=t.get("conv_gi"), conv_refill=True,
                     gb_gate_atr_pm=2.75, el_gate_atr_pm=1.25,
                     el_conv_refill=True, el_conv_bar=t.get("mid_gi"),
                     entry_build=ebd)

    days = champ["days"]
    for d, dd in days.items():
        ii = day_idx[d]
        i0 = int(ii[0])
        nb = len(dd["bars"])
        # 贴边过滤 ✖: 引擎顺手记 (冠军流自带 blue_blocked, 一遍跑当场记)
        lst = [{"i": int(_bi), "dir": int(_bd)}
               for _bi, _bd in champ.get("blue_blocked", {}).get(d, [])]
        dd["edgeblk"] = lst
        dd["atr"] = [round(float(atr_gb[i]), 4) for i in ii]
        dd["wer"] = [None if np.isnan(WER10[i])
                     else round(float(WER10[i]), 3) for i in ii]
        dd["bluex"] = [int(BLUE_EXT[i]) for i in ii]
        rhi = [None] * nb; rlo = [None] * nb; ratr = [None] * nb
        for k in range(150, min(330, nb)):
            gi = int(ii[k])
            if not np.isnan(BOX_HI[gi]):
                rhi[k] = round(float(BOX_HI[gi]), 2)
                rlo[k] = round(float(BOX_LO[gi]), 2)
                ratr[k] = round(float(atr1m[gi]), 3)
        dd["rhi"] = rhi; dd["rlo"] = rlo; dd["ratr"] = ratr
        dd["events"] = []
        if only_day is not None and d != only_day:
            continue
        # 全栈逐笔
        cl = [b[4] for b in dd["bars"]]
        op = [b[1] for b in dd["bars"]]
        hi = [b[2] for b in dd["bars"]]
        lo = [b[3] for b in dd["bars"]]
        at = [float(atr_gb[i]) for i in ii]
        ssl, hc = dd["ssl_st"], dd["hama_col"]
        tr = dd["trades"]
        for t in tr:
            fb = None
            if t.get("ctr0"):
                for i in range(t["eb"], t["xs"] + 1):
                    if ssl[i] == t["dir"] and hc[i] == t["dir"]:
                        fb = i
                        break
            t["mid_gi"] = fb
        bas = {10: 0.0, 20: 0.0, 30: 0.0}
        stk = {10: 0.0, 20: 0.0, 30: 0.0}
        for j, t in enumerate(tr):
            nxt = tr[j + 1]["trig"] if j + 1 < len(tr) else None
            ebd = _build_of(t, cl, at, op, hi, lo)
            rf30, ev = _stack_call(t, cl, at, nxt, ROI30, ebd)
            rf20, _ = _stack_call(t, cl, at, nxt, ROI20, ebd)
            rf10, _ = _stack_call(t, cl, at, nxt, ROI10, ebd)
            t["rf"] = round(rf30, 2)
            t["ev"] = [[int(b), k, round(float(px), 2), round(float(fr), 4)]
                       for (b, k, _x, px, fr) in ev]
            if ebd is None:
                t["bq"] = 1.0; t["bb"] = None; t["bp"] = None
                t["bt"] = None; t["bx"] = None
            elif ebd[1] is None:
                t["bq"] = ebd[0]; t["bb"] = None; t["bp"] = None
                t["bt"] = None; t["bx"] = None
            elif isinstance(ebd[1], list):
                t["bq"] = ebd[0]
                t["bt"] = [[int(b), round(float(p), 2), round(float(f), 4)]
                           for (b, p, f) in ebd[1]]
                t["bb"] = int(ebd[1][0][0]); t["bp"] = round(float(ebd[1][0][1]), 2)
                t["bx"] = int(ebd[1][0][0]) - 1
            else:
                t["bq"] = ebd[0]; t["bb"] = int(ebd[1])
                t["bp"] = round(float(ebd[2]), 2)
                t["bt"] = None; t["bx"] = None
            for _L, _rfn in ((10, ROI10), (20, ROI20), (30, ROI30)):
                bas[_L] += _rfn(t["dir"], t["ep"], t["xp"])
            stk[10] += rf10; stk[20] += rf20; stk[30] += rf30
        dd["bas"] = {str(k): round(v, 2) for k, v in bas.items()}
        dd["stk"] = {str(k): round(v, 2) for k, v in stk.items()}
    return days


def day_payload(day_str, today_bars=None):
    """当日 hama 载荷 (返回 (payload, err))。全帧只跑一遍冠军流
    (贴边屏蔽标记由引擎顺手记)、按日切片, 备忘在进程内 (同帧同日不重跑)。"""
    try:
        key = (day_str, today_bars is None)
        if key not in _MEMO:
            frame = _load_frame(day_str, today_bars=today_bars)
            _champ = _sim_engine(frame, blue=True)
            _days = _adapt_days(frame, _champ, only_day=day_str)
            _MEMO.clear()
            _MEMO[key] = _days
        days = _MEMO[key]
        if day_str not in days:
            return None, f"hama 无该日数据: {day_str}"
        return days[day_str], None
    except Exception as e:  # noqa: BLE001 - gen 侧据此标注该节失败
        import traceback
        traceback.print_exc()
        return None, f"{type(e).__name__}: {e}"


def render_section(day_str, payload, err=None):
    """hama 节整块 HTML (自包含 div + script, 插在 </body> 前)。
    payload 为 None 时按 gen 惯例给可见错误标注 (不静默回退)。"""
    if payload is None:
        return ('<div id="hamaSec"><style>' + _SECTION_CSS + '</style>'
                '<div class="hamaTitle">hama</div>'
                '<div style="color:#dc2626;font-size:13px">hama 计算失败: '
                + str(err) + '</div></div>')
    data = json.dumps(payload, ensure_ascii=False,
                      default=lambda x: float(x)
                      if isinstance(x, np.floating) else int(x))
    return ('<div id="hamaSec"><style>' + _SECTION_CSS + '</style>'
            '<div class="hamaTitle">hama</div>'
            '<div id="hamaInfo"></div>'
            '<div id="hamaCh"></div>'
            '<div id="hamaTrades"></div></div>'
            '<script>const HAMA_DATE = ' + json.dumps(day_str) + ';\n'
            'const HAMA_DAY = ' + data + ';\n'
            + _RENDER_JS + '</script>')
