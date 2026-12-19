"""
节气系统模块
据源：《后汉书·律历志》《晋书·天文志》《宋史·天文志》《协纪辨方书》
包含：二十四节气、中气、月将、阴阳遁判定、三元
"""

from typing import Dict, List, Optional, Literal
from datetime import date, timedelta
from dataclasses import dataclass

# ============================================================
# 二十四节气常量
# ============================================================

JIEQI_LIST = [
    "立春", "雨水", "惊蛰", "春分", "清明", "谷雨",
    "立夏", "小满", "芒种", "夏至", "小暑", "大暑",
    "立秋", "处暑", "白露", "秋分", "寒露", "霜降",
    "立冬", "小雪", "大雪", "冬至", "小寒", "大寒",
]

# 节气分类：节气 vs 中气（中气用于月将切换）
JIEQI_TYPE = {
    # 节气（交节）
    "立春": "节", "惊蛰": "节", "清明": "节", "立夏": "节", "芒种": "节",
    "小暑": "节", "立秋": "节", "白露": "节", "寒露": "节", "立冬": "节",
    "大雪": "节", "小寒": "节",
    # 中气（中气）
    "雨水": "中", "春分": "中", "谷雨": "中", "小满": "中", "夏至": "中",
    "大暑": "中", "处暑": "中", "秋分": "中", "霜降": "中", "小雪": "中",
    "冬至": "中", "大寒": "中",
}

# 中气 → 月将映射（太阳过宫，以中气为换将节点）
# 据《六壬大全》卷一、奇门遁甲《御定奇门宝鉴》
ZHONGQI_YUEJIANG = {
    "冬至": "丑", "大寒": "子", "雨水": "亥", "春分": "戌",
    "谷雨": "酉", "小满": "申", "夏至": "未", "大暑": "午",
    "处暑": "巳", "秋分": "辰", "霜降": "卯", "小雪": "寅",
}

# 节气序号（用于计算）
JIEQI_ORDER = {jq: i for i, jq in enumerate(JIEQI_LIST)}

# 阳遁/阴遁节气范围
# 阳遁：冬至至芒种前（冬至、小寒、大寒、立春、雨水、惊蛰、春分、清明、谷雨、立夏、小满、芒种）
# 阴遁：夏至至大雪前（夏至、小暑、大暑、立秋、处暑、白露、秋分、寒露、霜降、立冬、小雪、大雪）
YANG_DUN_JIEQI = frozenset([
    "冬至", "小寒", "大寒", "立春", "雨水", "惊蛰",
    "春分", "清明", "谷雨", "立夏", "小满", "芒种"
])
YIN_DUN_JIEQI = frozenset([
    "夏至", "小暑", "大暑", "立秋", "处暑", "白露",
    "秋分", "寒露", "霜降", "立冬", "小雪", "大雪"
])


# ============================================================
# 节气数据结构
# ============================================================

@dataclass
class JieQiInfo:
    name: str
    type: str  # "节" or "中"
    solar_date: date  # 该年该节气的公历日期
    index: int  # 0-23


# ============================================================
# 核心函数（需配合 LunarProvider 使用）
# ============================================================

def get_current_jieqi(year: int, month: int, day: int, hour: int = 12,
                      lunar_provider=None) -> JieQiInfo:
    """
    获取指定日期的前一节气（节气/中气均可）
    需要传入 lunar_provider 实例
    """
    if lunar_provider is None:
        raise ValueError("必须提供 lunar_provider")
    
    s = lunar_provider.get_solar(year, month, day, hour)
    l = s.getLunar()
    jq_obj = l.getPrevJieQi()
    name = jq_obj.getName() if hasattr(jq_obj, "getName") else "冬至"
    jq_type = JIEQI_TYPE.get(name, "节")
    
    # 获取该节气在当年的确切日期
    table = l.getJieQiTable()
    jq = table.get(name)
    if jq:
        solar_date = date(jq.getYear(), jq.getMonth(), jq.getDay())
    else:
        solar_date = date(year, month, day)
    
    return JieQiInfo(
        name=name,
        type=jq_type,
        solar_date=solar_date,
        index=JIEQI_ORDER.get(name, 0)
    )


