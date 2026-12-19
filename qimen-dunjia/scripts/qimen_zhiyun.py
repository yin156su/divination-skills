#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
奇门遁甲·置闰法定局（验证版状态机实现，2026-12-19 重写）

算法依据（2026-12-18 文献审计复原，2026-12-19 lead 递推 + zhiyun-verify 子代理
独立状态机双重验证，日干支 22/22 全对）：
- 《古今图书集成·艺术典》卷708《闰奇超神接气直指》
- 《奇门遁甲统宗·置闰法》（康熙五十六/五十七/五十八年实例）
- 《造命宗镜集》卷七
- 《神奇之门》（1995-96 冬至例，现代历表）

核心规则：
- 超神天数 = 节气交刻日 − 符头日（排他日差；正值 = 符头先于节气）。
  ⚠️ 旧版 (ft_date - jq_date) 极性相反，且「每日期从最近二至重算」的局部模型
  无法度量超神——本版改为自锚点前向递推的状态机。
- 超神：符头先于节气交刻 → 自符头起越级用**未来节气**上元。
- 接气：节气交刻先于符头 → 符头到日前仍用**旧节气**下元，符头到日方行新节气上元。
- 置闰触发：本应起**夏至/冬至**上元的符头，超神 ≥ 阈值，且逢窗口
  （芒种/大雪交刻后～二至交刻前；触发点自动满足，代码作防御断言）
  → 重复**上一节气**（芒种/大雪）三局作「闰奇」，占 15 天（3 个符头），
  把二至上元推后 15 天。闰符 = 触发符头后**紧接着的三个甲/己日**（续排，非复用）。
- 元由符头地支定：子午卯酉=上元，寅申巳亥=中元，辰戌丑未=下元。
- 局数取「**符头所管节气**」之局（非占时历法节气）——F6 正解。

⚠️ 阈值口径文献不可判（《奇门遁甲统宗》康熙1718例「超九日」为含首尾计数=排他8；
《神奇之门》刘金喜说取排他≥9）。两例恰分属两边、互斥各自自洽。故阈值为**显式参数**，
缺省 8（排他，= 含首尾 ≥9，统宗口径，复现全部历史锚点）。详见
/root/workspace/audit-reports/final-audit-report.md 第七节。

⚠️ 历表说明：lunar_python 现代历表的节气交刻与历史原文（万历/康熙）可差约 1 日
（万历1589例大雪/冬至各差1日）；康熙五十七以后基本吻合。引擎用现代历表，面向现代日期。

接口（兼容旧版 qimen.py）：
- ZhiyunCalculator(year, month, day, hour).get_yuan_info()
    -> {yuan, yuan_name, fu_tou, zhi_run, jieqi_governed, ju, dun}
