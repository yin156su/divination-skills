#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大六壬·毕法赋断语引擎 v2.0

数据库收录《六壬大全》卷十一、卷十二《毕法赋》通行百法真文 100 条
（首句七言赋文，逐条核对维基文库《六壬大全》卷十一/十二原文，2026-12-19
审计 F7 重建，取代旧版 51 条自撰冒充赋文）。

- 100 条真文全部可查：`BI_FA_FU_DB` / `list_bifa_fu_verses()`
- 其中 19 条具备可从排盘数据直接判定的特征，纳入自动匹配（condition 非空）；
  其余 81 条为原文备查，不臆造匹配条件。
- 自动匹配结果同时输出法序号、七言原文、所据卷次与释义。
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from lunar_python import Solar

# ============================================================
# 基础常量
# ============================================================

EARTHLY_BRANCHES = ["子","丑","寅","卯","辰","巳","午","未","申","酉","戌","亥"]
BRANCH_TO_IDX = {b:i for i,b in enumerate(EARTHLY_BRANCHES)}
HEAVENLY_STEMS = ["甲","乙","丙","丁","戊","己","庚","辛","壬","癸"]
STEM_TO_IDX = {s:i for i,s in enumerate(HEAVENLY_STEMS)}

ELEMENT_MAP = {
    "甲":"木","乙":"木","寅":"木","卯":"木",
    "丙":"火","丁":"火","巳":"火","午":"火",
    "戊":"土","己":"土","辰":"土","戌":"土","丑":"土","未":"土",
    "庚":"金","辛":"金","申":"金","酉":"金",
    "壬":"水","癸":"水","亥":"水","子":"水",
}

SHENG_KE = {
    "木":{"生":"火","克":"土","泄":"水","被克":"金","比和":"木"},
    "火":{"生":"土","克":"金","泄":"木","被克":"水","比和":"火"},
    "土":{"生":"金","克":"水","泄":"火","被克":"木","比和":"土"},
    "金":{"生":"水","克":"木","泄":"土","被克":"火","比和":"金"},
    "水":{"生":"木","克":"火","泄":"金","被克":"土","比和":"水"},
}

def get_relation(elem1: str, elem2: str) -> str:
    """五行关系：生/克/泄/被克/比和/无关"""
    if elem1 == elem2: return "比和"
    e1 = SHENG_KE.get(elem1, {})
    if e1.get("生") == elem2: return "生"
    if e1.get("克") == elem2: return "克"
    if e1.get("泄") == elem2: return "泄"
    if e1.get("被克") == elem2: return "被克"
    return "无关"

# 日干禄神（甲禄寅、乙禄卯、丙戊禄巳、丁己禄午、庚禄申、辛禄酉、壬禄亥、癸禄子）
LU_MAP = {"甲":"寅","乙":"卯","丙":"巳","丁":"午","戊":"巳",
          "己":"午","庚":"申","辛":"酉","壬":"亥","癸":"子"}
# 日干寄宫（与 liuren.py 一致）
GAN_GONG = {"甲":"寅","乙":"辰","丙":"巳","丁":"未","戊":"巳",
            "己":"未","庚":"申","辛":"戌","壬":"亥","癸":"丑"}
# 十二天将五行（用于脱上逢脱：上神生天将）
JIANG_ELEMENT = {
    "贵人":"土","腾蛇":"火","朱雀":"火","六合":"木","勾陈":"土","青龙":"木",
    "天空":"土","白虎":"金","太常":"土","玄武":"水","太阴":"金","天后":"水",
}
# 地支六合
LIU_HE = {"子":"丑","丑":"子","寅":"亥","亥":"寅","卯":"戌","戌":"卯",
          "辰":"酉","酉":"辰","巳":"申","申":"巳","午":"未","未":"午"}

# ============================================================
# 毕法赋真文数据库（100 条）
# 原文据《六壬大全》卷十一《毕法赋》上（1-50）、卷十二《毕法赋》下（51-100）
# ============================================================