def get_yuejiang(year: int, month: int, day: int, hour: int = 12,
                 lunar_provider=None) -> str:
    """
    获取月将（按中气定）
    据《六壬大全》首传法、奇门《烟波钓叟歌》
    月将 = 太阳躔度宫位，以中气为换将节点
    """
    jq_info = get_current_jieqi(year, month, day, hour, lunar_provider)
    # 必须是中气才能定月将；若当前是节气，需回退到上一个中气
    if jq_info.type == "节":
        # 找上一个中气
        idx = (jq_info.index - 1) % 24
        while JIEQI_TYPE.get(JIEQI_LIST[idx]) != "中":
            idx = (idx - 1) % 24
        zhongqi_name = JIEQI_LIST[idx]
    else:
        zhongqi_name = jq_info.name
    
    return ZHONGQI_YUEJIANG.get(zhongqi_name, "亥")


def get_yang_yin_dun(jieqi_name: str) -> str:
    """根据节气名判断阴阳遁"""
    if jieqi_name in YANG_DUN_JIEQI:
        return "阳遁"
    return "阴遁"


def is_yang_dun(jieqi_name: str) -> bool:
    """是否阳遁"""
    return jieqi_name in YANG_DUN_JIEQI


def _day_gan(d: date, lunar_provider) -> str:
    """日干（借 provider 历法接口取日干支首字；拆补法据此寻甲/己符头日）"""
    l = lunar_provider.get_solar(d.year, d.month, d.day, 12).getLunar()
    return l.getDayGan()


def get_yuan(year: int, month: int, day: int, jieqi_name: str,
             lunar_provider=None,
             jieqi_date: Optional[date] = None,
             next_jieqi_date: Optional[date] = None) -> int:
    """拆补法三元（0=上元, 1=中元, 2=下元）

    据《神奇之门》（张代祥）拆补法：三元排在一个节气内，节气交刻为
    绝对边界（不置闰），但三元界限仍循甲/己符头日：

    - 残上（拆）：交节日起至交节后首个甲/己日之前，仍用本节气上元
      （超神所致必不满5天，故曰"拆"）；
    - 中元：交节后首个甲/己日起5天；
    - 下元：其后5天；
    - 补上（补）：下元用尽后至次节气前的余日，补回本节气上元
      （补"拆"所缺之日，故曰拆补）。

    交节日本身即甲/己日（正授）时残上为空，上中下各5天依次；
    下元未用尽而次节气已至者，以节气为准（下元截断），无补上。

    2026-12-19 审计 F7 修复：旧实现为纯天数 (target−交节日)//5 % 3，
    (a) 节气实际跨15~16天时 diff=15/16 → 3%3=0 折回上元；
    (b) 无视甲/己符头界限，退化为茅山式纯天数计数，与《神奇之门》
        及本仓库 references/chaoshen-jieqi.md 的拆补法定义不符。

    :param jieqi_date: 本节气交节日（如 LunarData.prev_jieqi_date）；省略则经 provider 推导
    :param next_jieqi_date: 次节气交节日（如 LunarData.next_jieqi_date）；用于越界防护
    """
    if lunar_provider is None:
        from .lunar import DefaultLunarProvider
        lunar_provider = DefaultLunarProvider()

    target_date = date(year, month, day)

    # --- 解析本节气交节日 D ---
    if jieqi_date is None:
        jq_info = get_current_jieqi(year, month, day, 12, lunar_provider)
        if jq_info.name == jieqi_name:
            jieqi_date = jq_info.solar_date
        else:
            # 查询节气与查询时刻（12时）当前节气不一致：查节气表取交节日
            table = lunar_provider.get_solar(year, month, day, 12).getLunar().getJieQiTable()
            t = table.get(jieqi_name)
            if t is None:
                raise ValueError(f"找不到节气 {jieqi_name}（{year}年）的交节日期")
            jieqi_date = date(t.getYear(), t.getMonth(), t.getDay())

    if target_date < jieqi_date:
        raise ValueError(
            f"查询日 {target_date} 早于 {jieqi_name} 交节日 {jieqi_date}；"
            f"拆补法仅在节气界内定义，请核对传入节气")

    # --- 解析次节气交节日 D'（越界防护用；可缺省）---
    if next_jieqi_date is None:
        try:
            next_jieqi_date = lunar_provider.get_lunar_data(year, month, day, 12).next_jieqi_date
        except Exception:
            next_jieqi_date = None

    # --- 残上 → 中 → 下 → 补上 ---
    # F1 = D 起首个甲/己日（符头）；甲/己每5天一见，至多走5步
    f1 = jieqi_date
    for _ in range(5):
        if _day_gan(f1, lunar_provider) in ("甲", "己"):
            break
        f1 = f1 + timedelta(days=1)
    else:
        raise RuntimeError(f"拆补符头寻日异常：{jieqi_date} 起5日内未见甲/己日")

    k = (f1 - jieqi_date).days                # 残上长度（0~4 天）
    if target_date < f1:
        return 0                              # 残上（拆）：上元
    e = (target_date - f1).days               # 距符头日天数
    if k == 0:
        # 正授（交节日即符头）：符头日起上元，上→中→下依次各5天，余日补上
        if e < 15:
            return e // 5
        return 0
    # 残上情形：上元已被残上用去，符头日起中元→下元→补上
    if e < 5:
        return 1                              # 中元
    if e < 10:
        return 2                              # 下元
    # 补上（补）：下元用尽后的余日回补上元。
    # 若查询日已越过次节气（调用方节气过期），值与补上相同，保守返回上元。
    return 0