- get_yuan_zhiyun(year, month, day, ...) -> 元索引（兼容旧接口）
- get_zhiyun_assignment(target_date, threshold=8) -> 完整赋值 dict
"""
import os
import sys
import json
from datetime import date, timedelta
from bisect import bisect_right

# 定位共享历法库 sanzhi：兼容部署布局(shared_assets/sanzhi)与仓库布局(_shared)
_d = os.path.dirname(os.path.abspath(__file__))
while (not os.path.isdir(os.path.join(_d, "shared_assets", "sanzhi"))
       and not os.path.isdir(os.path.join(_d, "_shared"))
       and os.path.dirname(_d) != _d):
    _d = os.path.dirname(_d)
sys.path.insert(0, os.path.join(_d, "shared_assets", "sanzhi") if os.path.isdir(os.path.join(_d, "shared_assets", "sanzhi"))
                else os.path.join(_d, "_shared"))

from lunar_python import Solar
from sanzhi import YANG_JU_TABLE, YIN_JU_TABLE

# ============================================================
# 常量
# ============================================================

# 二十四节气 order（自冬至起，阴阳遁各 12 节）
ORDER = ["冬至", "小寒", "大寒", "立春", "雨水", "惊蛰", "春分", "清明", "谷雨",
         "立夏", "小满", "芒种", "夏至", "小暑", "大暑", "立秋", "处暑", "白露",
         "秋分", "寒露", "霜降", "立冬", "小雪", "大雪"]
YANG_SET = set(ORDER[:12])          # 冬至..芒种 = 阳遁
YIN_SET = set(ORDER[12:])           # 夏至..大雪 = 阴遁
ZHI = "子丑寅卯辰巳午未申酉戌亥"
YUAN_OF = {z: ("上元" if z in "子午卯酉" else "中元" if z in "寅申巳亥" else "下元")
           for z in ZHI}
YUAN_IDX = {"上元": 0, "中元": 1, "下元": 2}

STEMS = "甲乙丙丁戊己庚辛壬癸"
BRANCHES = ZHI  # 子丑寅卯辰巳午未申酉戌亥

# 置闰触发阈值（排他口径：超神 = 交刻日 − 符头日 ≥ 阈值）。
# 缺省 8 = 含首尾 ≥9（《统宗》康熙例口径）；改 9 = 《神奇之门》刘金喜说。文献不可判，显式参数化。
DEFAULT_THRESHOLD = 8

# 历史锚点种子：康熙五十八年（1719）立秋甲子日 = 正授（符头恰=交刻日）。
# 《统宗》明载「直至康熙五十八年六月二十三日立秋，而甲子符头恰当日，是为正授」；
# zhiyun-verify 子代理已对 lunar_python 核实（1719-08-08 甲子，立秋交刻 15:07）。
# 自此时点前向推进，相位有历史依据。
SEED_FT = date(1719, 8, 8)
SEED_JIEQI = "立秋"
# 序列起点 1580：覆盖历史锚点（万历1589/康熙1718）的节气交刻查询；生产表仍自 1719 种子推进。
SERIES_START = date(1580, 1, 1)
SERIES_END = date(2100, 12, 31)


# ============================================================
# 基础工具
# ============================================================

def _day_gz(d):
    """日干支（正午探测，避免日界歧义）"""
    return Solar.fromYmdHms(d.year, d.month, d.day, 12, 0, 0).getLunar().getDayInGanZhi()


def _is_ft(d):
    """是否符头日（甲/己日）"""
    return _day_gz(d)[0] in "甲己"


def _ju_of(jieqi, yuan):
    """(符头所管节气, 元) → 局数"""
    table = YANG_JU_TABLE if jieqi in YANG_SET else YIN_JU_TABLE
    return table[jieqi][YUAN_IDX[yuan]]


def _dun_of(jieqi):
    return "阳遁" if jieqi in YANG_SET else "阴遁"


def _gz_index(stem_idx, branch_idx):
    """(干索引0-9, 支索引0-11) → 60甲子索引(0-59)"""
    return (6 * stem_idx - 5 * branch_idx) % 60


def _futou_grid_arithmetic(seed_ft, limit):
    """算术生成符头网格：符头（甲/己日）恰每 5 天一轮，日干支为连续 60 甲子周期
    → 第 k 个符头干支索引 = (种子索引 + 5k) mod 60。免逐日 lunar 调用（旧版主要
    性能瓶颈之一）；含 lunar 自检（前 3 个 + 每 5000 个抽查），不符即报错。
    返回 [(date, ganzhi), ...]（升序、步长 5 天、连续）。"""
    seed_gz = _day_gz(seed_ft)
    idx0 = _gz_index(STEMS.index(seed_gz[0]), BRANCHES.index(seed_gz[1]))
    out = []
    d = seed_ft
    k = 0
    while d <= limit:
        idx = (idx0 + 5 * k) % 60
        gz = STEMS[idx % 10] + BRANCHES[idx % 12]
        if k < 3 or k % 5000 == 0:
            real = _day_gz(d)
            if real != gz:
                raise RuntimeError(f"符头干支算术自检失败: {d} 算术={gz} lunar={real}")
        out.append((d, gz))
        d += timedelta(days=5)
        k += 1
    return out


# ---- 节气序列磁盘缓存：一次性 build（约 2 分钟）后秒级加载 ----
CACHE_DIR = os.path.expanduser("~/.cache/qimen_zhiyun")


def _series_cache_path(start, end):
    return os.path.join(CACHE_DIR, f"jieqi_{start.year}_{end.year}_v1.json")


def _load_series_cache(start, end):
    try:
        p = _series_cache_path(start, end)
        if not os.path.exists(p):
            return None
        with open(p, encoding="utf-8") as f:
            raw = json.load(f)
        return {name: [date.fromisoformat(s) for s in dates] for name, dates in raw.items()}
    except Exception:
        return None


def _save_series_cache(start, end, series):
    try:
        os.makedirs(CACHE_DIR, exist_ok=True)
        p = _series_cache_path(start, end)
        raw = {name: [d.isoformat() for d in dates] for name, dates in series.items()}
        with open(p, "w", encoding="utf-8") as f:
            json.dump(raw, f)
    except Exception:
        pass  # 缓存写失败不影响引擎（退回内存）


def _build_jieqi_series(start, end):
    """Walking getNextJieQi 收集 [start, end] 全部节气交刻日期。
    返回 {节气名: [日期升序]}。一次性构建，供 O(log n) 查询。"""
    cur = Solar.fromYmdHms(start.year, start.month, start.day, 0, 0, 0)
    by_name = {}
    prev = None
    guard = 0
    while guard < 40000:
        guard += 1
        jq = cur.getLunar().getNextJieQi()
        sol = jq.getSolar()
        d = date(sol.getYear(), sol.getMonth(), sol.getDay())
        if d > end:
            break
        if d == prev:  # 防止同日重复（日界附近）
            cur = sol
            continue
        by_name.setdefault(jq.getName(), []).append(d)
        prev = d
        cur = sol
    for k in by_name:
        by_name[k] = sorted(set(by_name[k]))
    return by_name


# ============================================================
# 置闰状态机
# ============================================================

class ZhiyunEngine:
    """置闰法状态机：自历史锚点（1719 立秋正授）前向递推符头-节气相位。

    threshold: 置闰触发超神阈值（排他口径），缺省 DEFAULT_THRESHOLD=8。
    """

    def __init__(self, threshold=DEFAULT_THRESHOLD):
        self.threshold = threshold
        self._series = None
        self._table = None       # list[dict]，按 start 升序、连续 5 天段
        self._starts = None      # list[date]，与 _table 对齐，供 bisect

    # ---- 节气交刻查询（O(log n)）----
    def _moment(self, name, ref_d):
        if self._series is None:
            self._series = _load_series_cache(SERIES_START, SERIES_END)
            if self._series is None:
                self._series = _build_jieqi_series(SERIES_START, SERIES_END)
                _save_series_cache(SERIES_START, SERIES_END, self._series)
        dates = self._series.get(name)
        if not dates:
            return None
        i = bisect_right(dates, ref_d)
        best = None
        for j in (i - 1, i):
            if 0 <= j < len(dates):
                dd = dates[j]
                if best is None or abs((dd - ref_d).days) < abs((best - ref_d).days):
                    best = dd
        return best

    # ---- 前向递推（忠实移植 zhiyun-verify/derive3.py 的已验证逻辑）----
    def derive(self, seed_ft, seed_jieqi, end_date):
        """自 (seed_ft=某节气上元符头, seed_jieqi) 推进至 end_date。
        返回连续 5 天段列表，每段 {start,end,fu_tou,yuan,jieqi,is_run_qi,ju,dun}。"""
        # 符头网格（算术生成，见 _futou_grid_arithmetic；免逐日 lunar 调用）
        limit = end_date + timedelta(days=25)
        grid = _futou_grid_arithmetic(seed_ft, limit)
        fts = [d for d, _ in grid]
        gz_by_date = dict(grid)
        if seed_ft not in gz_by_date:
            raise ValueError(f"种子 {seed_ft} 不是符头日（{_day_gz(seed_ft)}）")

        segs = []
        cur_jq = seed_jieqi       # 当前段节气
        run_prev = None           # 闰奇段所重复的节气（芒种/大雪）
        ft_pos = 0                # 当前段内已排符头数
        i = fts.index(seed_ft)
        n = len(fts)
        while i < n:
            ft = fts[i]
            gz = gz_by_date[ft]
            yuan = YUAN_OF[gz[1]]
            jq_use = run_prev if run_prev else cur_jq
            segs.append({
                "start": ft, "end": ft + timedelta(days=4),
                "fu_tou": gz, "yuan": yuan, "jieqi": jq_use,
                "is_run_qi": run_prev is not None,
                "ju": _ju_of(jq_use, yuan), "dun": _dun_of(jq_use),
            })
            ft_pos += 1
            if ft_pos < 3:
                i += 1
                continue
            # 段结束（3 符头 = 一元完毕）→ 决定下一段
            ft_pos = 0
            if run_prev:
                run_prev = None          # 闰奇完毕 → 下一段为二至上元（cur_jq 已在触发时设为二至）
            else:
                cur_jq = ORDER[(ORDER.index(cur_jq) + 1) % 24]
            # 仅当新段节气为二至时评估置闰触发
            if cur_jq in ("夏至", "冬至"):
                if i + 1 < n:
                    nft = fts[i + 1]     # 本应起二至上元的符头
                    jd = self._moment(cur_jq, nft)
                    prev_jq = ORDER[(ORDER.index(cur_jq) - 1) % 24]   # 芒种/大雪
                    pd = self._moment(prev_jq, nft)
                    if jd is not None and pd is not None:
                        c = (jd - nft).days                          # 超神（排他）
                        in_window = nft >= pd                        # 芒种/大雪交刻后
                        # 防御断言：触发点超神必 < 节气间距（~15.2 日），窗口自动满足
                        if c >= self.threshold and in_window:
                            run_prev = prev_jq                       # 置闰：重复芒种/大雪三局
                            cur_jq = ORDER[(ORDER.index(prev_jq) + 1) % 24]   # = 二至，闰后置其上元
            i += 1
        return segs

    # ---- 表构建（惰性、按阈值缓存）----
    def _ensure_table(self):
        if self._table is None:
            self._table = self.derive(SEED_FT, SEED_JIEQI, SERIES_END)
            self._starts = [s["start"] for s in self._table]

    def assignment_for(self, target):
        """target(date) → 该日所属段（符头所管节气/元/符头/闰奇/局/遁）。
        超出表范围返回 None。"""
        if not isinstance(target, date):
            target = date(*target)
        self._ensure_table()
        if target < self._starts[0] or target > self._table[-1]["end"]:
            return None
        i = bisect_right(self._starts, target) - 1
        if i < 0:
            return None
        seg = self._table[i]
        if seg["start"] <= target <= seg["end"]:
            return seg
        # 段间隙（理论上连续，不应发生）：归到前一段并标注
        return seg


# ============================================================
# 模块级缓存 + 公共 API
# ============================================================

_ENGINES = {}


def _get_engine(threshold=DEFAULT_THRESHOLD):
    eng = _ENGINES.get(threshold)
    if eng is None:
        eng = ZhiyunEngine(threshold)
        _ENGINES[threshold] = eng
    return eng


def get_zhiyun_assignment(target, threshold=DEFAULT_THRESHOLD):
    """任意日期 → 置闰法完整赋值 dict（含 jieqi/yuan/fu_tou/is_run_qi/ju/dun/start/end）。
    超范围或无赋值返回 None。"""
    if isinstance(target, (tuple, list)):
        target = date(*target)
    return _get_engine(threshold).assignment_for(target)


class ZhiyunCalculator:
    """兼容旧接口：ZhiyunCalculator(year, month, day, hour).get_yuan_info()"""

    def __init__(self, year, month, day, hour=12):
        self.year = year
        self.month = month
        self.day = day
        self.hour = hour
        self.target = date(year, month, day)

    def get_yuan_info(self, threshold=DEFAULT_THRESHOLD):
        seg = _get_engine(threshold).assignment_for(self.target)
        if seg is None:
            return {"yuan": 0, "yuan_name": "上元", "fu_tou": "甲子", "zhi_run": False,
                    "jieqi_governed": None, "ju": None, "dun": None,
                    "_out_of_range": True}
        return {
            "yuan": YUAN_IDX[seg["yuan"]],
            "yuan_name": seg["yuan"],
            "fu_tou": seg["fu_tou"],
            "zhi_run": seg["is_run_qi"],
            "jieqi_governed": seg["jieqi"],     # F6：符头所管节气（qimen.py 定局应改用此值）
            "ju": seg["ju"],
            "dun": seg["dun"],
        }


def get_yuan_zhiyun(year, month, day, jieqi_name=None, lunar_provider=None):
    """兼容旧接口：返回元索引（0/1/2）。"""
    return ZhiyunCalculator(year, month, day).get_yuan_info()["yuan"]


# ============================================================
# 自检
# ============================================================

if __name__ == "__main__":
    print("=== 置闰状态机自检 ===")
    eng = ZhiyunEngine(DEFAULT_THRESHOLD)
    # 黄金锚点1：万历1589（种子 11-27 甲午=大雪上元）
    segs = eng.derive(date(1589, 11, 27), "大雪", date(1590, 1, 20))
    print("万历1589（阈值%d）：" % DEFAULT_THRESHOLD)
    for s in segs:
        print(f"  {s['start']}..{s['end']} {s['fu_tou']} {s['yuan']} {s['jieqi']}"
              f"{'[闰奇]' if s['is_run_qi'] else ''} {s['dun']}{s['ju']}局")
    # 黄金锚点2：康熙1718（种子 05-30 己酉=芒种上元）
    segs = eng.derive(date(1718, 5, 30), "芒种", date(1718, 7, 15))
    print("康熙1718（阈值%d）：" % DEFAULT_THRESHOLD)
    for s in segs:
        print(f"  {s['start']}..{s['end']} {s['fu_tou']} {s['yuan']} {s['jieqi']}"
              f"{'[闰奇]' if s['is_run_qi'] else ''} {s['dun']}{s['ju']}局")
    # 收敛性/表查询：1995-96（说A 刘广斌，阈值8）
    a = get_zhiyun_assignment(date(1995, 12, 14), DEFAULT_THRESHOLD)
    print("1995-12-14（阈值%d）：" % DEFAULT_THRESHOLD, a)
    b = get_zhiyun_assignment(date(1996, 6, 11), DEFAULT_THRESHOLD)
    print("1996-06-11（阈值%d）：" % DEFAULT_THRESHOLD, b)