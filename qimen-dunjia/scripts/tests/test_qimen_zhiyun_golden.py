#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
奇门遁甲置闰法定局状态机 · 黄金锚点测试（2026-12-19 F5/F6 修复的强验证）。

期望值来自历史黄金锚点（zhiyun-verify 子代理独立验证，信源与推导见
/root/workspace/audit-reports/zhiyun-validation/golden_anchors.json 与 VERIFICATION.md）：
- 万历己丑1589《古今图书集成》卷708《闰奇超神接气直指》大雪—冬至置闰全序列（原文明确）；
- 康熙五十七(1718)《奇门遁甲统宗》芒种闰奇→夏至（原文明确）；
- 康熙五十八(1719)立秋甲子=正授（《统宗》明文）；
- 1995-96 冬至《神奇之门》（两说并存：阈值8=刘广斌 / 阈值9=刘金喜）。

⚠️ 阈值口径文献不可判（统宗含首尾计数≥9=排他≥8；神奇之门排他≥9），引擎已参数化
（缺省 8）；本测试验证两口径各自自洽。历史历表（万历）与现代历表（lunar_python）
交刻差约一日，故断言针对（符头,节气,元,闰奇,遁,局）序列，而非原文超神日数。
"""
import os
import sys
from datetime import date

_d = os.path.dirname(os.path.abspath(__file__))
while (not os.path.isdir(os.path.join(_d, "shared_assets", "sanzhi"))
       and not os.path.isdir(os.path.join(_d, "_shared"))
       and os.path.dirname(_d) != _d):
    _d = os.path.dirname(_d)
sys.path.insert(0, os.path.join(_d, "shared_assets", "sanzhi") if os.path.isdir(os.path.join(_d, "shared_assets", "sanzhi"))
                else os.path.join(_d, "_shared"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from qimen_zhiyun import ZhiyunEngine, get_zhiyun_assignment  # noqa: E402


def _seg(segs, start):
    for s in segs:
        if s["start"] == start:
            return s
    raise AssertionError(f"未找到段 {start}")


def test_wanli_1589_daxue_dongzhi_run():
    """万历己丑1589：甲午符头大雪上元（超神）→ 己酉符头大雪闰奇上元（超神9日
    触发置闰、重复大雪三局）→ 甲子符头冬至上元（接气）。种子=1589-11-27甲午=大雪上元。"""
    eng = ZhiyunEngine(threshold=8)
    segs = eng.derive(date(1589, 11, 27), "大雪", date(1590, 1, 5))
    s1 = _seg(segs, date(1589, 11, 27))
    assert (s1["fu_tou"], s1["yuan"], s1["jieqi"], s1["is_run_qi"], s1["dun"], s1["ju"]) == \
        ("甲午", "上元", "大雪", False, "阴遁", 4), s1
    s2 = _seg(segs, date(1589, 12, 12))
    assert (s2["fu_tou"], s2["jieqi"], s2["is_run_qi"], s2["dun"], s2["ju"]) == \
        ("己酉", "大雪", True, "阴遁", 4), s2
    s3 = _seg(segs, date(1589, 12, 27))
    assert (s3["fu_tou"], s3["jieqi"], s3["is_run_qi"], s3["dun"], s3["ju"]) == \
        ("甲子", "冬至", False, "阳遁", 1), s3


def test_kangxi_1718_mangzhong_run():
    """康熙五十七(1718)：己酉符头芒种上元 → 甲子符头芒种闰奇上元（超神排他8=含首尾9
    触发置闰）→ 己卯符头夏至上元阴遁9局。种子=1718-05-30己酉=芒种上元。"""
    eng = ZhiyunEngine(threshold=8)
    segs = eng.derive(date(1718, 5, 30), "芒种", date(1718, 7, 10))
    s1 = _seg(segs, date(1718, 5, 30))
    assert (s1["fu_tou"], s1["yuan"], s1["jieqi"], s1["is_run_qi"], s1["dun"], s1["ju"]) == \
        ("己酉", "上元", "芒种", False, "阳遁", 6), s1
    s2 = _seg(segs, date(1718, 6, 14))
    assert (s2["fu_tou"], s2["jieqi"], s2["is_run_qi"], s2["dun"], s2["ju"]) == \
        ("甲子", "芒种", True, "阳遁", 6), s2
    s3 = _seg(segs, date(1718, 6, 29))
    assert (s3["fu_tou"], s3["jieqi"], s3["is_run_qi"], s3["dun"], s3["ju"]) == \
        ("己卯", "夏至", False, "阴遁", 9), s3


def test_1719_liqiu_zhengshou():
    """康熙五十八(1719)立秋甲子日=交刻日=正授（符头恰当日）。《统宗》「直至康熙五十八年
    六月二十三日立秋，而甲子符头恰当日，是为正授」。1719 种子端到端推至此，无人为干预。"""
    a = get_zhiyun_assignment(date(1719, 8, 8), 8)
    assert a["fu_tou"] == "甲子" and a["jieqi"] == "立秋" and a["is_run_qi"] is False, a
    assert a["start"] == date(1719, 8, 8), a   # 符头日即立秋交刻日（正授）


def test_1995_branch_a_threshold8():
    """1995-96 说A（刘广斌，阈值排他≥8）：1995冬至前置闰。
    1995-12-14 己卯=大雪闰奇上元阴遁4局；1995-12-29 甲午=冬至上元阳遁1局。"""
    a = get_zhiyun_assignment(date(1995, 12, 14), 8)
    assert (a["fu_tou"], a["jieqi"], a["is_run_qi"], a["dun"], a["ju"]) == \
        ("己卯", "大雪", True, "阴遁", 4), a
    b = get_zhiyun_assignment(date(1995, 12, 29), 8)
    assert (b["fu_tou"], b["jieqi"], b["is_run_qi"], b["dun"], b["ju"]) == \
        ("甲午", "冬至", False, "阳遁", 1), b


def test_1995_branch_b_threshold9():
    """1995-96 说B（刘金喜/神奇之门，阈值排他≥9）：1995冬至不闰、1996夏至前置闰。
    1995-12-14 己卯=冬至上元阳遁1局（不闰）；1996-06-11 己卯=芒种闰奇上元阳遁6局。"""
    a = get_zhiyun_assignment(date(1995, 12, 14), 9)
    assert (a["fu_tou"], a["jieqi"], a["is_run_qi"], a["dun"], a["ju"]) == \
        ("己卯", "冬至", False, "阳遁", 1), a
    b = get_zhiyun_assignment(date(1996, 6, 11), 9)
    assert (b["fu_tou"], b["jieqi"], b["is_run_qi"], b["dun"], b["ju"]) == \
        ("己卯", "芒种", True, "阳遁", 6), b


def run_all():
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
        print(f"✅ {t.__name__}")
    print(f"\n全部 {len(tests)} 项置闰黄金锚点测试通过")


if __name__ == "__main__":
    run_all()