BI_FA_FU_DB = [
    {
        "id": "BF001",
        "number": 1,
        "category": "总论课格",
        "title": "前后引从升迁吉",
        "original": "前后引从升迁吉",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF002",
        "number": 2,
        "category": "总论课格",
        "title": "首尾相见始终宜",
        "original": "首尾相见始终宜",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": {"type": "shou_wei"},
        "interpretation": "干上见旬尾、支上见旬首（或干支互见旬首尾），名周而复始格，主事周遍、所谋皆成；惟不宜占释散事。",
        "priority": 8,
    },
    {
        "id": "BF003",
        "number": 3,
        "category": "总论课格",
        "title": "帘幕贵人高甲第",
        "original": "帘幕贵人高甲第",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF004",
        "number": 4,
        "category": "总论课格",
        "title": "催官使者赴官期",
        "original": "催官使者赴官期",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF005",
        "number": 5,
        "category": "总论课格",
        "title": "六阳数足须公用",
        "original": "六阳数足须公用",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF006",
        "number": 6,
        "category": "总论课格",
        "title": "六阴相继尽昏迷",
        "original": "六阴相继尽昏迷",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF007",
        "number": 7,
        "category": "总论课格",
        "title": "旺禄临身徒妄作",
        "original": "旺禄临身徒妄作",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": {"type": "gan_shang_is_lu"},
        "interpretation": "日禄临于干上（禄又作旺神），宜守旧就禄，不可舍此别谋。",
        "priority": 8,
    },
    {
        "id": "BF008",
        "number": 8,
        "category": "总论课格",
        "title": "权摄不正禄临支",
        "original": "权摄不正禄临支",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": {"type": "zhi_shang_is_lu"},
        "interpretation": "日禄临于支上，主不自尊大、受屈于人，或权摄不正、食禄于宅。",
        "priority": 7,
    },
    {
        "id": "BF009",
        "number": 9,
        "category": "总论课格",
        "title": "避难逃生须弃旧",
        "original": "避难逃生须弃旧",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF010",
        "number": 10,
        "category": "总论课格",
        "title": "朽木难雕别作为",
        "original": "朽木难雕别作为",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF011",
        "number": 11,
        "category": "鬼财脱空",
        "title": "众鬼虽彰全不畏",
        "original": "众鬼虽彰全不畏",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF012",
        "number": 12,
        "category": "鬼财脱空",
        "title": "虽忧狐假虎威仪",
        "original": "虽忧狐假虎威仪",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF013",
        "number": 13,
        "category": "鬼财脱空",
        "title": "鬼贼当时无畏忌",
        "original": "鬼贼当时无畏忌",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF014",
        "number": 14,
        "category": "鬼财脱空",
        "title": "传财太旺反财亏",
        "original": "传财太旺反财亏",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": {"type": "san_chuan_all_cai"},
        "interpretation": "三传皆日干之财而太旺，财多反亏，求财防耗己财。",
        "priority": 8,
    },
    {
        "id": "BF015",
        "number": 15,
        "category": "鬼财脱空",
        "title": "脱上逢脱防虚诈",
        "original": "脱上逢脱防虚诈",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": {"type": "tuo_shang_tuo"},
        "interpretation": "日干生干上神、干上神又生所乘天将，层层脱泄，防虚诈不实。",
        "priority": 7,
    },
    {
        "id": "BF016",
        "number": 16,
        "category": "鬼财脱空",
        "title": "空上乘空事莫追",
        "original": "空上乘空事莫追",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": {"type": "gan_shang_kong_sky"},
        "interpretation": "干上神旬空而又乘天空，指空话空，全无实象。",
        "priority": 9,
    },
    {
        "id": "BF017",
        "number": 17,
        "category": "鬼财脱空",
        "title": "进茹空亡宜退步",
        "original": "进茹空亡宜退步",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF018",
        "number": 18,
        "category": "鬼财脱空",
        "title": "踏脚空亡进用宜",
        "original": "踏脚空亡进用宜",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF019",
        "number": 19,
        "category": "鬼财脱空",
        "title": "胎财生气妻怀孕",
        "original": "胎财生气妻怀孕",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF020",
        "number": 20,
        "category": "鬼财脱空",
        "title": "胎财死气损胎推",
        "original": "胎财死气损胎推",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF021",
        "number": 21,
        "category": "交车宅墓",
        "title": "交车相合交关利",
        "original": "交车相合交关利",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF022",
        "number": 22,
        "category": "交车宅墓",
        "title": "上下皆合两心齐",
        "original": "上下皆合两心齐",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": {"type": "shang_xia_jie_he"},
        "interpretation": "干上神与支上神作六合，干寄宫与日支亦作六合，上下同心，和合可成。",
        "priority": 8,
    },
    {
        "id": "BF023",
        "number": 23,
        "category": "交车宅墓",
        "title": "彼求我事支传干",
        "original": "彼求我事支传干",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF024",
        "number": 24,
        "category": "交车宅墓",
        "title": "我求彼事干传支",
        "original": "我求彼事干传支",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF025",
        "number": 25,
        "category": "交车宅墓",
        "title": "金日逢丁凶祸动",
        "original": "金日逢丁凶祸动",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF026",
        "number": 26,
        "category": "交车宅墓",
        "title": "水日逢丁财动之",
        "original": "水日逢丁财动之",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF027",
        "number": 27,
        "category": "交车宅墓",
        "title": "传财化鬼财休觅",
        "original": "传财化鬼财休觅",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF028",
        "number": 28,
        "category": "交车宅墓",
        "title": "传鬼化财钱险危",
        "original": "传鬼化财钱险危",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF029",
        "number": 29,
        "category": "交车宅墓",
        "title": "眷属丰盈居狭宅",
        "original": "眷属丰盈居狭宅",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF030",
        "number": 30,
        "category": "交车宅墓",
        "title": "屋宅宽广致人衰",
        "original": "屋宅宽广致人衰",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF031",
        "number": 31,
        "category": "传递生克",
        "title": "三传递生人举荐",
        "original": "三传递生人举荐",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": {"type": "san_chuan_di_sheng"},
        "interpretation": "三传递生：初生中、中生末、末生日干（或逆递相生至日干），主公人举荐、事得始终。",
        "priority": 9,
    },
    {
        "id": "BF032",
        "number": 32,
        "category": "传递生克",
        "title": "三传互克众人欺",
        "original": "三传互克众人欺",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": {"type": "san_chuan_hu_ke"},
        "interpretation": "三传互克：初克中、中克末、末克日干（或逆递相克至日干），主众人递相欺凌。",
        "priority": 8,
    },
    {
        "id": "BF033",
        "number": 33,
        "category": "传递生克",
        "title": "有始无终难变易",
        "original": "有始无终难变易",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF034",
        "number": 34,
        "category": "传递生克",
        "title": "苦去甘来乐里悲",
        "original": "苦去甘来乐里悲",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF035",
        "number": 35,
        "category": "传递生克",
        "title": "人宅受脱俱招盗",
        "original": "人宅受脱俱招盗",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF036",
        "number": 36,
        "category": "传递生克",
        "title": "干支皆败事倾颓",
        "original": "干支皆败事倾颓",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF037",
        "number": 37,
        "category": "传递生克",
        "title": "末助初兮三等讼",
        "original": "末助初兮三等讼",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF038",
        "number": 38,
        "category": "传递生克",
        "title": "闭口卦体两般推",
        "original": "闭口卦体两般推",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF039",
        "number": 39,
        "category": "传递生克",
        "title": "太阳照武宜擒贼",
        "original": "太阳照武宜擒贼",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF040",
        "number": 40,
        "category": "传递生克",
        "title": "后合占婚岂用媒",
        "original": "后合占婚岂用媒",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": {"type": "san_chuan_has_jiangs", "jiangs": ["天后", "六合"]},
        "interpretation": "三传见天后、六合，占婚和合，不待媒妁。",
        "priority": 7,
    },
    {
        "id": "BF041",
        "number": 41,
        "category": "禄马奇贵",
        "title": "富贵干支逢禄马",
        "original": "富贵干支逢禄马",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF042",
        "number": 42,
        "category": "禄马奇贵",
        "title": "尊崇传内遇三奇",
        "original": "尊崇传内遇三奇",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF043",
        "number": 43,
        "category": "禄马奇贵",
        "title": "害贵讼直作曲断",
        "original": "害贵讼直作曲断",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF044",
        "number": 44,
        "category": "禄马奇贵",
        "title": "课传俱贵转无依",
        "original": "课传俱贵转无依",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF045",
        "number": 45,
        "category": "禄马奇贵",
        "title": "昼夜贵加求两贵",
        "original": "昼夜贵加求两贵",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF046",
        "number": 46,
        "category": "禄马奇贵",
        "title": "贵人差迭事参差",
        "original": "贵人差迭事参差",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF047",
        "number": 47,
        "category": "禄马奇贵",
        "title": "贵虽在狱宜临干",
        "original": "贵虽在狱宜临干",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": {"type": "jiang_on_gan", "jiang": "贵人"},
        "interpretation": "贵人临于干上，虽贵人所临为辰戌狱地，亦宜干谒求贵。",
        "priority": 8,
    },
    {
        "id": "BF048",
        "number": 48,
        "category": "禄马奇贵",
        "title": "鬼乘天乙乃神祗",
        "original": "鬼乘天乙乃神祗",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": {"type": "gui_cheng_tianyi"},
        "interpretation": "日鬼乘天乙贵人临干，主神祗所主之事。",
        "priority": 7,
    },
    {
        "id": "BF049",
        "number": 49,
        "category": "禄马奇贵",
        "title": "两贵受克难干贵",
        "original": "两贵受克难干贵",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF050",
        "number": 50,
        "category": "禄马奇贵",
        "title": "二贵皆空虚喜期",
        "original": "二贵皆空虚喜期",
        "source": "《六壬大全》卷十一·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF051",
        "number": 51,
        "category": "天关罗网",
        "title": "魁度天门关隔定",
        "original": "魁度天门关隔定",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF052",
        "number": 52,
        "category": "天关罗网",
        "title": "罡塞鬼户任谋为",
        "original": "罡塞鬼户任谋为",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF053",
        "number": 53,
        "category": "天关罗网",
        "title": "两蛇夹墓凶难免",
        "original": "两蛇夹墓凶难免",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF054",
        "number": 54,
        "category": "天关罗网",
        "title": "虎视逢虎力难施",
        "original": "虎视逢虎力难施",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF055",
        "number": 55,
        "category": "天关罗网",
        "title": "所谋多拙逢网罗",
        "original": "所谋多拙逢网罗",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF056",
        "number": 56,
        "category": "天关罗网",
        "title": "天网自裹己招非",
        "original": "天网自裹己招非",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF057",
        "number": 57,
        "category": "天关罗网",
        "title": "费有余而得不足",
        "original": "费有余而得不足",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF058",
        "number": 58,
        "category": "天关罗网",
        "title": "用破身心无所归",
        "original": "用破身心无所归",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF059",
        "number": 59,
        "category": "天关罗网",
        "title": "华盖覆日人昏晦",
        "original": "华盖覆日人昏晦",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": {"type": "gan_shang_equals_huagai"},
        "interpretation": "华盖临于日干（干上神为华盖），主昏晦阻滞。",
        "priority": 7,
    },
    {
        "id": "BF060",
        "number": 60,
        "category": "天关罗网",
        "title": "太阳射宅屋光辉",
        "original": "太阳射宅屋光辉",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": {"type": "zhi_shang_yuejiang"},
        "interpretation": "月将（太阳）临于日支，主宅舍光辉、门户有喜。",
        "priority": 7,
    },
    {
        "id": "BF061",
        "number": 61,
        "category": "墓虎鬼病",
        "title": "干乘墓虎无占病",
        "original": "干乘墓虎无占病",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF062",
        "number": 62,
        "category": "墓虎鬼病",
        "title": "支乘墓虎有伏尸",
        "original": "支乘墓虎有伏尸",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF063",
        "number": 63,
        "category": "墓虎鬼病",
        "title": "彼此全伤防两损",
        "original": "彼此全伤防两损",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": {"type": "gan_zhi_quan_shang"},
        "interpretation": "干上神克日干、支上神克日支，干支俱伤，防彼此两损。",
        "priority": 8,
    },
    {
        "id": "BF064",
        "number": 64,
        "category": "墓虎鬼病",
        "title": "夫妇芜淫各有私",
        "original": "夫妇芜淫各有私",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF065",
        "number": 65,
        "category": "墓虎鬼病",
        "title": "干墓并关人宅废",
        "original": "干墓并关人宅废",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF066",
        "number": 66,
        "category": "墓虎鬼病",
        "title": "支坟财并旅程稽",
        "original": "支坟财并旅程稽",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF067",
        "number": 67,
        "category": "墓虎鬼病",
        "title": "受虎克神为病症",
        "original": "受虎克神为病症",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF068",
        "number": 68,
        "category": "墓虎鬼病",
        "title": "制鬼之位乃良医",
        "original": "制鬼之位乃良医",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF069",
        "number": 69,
        "category": "墓虎鬼病",
        "title": "虎乘遁鬼殃非浅",
        "original": "虎乘遁鬼殃非浅",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF070",
        "number": 70,
        "category": "墓虎鬼病",
        "title": "鬼临三四讼灾随",
        "original": "鬼临三四讼灾随",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": {"type": "gui_lin_san_si"},
        "interpretation": "日鬼临于第三、四课（支上神或第四课上神克日干），主讼灾相随。",
        "priority": 7,
    },
    {
        "id": "BF071",
        "number": 71,
        "category": "病丧刑死",
        "title": "病符克宅全家患",
        "original": "病符克宅全家患",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF072",
        "number": 72,
        "category": "病丧刑死",
        "title": "丧吊全逢挂缟衣",
        "original": "丧吊全逢挂缟衣",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF073",
        "number": 73,
        "category": "病丧刑死",
        "title": "前后逼迫难进退",
        "original": "前后逼迫难进退",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF074",
        "number": 74,
        "category": "病丧刑死",
        "title": "空空如也事休追",
        "original": "空空如也事休追",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF075",
        "number": 75,
        "category": "病丧刑死",
        "title": "宾主不投刑在上",
        "original": "宾主不投刑在上",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF076",
        "number": 76,
        "category": "病丧刑死",
        "title": "彼此猜忌害相随",
        "original": "彼此猜忌害相随",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF077",
        "number": 77,
        "category": "病丧刑死",
        "title": "互生俱生凡事益",
        "original": "互生俱生凡事益",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF078",
        "number": 78,
        "category": "病丧刑死",
        "title": "互旺皆旺坐谋宜",
        "original": "互旺皆旺坐谋宜",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF079",
        "number": 79,
        "category": "病丧刑死",
        "title": "干支值绝凡谋决",
        "original": "干支值绝凡谋决",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF080",
        "number": 80,
        "category": "病丧刑死",
        "title": "人宅皆死各衰羸",
        "original": "人宅皆死各衰羸",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF081",
        "number": 81,
        "category": "墓绝动静",
        "title": "传墓入墓分憎爱",
        "original": "传墓入墓分憎爱",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF082",
        "number": 82,
        "category": "墓绝动静",
        "title": "不行传者考初时",
        "original": "不行传者考初时",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF083",
        "number": 83,
        "category": "墓绝动静",
        "title": "万事喜忻三六合",
        "original": "万事喜忻三六合",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF084",
        "number": 84,
        "category": "墓绝动静",
        "title": "合中犯杀蜜中砒",
        "original": "合中犯杀蜜中砒",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF085",
        "number": 85,
        "category": "墓绝动静",
        "title": "初遭夹克不由己",
        "original": "初遭夹克不由己",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF086",
        "number": 86,
        "category": "墓绝动静",
        "title": "将逢内战所谋危",
        "original": "将逢内战所谋危",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF087",
        "number": 87,
        "category": "墓绝动静",
        "title": "人宅坐墓甘招晦",
        "original": "人宅坐墓甘招晦",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF088",
        "number": 88,
        "category": "墓绝动静",
        "title": "干支乘墓各昏迷",
        "original": "干支乘墓各昏迷",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF089",
        "number": 89,
        "category": "墓绝动静",
        "title": "任信丁马须言动",
        "original": "任信丁马须言动",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": {"type": "fu_yin_ding_ma"},
        "interpretation": "伏吟课三传见旬内丁神或驿马，静中生动，主变动、人信至。",
        "priority": 8,
    },
    {
        "id": "BF090",
        "number": 90,
        "category": "墓绝动静",
        "title": "来去俱空岂动宜",
        "original": "来去俱空岂动宜",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": {"type": "fan_yin_chu_mo_kong"},
        "interpretation": "返吟课初传、末传值旬空，虽动而实空，不宜以动论。",
        "priority": 8,
    },
    {
        "id": "BF091",
        "number": 91,
        "category": "杂占断例",
        "title": "虎临干鬼凶速速",
        "original": "虎临干鬼凶速速",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": {"type": "gan_shang_hu_lin"},
        "interpretation": "干上神为日鬼又乘白虎，凶祸速至。",
        "priority": 9,
    },
    {
        "id": "BF092",
        "number": 92,
        "category": "杂占断例",
        "title": "龙加生气吉迟迟",
        "original": "龙加生气吉迟迟",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF093",
        "number": 93,
        "category": "杂占断例",
        "title": "妄用三传灾福异",
        "original": "妄用三传灾福异",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF094",
        "number": 94,
        "category": "杂占断例",
        "title": "喜惧空亡乃妙机",
        "original": "喜惧空亡乃妙机",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF095",
        "number": 95,
        "category": "杂占断例",
        "title": "六爻现卦防其克",
        "original": "六爻现卦防其克",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF096",
        "number": 96,
        "category": "杂占断例",
        "title": "旬内空亡逐类推",
        "original": "旬内空亡逐类推",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF097",
        "number": 97,
        "category": "杂占断例",
        "title": "所筮不入仍凭类",
        "original": "所筮不入仍凭类",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF098",
        "number": 98,
        "category": "杂占断例",
        "title": "非占现类勿言之",
        "original": "非占现类勿言之",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF099",
        "number": 99,
        "category": "杂占断例",
        "title": "常问不应逢吉象",
        "original": "常问不应逢吉象",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
    {
        "id": "BF100",
        "number": 100,
        "category": "杂占断例",
        "title": "已灾凶逃返无疑",
        "original": "已灾凶逃返无疑",
        "source": "《六壬大全》卷十二·毕法赋",
        "condition": None,
        "interpretation": "（原文备查，未纳入自动匹配；断卦须结合课体、神将）",
        "priority": 0,
    },
]


def list_bifa_fu_verses() -> List[dict]:
    """返回全部 100 条毕法赋真文（含法序号、原文、卷次、是否可自动匹配）。"""
    return [{
        "number": f["number"],
        "title": f["title"],
        "original": f["original"],
        "category": f["category"],
        "source": f["source"],
        "auto_match": f["condition"] is not None,
    } for f in BI_FA_FU_DB]


# ============================================================
# 匹配引擎
# ============================================================

class BiFaFuMatcher:
    def __init__(self, chart_data: dict):
        self.chart = chart_data
        self.matches = []

    # ---- 基础读取 ----
    def _gan(self) -> str:
        return self.chart.get("ri_gan_zhi", "甲子")[0]

    def _zhi(self) -> str:
        return self.chart.get("ri_gan_zhi", "甲子")[1]

    def _elem(self, ch: str) -> str:
        return ELEMENT_MAP.get(ch, "")

    def _sheng(self, a: str, b: str) -> bool:
        """a 五行生 b 五行"""
        return SHENG_KE.get(self._elem(a), {}).get("生") == self._elem(b)

    def _ke(self, a: str, b: str) -> bool:
        """a 五行克 b 五行"""
        return SHENG_KE.get(self._elem(a), {}).get("克") == self._elem(b)

    def _ke_data(self) -> List[dict]:
        return self.chart.get("si_ke", []) or []

    def _gan_shang(self) -> str:
        sk = self._ke_data()
        return sk[0].get("shang", "") if len(sk) > 0 else ""

    def _zhi_shang(self) -> str:
        sk = self._ke_data()
        return sk[2].get("shang", "") if len(sk) > 2 else ""

    def _san(self) -> List[str]:
        san = self.chart.get("san_chuan", {}) or {}
        return [san.get("chu"), san.get("zhong"), san.get("mo")]

    def _kong(self) -> List[str]:
        return self.chart.get("kong_wang", []) or []

    def _jiang_zhi(self, jiang: str) -> str:
        """某天将所乘天盘支；不在盘中返回空串"""
        for tj in self.chart.get("tian_jiang", []) or []:
            if tj.get("jiang") == jiang:
                return tj.get("zhi", "")
        return ""

    def _xun_shou_wei(self):
        """由日干支求本旬旬首支、旬尾支"""
        gan, zhi = self._gan(), self._zhi()
        if gan not in STEM_TO_IDX or zhi not in BRANCH_TO_IDX:
            return "", ""
        gi, zi = STEM_TO_IDX[gan], BRANCH_TO_IDX[zhi]
        # 六十甲子中该日序数：满足 n%10==gi, n%12==zi
        for n in range(60):
            if n % 10 == gi and n % 12 == zi:
                start = n - (n % 10)   # 旬首（甲）序数
                return EARTHLY_BRANCHES[start % 12], EARTHLY_BRANCHES[(start + 9) % 12]
        return "", ""

    def _xun_ding(self) -> str:
        """本旬旬内丁神之支（如甲子旬丁卯）"""
        gan, zhi = self._gan(), self._zhi()
        if gan not in STEM_TO_IDX or zhi not in BRANCH_TO_IDX:
            return ""
        gi, zi = STEM_TO_IDX[gan], BRANCH_TO_IDX[zhi]
        for n in range(60):
            if n % 10 == gi and n % 12 == zi:
                start = n - (n % 10)
                return EARTHLY_BRANCHES[(start + 3) % 12]
        return ""

    # ---- 主入口 ----
    def match_all(self) -> List[dict]:
        for fu in BI_FA_FU_DB:
            cond = fu.get("condition")
            if cond is None:
                continue
            if self._check_condition(cond):
                self.matches.append({
                    "id": fu["id"],
                    "number": fu["number"],
                    "category": fu["category"],
                    "title": fu["title"],
                    "original": fu["original"],
                    "source": fu["source"],
                    "interpretation": fu["interpretation"],
                    "priority": fu["priority"],
                })
        self.matches.sort(key=lambda x: (-x["priority"], x["number"]))
        return self.matches

    def _check_condition(self, cond: dict) -> bool:
        ctype = cond.get("type")
        gan, zhi = self._gan(), self._zhi()
        gs, zs = self._gan_shang(), self._zhi_shang()
        san = self._san()

        if ctype == "shou_wei":
            shou, wei = self._xun_shou_wei()
            return (gs == wei and zs == shou) or (gs == shou and zs == wei)

        if ctype == "gan_shang_is_lu":
            return gs != "" and gs == LU_MAP.get(gan)

        if ctype == "zhi_shang_is_lu":
            return zs != "" and zs == LU_MAP.get(gan)

        if ctype == "san_chuan_all_cai":
            return all(x is not None for x in san) and all(self._ke(gan, x) for x in san)

        if ctype == "tuo_shang_tuo":
            if not gs or not self._sheng(gan, gs):
                return False
            jiang = next((tj["jiang"] for tj in (self.chart.get("tian_jiang", []) or [])
                          if tj.get("zhi") == gs), "")
            je = JIANG_ELEMENT.get(jiang, "")
            return je != "" and SHENG_KE.get(self._elem(gs), {}).get("生") == je

        if ctype == "gan_shang_kong_sky":
            return gs != "" and gs in self._kong() and self._jiang_zhi("天空") == gs

        if ctype == "shang_xia_jie_he":
            return (gs != "" and zs != "" and LIU_HE.get(gs) == zs
                    and LIU_HE.get(GAN_GONG.get(gan, "")) == zhi)

        if ctype == "san_chuan_di_sheng":
            if any(x is None for x in san):
                return False
            c1, c2, c3 = san
            forward = self._sheng(c1, c2) and self._sheng(c2, c3) and self._sheng(c3, gan)
            back = self._sheng(c3, c2) and self._sheng(c2, c1) and self._sheng(c1, gan)
            return forward or back

        if ctype == "san_chuan_hu_ke":
            if any(x is None for x in san):
                return False
            c1, c2, c3 = san
            forward = self._ke(c1, c2) and self._ke(c2, c3) and self._ke(c3, gan)
            back = self._ke(c3, c2) and self._ke(c2, c1) and self._ke(c1, gan)
            return forward or back

        if ctype == "san_chuan_has_jiangs":
            present = {self._jiang_zhi(j) for j in cond.get("jiangs", [])}
            return all(p and p in san for p in present)

        if ctype == "jiang_on_gan":
            return gs != "" and self._jiang_zhi(cond.get("jiang", "")) == gs

        if ctype == "gui_cheng_tianyi":
            return gs != "" and self._ke(gs, gan) and self._jiang_zhi("贵人") == gs

        if ctype == "gan_shang_equals_huagai":
            hg = (self.chart.get("shen_sha", {}) or {}).get("华盖", "")
            return gs != "" and gs == hg

        if ctype == "zhi_shang_yuejiang":
            return zs != "" and zs == self.chart.get("yue_jiang", "")

        if ctype == "gan_zhi_quan_shang":
            return gs != "" and zs != "" and self._ke(gs, gan) and self._ke(zs, zhi)

        if ctype == "gui_lin_san_si":
            sk = self._ke_data()
            if len(sk) < 4:
                return False
            # 第三课上神（支上）、第四课上神克日干为日鬼
            return self._ke(sk[2].get("shang", ""), gan) or self._ke(sk[3].get("shang", ""), gan)

        if ctype == "fu_yin_ding_ma":
            if "伏吟" not in str(self.chart.get("jiu_zong_men", "")):
                return False
            ding = self._xun_ding()
            yima = (self.chart.get("shen_sha", {}) or {}).get("驿马", "")
            return (ding and ding in san) or (yima and yima in san)

        if ctype == "fan_yin_chu_mo_kong":
            if "返吟" not in str(self.chart.get("jiu_zong_men", "")):
                return False
            return bool(san[0]) and bool(san[2]) and san[0] in self._kong() and san[2] in self._kong()

        if ctype == "gan_shang_hu_lin":
            return gs != "" and self._ke(gs, gan) and self._jiang_zhi("白虎") == gs

        return False


def match_bifa_fu(chart_data: dict) -> List[dict]:
    """对外接口：传入排盘数据，返回自动匹配的毕法赋真文列表"""
    return BiFaFuMatcher(chart_data).match_all()


def get_bifa_fu_text(chart_data: dict) -> str:
    """生成毕法赋自动匹配断语文本（标明法序号、原文、卷次与释义）"""
    matches = match_bifa_fu(chart_data)
    if not matches:
        return "暂无自动匹配的毕法赋条目（100 条真文可经 list_bifa_fu_verses() 查阅）。"

    lines = ["=" * 50, "📜 毕法赋自动断语", "=" * 50,
             "（真文据《六壬大全》卷十一/十二；释义为今译撮要，须结合课体神将综合判断）"]
    for m in matches:
        lines.append(f"\n【第{m['number']}法·{m['category']}】{m['original']}")
        lines.append(f"  出处：{m['source']}")
        lines.append(f"  释义：{m['interpretation']}")
    lines.append("\n" + "=" * 50)
    return "\n".join(lines)


# ============================================================
# 测试入口
# ============================================================

def main():
    import argparse
    import json
    import sys
    sys.path.insert(0, "/sdcard/Download/Operit/skills/da-liu-ren/scripts")
    from liuren import LiuRenCalculator, local_now

    parser = argparse.ArgumentParser(description="毕法赋自动匹配（真文百法）")
    parser.add_argument("-q","--question",default="")
    parser.add_argument("-y","--year",type=int,default=None)
    parser.add_argument("-m","--month",type=int,default=None)
    parser.add_argument("-d","--day",type=int,default=None)
    parser.add_argument("-H","--hour",type=int,default=None)
    parser.add_argument("--json",action="store_true")
    parser.add_argument("--list",action="store_true",help="列出100条毕法赋真文")
    args = parser.parse_args()

    if args.list:
        for v in list_bifa_fu_verses():
            print(f"第{v['number']}法：{v['original']}" + ("  [自动匹配]" if v["auto_match"] else ""))
        return

    now = local_now()
    calc = LiuRenCalculator(
        args.year or now.year,
        args.month or now.month,
        args.day or now.day,
        args.hour if args.hour is not None else now.hour,
    )

    chart = calc.to_dict()
    matches = match_bifa_fu(chart)

    if args.json:
        print(json.dumps(matches, ensure_ascii=False, indent=2))
    else:
        print(get_bifa_fu_text(chart))


if __name__ == "__main__":
    main()