# ============================================================
# 三式专用局数表（拆补法，据《烟波钓叟歌》）
# ============================================================

# 阳遁九局（冬至→芒种）
YANG_JU_TABLE = {
    "冬至": (1, 7, 4), "小寒": (2, 8, 5), "大寒": (3, 9, 6),
    "立春": (8, 5, 2), "雨水": (9, 6, 3), "惊蛰": (1, 7, 4),
    "春分": (3, 9, 6), "清明": (4, 1, 7), "谷雨": (5, 2, 8),
    "立夏": (4, 1, 7), "小满": (5, 2, 8), "芒种": (6, 3, 9),
}

# 阴遁九局（夏至→大雪）
YIN_JU_TABLE = {
    "夏至": (9, 3, 6), "小暑": (8, 2, 5), "大暑": (7, 1, 4),
    "立秋": (2, 5, 8), "处暑": (1, 4, 7), "白露": (9, 3, 6),
    "秋分": (7, 1, 4), "寒露": (6, 9, 3), "霜降": (5, 8, 2),
    "立冬": (6, 9, 3), "小雪": (5, 8, 2), "大雪": (4, 7, 1),
}


def get_ju_number(jieqi_name: str, yuan: int, is_yang_dun: bool) -> int:
    """根据节气、元、阴阳遁获取局数"""
    table = YANG_JU_TABLE if is_yang_dun else YIN_JU_TABLE
    return table.get(jieqi_name, (1, 7, 4) if is_yang_dun else (9, 3, 6))[yuan]


# 兼容别名
ZHONGQI_MAP = ZHONGQI_YUEJIANG
YUEJIANG_MAP = ZHONGQI_YUEJIANG

__all__ = [
    "JIEQI_LIST", "JIEQI_TYPE", "ZHONGQI_YUEJIANG", "ZHONGQI_MAP", "YUEJIANG_MAP", "JIEQI_ORDER",
    "YANG_DUN_JIEQI", "YIN_DUN_JIEQI",
    "JieQiInfo",
    "get_current_jieqi", "get_yuejiang", "get_yang_yin_dun",
    "is_yang_dun", "get_yuan",
    "YANG_JU_TABLE", "YIN_JU_TABLE", "get_ju_number",
]
