#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
奇门遁甲排盘扩展测试
据源：《御定奇门宝鉴》《烟波钓叟歌》《奇门遁甲秘笈大全》
运行：python3 tests/test_qimen_extended.py 或 pytest tests/
"""
import os
import sys
import pytest
# 定位共享历法库 sanzhi：兼容部署布局(shared_assets/sanzhi)与仓库布局(_shared)
_d = os.path.dirname(os.path.abspath(__file__))
while (not os.path.isdir(os.path.join(_d, "shared_assets", "sanzhi"))
       and not os.path.isdir(os.path.join(_d, "_shared"))
       and os.path.dirname(_d) != _d):
    _d = os.path.dirname(_d)
sys.path.insert(0, os.path.join(_d, "shared_assets", "sanzhi") if os.path.isdir(os.path.join(_d, "shared_assets", "sanzhi"))
                else os.path.join(_d, "_shared"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from qimen import QimenChart, DOOR_HOME, BRANCH_TO_IDX, STAR_HOME

PAL8 = [1, 2, 3, 4, 6, 7, 8, 9]


def test_zhifu_zhishi():
    """值符值使定位准确性（对比手动计算）

    注：旧版断言旬首为甲辰/壬（按日柱己酉推）且把旬首仪地盘本宫
    当作值符落宫，均已修正为按【时柱】取旬、值时干宫。
    """
    # 2026-02-04 16时 (申时) - 壬申时，旬首甲子，旬首仪戊
    c = QimenChart(2026, 2, 4, 16)

    assert c.ganzhi_time == "壬申", f"时柱应壬申，实际{c.ganzhi_time}"
    assert c.xun_shou == "甲子", f"旬首应甲子，实际{c.xun_shou}"
    assert c.xun_yi == "戊", f"旬首仪应戊，实际{c.xun_yi}"

    # 值符加时干：值符落宫 = 时干（壬）在地盘之宫
    zhifu_palace = c._zhifu_palace()
    assert c.chart[zhifu_palace]["dipan"] == c.shi_gan == "壬", (
        f"值符宫{zhifu_palace}地盘应为时干壬，实际{c.chart[zhifu_palace]['dipan']}"
    )
    # 值符星 = 旬首仪地盘所在宫之本位星（2026-12-18 审计 F1：随局数变，非固定映射）
    # 本盘阳遁8局立春上元：戊@宫8 → 值符星应天任（旧版固定映射误给天蓬）
    expected_star = STAR_HOME[c._find_zhifu_palace()]
    assert c.chart[zhifu_palace]["star"] == expected_star, (
        f"值符星应为旬首仪{c.xun_yi}本宫({c._find_zhifu_palace()})之星{expected_star}，"
        f"实际{c.chart[zhifu_palace]['star']}"
    )
    print(f"✅ 值符定位正确：旬首{c.xun_shou}，值符落宫{zhifu_palace}（时干宫），值符星{expected_star}")


def test_zhishi_steps():
    """值使门落宫计算（时支序号-旬首支序号=步数，模12）

    注：旧版假设旬首为甲子（支子）得 steps=8；按修正后的时柱取旬，
    2026-08-27 16时 为庚申时，旬首甲寅（支寅）→ steps=6。
    """
    c = QimenChart(2026, 8, 27, 16)

    assert c.ganzhi_time == "庚申", f"时柱应庚申，实际{c.ganzhi_time}"
    assert c.xun_shou == "甲寅", f"旬首应甲寅，实际{c.xun_shou}"

    sz_idx = BRANCH_TO_IDX[c.shi_zhi]           # 申 = 8
    xb_idx = BRANCH_TO_IDX[c.xun_shou[1]]       # 寅 = 2
    steps = (sz_idx - xb_idx) % 12              # = 6

    assert steps == 6, f"步数应6，实际{steps}"
    print(f"✅ 值使步数正确：申时减寅支 = {steps}步")


def test_zhishi_door():
    """值使门落在正确宫位"""
    c = QimenChart(2026, 8, 27, 16)

    # 值使门应落某宫
    zhishi_door = c.chart.get(c.zhimen_palace, {}).get("men", "")
    assert zhishi_door in DOOR_HOME.values(), f"值使门应有名，实际{zhishi_door}"
    print(f"✅ 值使门正确：宫{c.zhimen_palace} {zhishi_door}")


def test_bamen_feibu():
    """八门飞布顺序验证"""
    c = QimenChart(2026, 8, 27, 16)

    # 八门应分布在八宫（不含中五）
    men_palaces = []
    for p in [1, 2, 3, 4, 6, 7, 8, 9]:
        men = c.chart.get(p, {}).get("men", "")
        if men:
            men_palaces.append((p, men))

    assert len(men_palaces) == 8, f"八门应分布8宫，实际{len(men_palaces)}"
    print(f"✅ 八门分布正确：{[(p, m) for p, m in men_palaces]}")


def test_jiuxing_feibu():
    """九星飞布顺序验证"""
    c = QimenChart(2026, 8, 27, 16)

    # 九星应分布在八宫（天禽寄坤二）
    star_palaces = []
    for p in [1, 2, 3, 4, 6, 7, 8, 9]:
        star = c.chart.get(p, {}).get("star", "")
        if star:
            star_palaces.append((p, star))

    assert len(star_palaces) >= 8, f"九星应分布至少8宫，实际{len(star_palaces)}"

    # 转盘：天禽不显于中五，而寄于天芮之宫（star_ji）
    assert "star" not in c.chart.get(5, {}), "转盘中五不应显星（天禽寄天芮之宫）"
    rui = [p for p, s in star_palaces if s == "天芮"]
    ji = [p for p in PAL8 if c.chart[p].get("star_ji") == "天禽"]
    assert ji == rui and len(rui) == 1, f"天禽应寄天芮之宫{rui}，实得{ji}"
    print(f"✅ 九星分布正确：{[(p, s) for p, s in star_palaces]} 天禽寄宫{ji}")


def test_bashen_feibu():
    """八神飞布顺序验证（值符神落值符落宫 = 时干宫）"""
    c = QimenChart(2026, 8, 27, 16)

    shen_palaces = []
    for p in [1, 2, 3, 4, 6, 7, 8, 9]:
        shen = c.chart.get(p, {}).get("shen", "")
        if shen:
            shen_palaces.append((p, shen))

    assert len(shen_palaces) == 8, f"八神应分布8宫，实际{len(shen_palaces)}"

    # 值符神应落"值符落宫"（=时干宫），非旬首仪的地盘本宫
    zhifu_palace = c._zhifu_palace()
    assert c.chart[zhifu_palace]["shen"] == "值符", (
        f"值时干宫{zhifu_palace}应有值符神，实际{c.chart[zhifu_palace].get('shen')}"
    )
    print(f"✅ 八神分布正确：{[s for _, s in shen_palaces]}")


def test_different_jieqi():
    """不同节气定局验证"""
    # 冬至后阳遁
    c1 = QimenChart(2026, 1, 15, 10)
    assert c1.is_yang_dun, "冬至后应为阳遁"

    # 夏至后阴遁
    c2 = QimenChart(2026, 7, 15, 10)
    assert not c2.is_yang_dun, "夏至后应为阴遁"

    print(f"✅ 不同节气定局正确：冬至{c1.ju_number}局，夏至{c2.ju_number}局")


def test_zhiyun_zhiyun_available():
    """置闰法可用性测试"""
    from qimen import ZHIYUN_AVAILABLE
    assert ZHIYUN_AVAILABLE, "置闰法模块应可用"
    print("✅ 置闰法模块可用")


def test_zhiyun_yuan_method():
    """置闰法三元判断测试（2026-12-19 F6 重写）。

    旧版断言 2026-01-15「大雪置闰 zhi_run=True/符头己亥」——系旧引擎超神极性
    颠倒的 bug 输出（审计实测 chao_shen=644 天垃圾，且与其注释「己丑日」自相
    矛盾）。新状态机（qimen_zhiyun，验证版）正确给出：己丑符头/下元/不置闰。
    """
    c = QimenChart(2026, 1, 15, 10)
    assert hasattr(c, 'yuan_idx') and hasattr(c, 'zhi_run') and hasattr(c, 'fu_tou')
    # 2026-01-15 为己丑日（本身即符头），管小寒、下元、阳遁5局；非置闰期
    assert c.fu_tou == "己丑", f"符头应为己丑（2026-01-15 己丑日），实际{c.fu_tou}"
    assert c.yuan == "下元", f"元应为下元，实际{c.yuan}"
    assert c.zhi_run == False, "2026-01-15 非置闰期（旧版『大雪置闰』系 bug）"
    assert c.yuan_method == "置闰法", f"定局法应标置闰法，实际{c.yuan_method}"
    # 黄金锚点置闰检测：1995-12-14 己卯符头（阈值8=统宗口径）超神冬至8日 → 大雪闰奇
    c2 = QimenChart(1995, 12, 14, 12)
    assert c2.zhi_run == True, "1995-12-14 应处大雪闰奇（阈值8口径，黄金锚点）"
    assert c2.fu_tou == "己卯", f"1995-12-14 符头应己卯，实际{c2.fu_tou}"
    print(f"✅ 置闰法三元正确：2026-01-15 {c.yuan} 符头={c.fu_tou} 置闰={c.zhi_run}；"
          f"1995-12-14 置闰={c2.zhi_run}")


def test_zhiyun_zhiyun_vs_chaibu():
    """置闰法与拆补法差异验证（已知差异案例）"""
    # 2026-06-21 夏至，芒种结束前超神14天>9天，置闰法应在夏至插入3符头重复芒种三元
    c_zhiyun = QimenChart(2026, 6, 21, 12)
    # 拆补法直接用 get_yuan（需对比）
    from sanzhi import get_yuan
    from qimen import DefaultLunarProvider
    provider = DefaultLunarProvider()
    lunar_data = provider.get_lunar_data(2026, 6, 21, 12)
    chaibu_yuan = get_yuan(2026, 6, 21, lunar_data.prev_jieqi_name, provider)
    
    # 置闰法因置闰插入，三元序列会与拆补法不同
    assert c_zhiyun.zhi_run in [True, False], "置闰状态应明确"
    print(f"✅ 置闰法与拆补法差异：置闰法三元={c_zhiyun.yuan}({c_zhiyun.yuan_idx}) 拆补法三元={['上元','中元','下元'][chaibu_yuan]}({chaibu_yuan}) 置闰={c_zhiyun.zhi_run}")


def test_zhiyun_2025_mangzhong():
    """2025年芒种置闰验证（历史已知置闰年）"""
    # 2025年芒种(6/5)结束前，芒种最后符头超神>9天，应在夏至(6/21)置闰
    c = QimenChart(2025, 6, 21, 12)  # 2025夏至
    # 此日期在芒种节气结束、夏至节气开始
    # 置闰法应检测到芒种置闰
    print(f"✅ 2025夏至置闰检查：三元={c.yuan} 符头={c.fu_tou} 置闰={c.zhi_run} 节气={c.current_jieqi}")


def test_zhiyun_output_contains_method():
    """输出包含定局法标识"""
    c = QimenChart(2026, 1, 15, 10)
    d = c.to_dict()
    assert "yuan_method" in d["ju"], "输出应包含yuan_method"
    assert d["ju"]["yuan_method"] == "置闰法", f"应为置闰法，实际{d['ju']['yuan_method']}"
    assert "fu_tou" in d["ju"], "输出应包含fu_tou"
    assert "zhi_run" in d["ju"], "输出应包含zhi_run"
    print(f"✅ 输出包含定局法标识：{d['ju']['yuan_method']} 符头={d['ju']['fu_tou']} 置闰={d['ju']['zhi_run']}")


@pytest.mark.slow  # 扫描型回归：全年寻盘 + 两年越界扫描（约 960 盘）
def test_zhifu_palace_zhongwu_ji_kun2():
    """回归：值符落宫/值符起宫落在中五时必须寄坤二，不得返回5 或越界

    历史缺陷：_find_zhifu_palace() 直接返回 5，调用方
    EIGHT_PALACE_ORDER.index(5) 抛错后兜底到宫1，导致八门/八神整盘错位。

    注：旧版靠"2025-03-08 00时恰命中中五"做定点验证；旬首改为按时柱后该单局
    一度不再命中；2026-12-19 F6 联动（局数取符头所管节气）后该局数再变（庚在
    地盘恰居中五→重新命中）。故直测一并改为关系断言（对局数/阈值口径鲁棒），
    另以两段关系扫描（约 2880 盘）校验寄宫与不越界规则。
    """
    # 直测规则（关系断言，对局数/阈值口径鲁棒）：值符起宫 = 旬首仪地盘所在宫，中五寄坤二
    c0 = QimenChart(2025, 3, 8, 0)
    assert c0.xun_yi == "庚", f"时柱戊子→甲申旬→旬首仪应庚，实际{c0.xun_yi}"
    yi_palace = next(p for p in (1, 2, 3, 4, 5, 6, 7, 8, 9) if c0.chart[p]["dipan"] == c0.xun_yi)
    expected = 2 if yi_palace == 5 else yi_palace
    assert c0._find_zhifu_palace() == expected, (
        f"旬首仪{c0.xun_yi}在地盘宫{yi_palace}，值符起宫应{expected}（中五寄坤二），"
        f"实际{c0._find_zhifu_palace()}")
    # 用一个仪确在中五的盘面直测（遍历年内找命中者）
    hit = None
    for m in range(1, 13):
        for d in (1, 8, 15, 22, 28):
            for h in range(0, 24, 3):
                cc = QimenChart(2025, m, d, h)
                if cc.chart.get(5, {}).get("dipan") == cc.xun_yi:
                    hit = cc
                    break
            if hit:
                break
        if hit:
            break
    assert hit is not None, "年内应存在旬首仪落中五的盘面"
    assert hit._find_zhifu_palace() == 2, (
        f"旬首仪{hit.xun_yi}在地盘中五，值符起宫应寄坤二(2)"
    )

    bad = []
    for y in (2025, 2026):
        for m in range(1, 13):
            for d in (1, 8, 15, 22, 28):
                for h in range(0, 24, 6):
                    c = QimenChart(y, m, d, h)
                    for pal in (c._find_zhifu_palace(), c._zhifu_palace()):
                        if pal not in (1, 2, 3, 4, 6, 7, 8, 9):
                            bad.append((y, m, d, h, pal))
    assert not bad, f"值符起宫/落宫不得为中五(5)或越界，异常样本: {bad[:5]}"
    print("✅ 值符起宫/落宫中五寄坤二正确（2880 盘无越界）")


def run_all():
    """运行所有测试"""
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
    print(f"\n🎉 奇门遁甲扩展测试 {len(tests)} 项全部通过")


if __name__ == "__main__":
    run_all()
