# -*- coding: utf-8 -*-
"""四轨命理运算引擎 · 公开版自检（仅使用合成示例资料，不含任何个人数据）。

用法：
    python scripts/selftest.py
    python scripts/fourfold_engine.py --selftest
"""
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fourfold_engine as E  # noqa: E402


def _eq(name, got, want, tol=None):
    ok = (abs(got - want) <= tol) if tol is not None else (got == want)
    print(("  PASS  " if ok else "  FAIL  ") + name + " -> " + repr(got))
    return ok


def _raises(name, fn, exc=ValueError):
    try:
        fn()
    except exc:
        print("  PASS  " + name + " -> raised " + exc.__name__)
        return True
    except Exception as e:  # noqa: BLE001
        print("  FAIL  " + name + " -> wrong exception " + repr(e))
        return False
    print("  FAIL  " + name + " -> no exception")
    return False


def run_all():
    ok = True
    print("四轨命理运算引擎 v2.2.0 · 公开版自检")

    jd = E.jd_from_utc(2000, 1, 1, 12.0)
    ok &= _eq("JD(2000-01-01 12:00 UT) = 2451545.0", jd, 2451545.0, 1e-6)

    sun = E.sun_apparent_lon(jd)
    ok &= _eq("太阳视黄经 2000-01-01 12UT ≈ 280.37°", sun, 280.37, 0.05)

    ay = E.ayanamsa_lahiri(jd)
    ok &= _eq("Lahiri 近似 ayanamsa J2000 ≈ 23.85320°", ay, 23.85320, 1e-4)

    dp, jdn = E.day_pillar(E.jd_from_utc(2000, 1, 1, 4.0))
    ok &= _eq("日柱 2000-01-01（当地正午）JDN", jdn, 2451545)
    ok &= _eq("日柱 2000-01-01（当地正午）干支", dp, "戊午")

    dp2, jdn2 = E.day_pillar(E.jd_from_utc(2000, 3, 1, 4.0))
    ok &= _eq("日柱 2000-03-01（60 日后）JDN", jdn2, 2451605)
    ok &= _eq("日柱 2000-03-01 同柱（六十甲子循环）", dp2, "戊午")

    p = E.four_pillars(E.jd_from_utc(2000, 1, 1, 4.0))
    ok &= _eq("四柱 2000-01-01 12:00 CST 年柱（立春前）", p["year"], "己卯")
    ok &= _eq("四柱 2000-01-01 12:00 CST 月柱", p["month"], "丙子")
    ok &= _eq("四柱 2000-01-01 12:00 CST 日柱", p["day"], "戊午")
    ok &= _eq("四柱 2000-01-01 12:00 CST 时柱", p["hour"], "戊午")

    h = E.whole_sign_houses(108.0)
    ok &= _eq("整宫制：上升巨蟹座内 → 第 1 宫宫头 90°", h[0], 90.0, 1e-9)
    ok &= _eq("整宫制：12 宫数量", len(h), 12)

    ok &= _eq("九星 2026 = 二黑土", (E.kyusei_year(2026), E.kyusei_name(2026)), (2, "二黑土"))
    ok &= _eq("九星 2027 = 一白水", (E.kyusei_year(2027), E.kyusei_name(2027)), (1, "一白水"))

    # ---- 时区与真太阳时（P0-07）----
    ok &= _eq("local_to_utc 东八区正午 = UT 04:00",
              E.local_to_utc(2000, 1, 1, 12.0, 8.0), E.jd_from_utc(2000, 1, 1, 4.0), 1e-9)
    ok &= _eq("local_to_utc 纽约（UTC-5）正午 = UT 17:00",
              E.local_to_utc(2000, 1, 1, 12.0, -5.0), E.jd_from_utc(2000, 1, 1, 17.0), 1e-9)
    ok &= _eq("真太阳时经度差基准随 tz 走（-74E @ UTC-5 → +4min）",
              E.true_solar_time_detail(2000, 1, 1, 12.0, -5.0, -74.0)["longitude_minutes"], 4.0, 1e-9)

    # ---- 日本轨（P0-03/P0-04）----
    jd_before = E.local_to_utc(2026, 2, 3, 12.0, 8.0)
    jd_after = E.local_to_utc(2026, 2, 5, 12.0, 8.0)
    ok &= _eq("九星立春前 2026-02-03 属 2025 三碧木",
              (E.kyusei_year_at(jd_before)["year"], E.kyusei_year_at(jd_before)["num"]), (2025, 3))
    ok &= _eq("九星立春后 2026-02-05 属 2026 二黑土",
              (E.kyusei_year_at(jd_after)["year"], E.kyusei_year_at(jd_after)["num"]), (2026, 2))
    lichun = E.find_solar_term(315, E.jd_from_utc(2026, 2, 4, 0.0))
    ok &= _eq("九星立春精确交界 -1 分钟", E.kyusei_year_at(lichun - 1.0 / 1440.0)["year"], 2025)
    ok &= _eq("九星立春精确交界 +1 分钟", E.kyusei_year_at(lichun + 1.0 / 1440.0)["year"], 2026)

    km = E.kyusei_month(target_jd=E.local_to_utc(2026, 2, 5, 12.0, 8.0))
    ok &= _eq("流月九星 2026 寅月 = 五黄土", (km["num"], km["name"], km["mode"]), (5, "五黄土", "solar_terms"))
    km2 = E.kyusei_month(target_jd=E.local_to_utc(2026, 3, 10, 12.0, 8.0))
    ok &= _eq("流月九星 2026 卯月 = 四绿木（按节气月）", km2["num"], 4)
    ok &= _eq("流月九星 (2026,2) 公历近似仍为五黄", E.kyusei_month(2026, 2)["num"], 5)

    n1 = E.nakshatra_27_at(1, 1, "modern_27")
    ok &= _eq("27 宿现代表 正月初一 = 室（第23宿）", (n1["computable"], n1["name"], n1["index"]), (True, "室", 23))
    ok &= _eq("27 宿现代表 正月初五 = 胃（第27宿）", E.nakshatra_27_at(1, 5, "modern_27")["name"], "胃")
    w15 = E.nakshatra_27_at(2, 15, "wangsu_27")
    ok &= _eq("27 宿望宿法 二月十五 = 角", (w15["computable"], w15["name"], w15["index"]), (True, "角", 12))
    ok &= _eq("27 宿望宿法 二月十三（逆数）= 翼", E.nakshatra_27_at(2, 13, "wangsu_27")["name"], "翼")
    ok &= _eq("27 宿望宿法 二月十七（顺数）= 氐", E.nakshatra_27_at(2, 17, "wangsu_27")["name"], "氐")
    ok &= _eq("27 宿缺农历 → 不可算，不猜", E.nakshatra_27_at(None, None)["computable"], False)
    ok &= _eq("27 宿未内置表 → 不可算", E.nakshatra_27_at(1, 1, "datang_28")["computable"], False)

    # ---- 西占轨（P0-05）----
    ok &= _eq("福点 task 日生 = Asc+Sun−Moon", E.pars_fortuna(100, 10, 200, "diurnal", "task_given"), 270.0)
    ok &= _eq("福点 task 夜生 = Asc+Moon−Sun", E.pars_fortuna(100, 10, 200, "nocturnal", "task_given"), 290.0)
    ok &= _eq("福点 valens 日生 = Asc+Moon−Sun", E.pars_fortuna(100, 10, 200, "diurnal", "valens"), 290.0)
    ok &= _eq("福点 ptolemy 昼夜固定", E.pars_fortuna(100, 10, 200, "nocturnal", "ptolemy"), 290.0)
    ok &= _raises("福点未知公式 → ValueError", lambda: E.pars_fortuna(100, 10, 200, "diurnal", "ptolemy_diurnal"))

    f_day = E.firdaria(40.0, "diurnal")
    ok &= _eq("Firdaria 日生 40 岁 = Saturn 主期", f_day["lord"], "Saturn")
    ok &= _eq("Firdaria 日生 40 岁子期按 Chaldean 起 Saturn", f_day["sublord"], "Saturn")
    f_na = E.firdaria(43.0, "nocturnal", node_position="A")
    ok &= _eq("Firdaria 夜生 A 43 岁 = Sun 主期/子期 Mercury", (f_na["lord"], f_na["sublord"]), ("Sun", "Mercury"))
    f_nb = E.firdaria(40.0, "nocturnal", node_position="B")
    ok &= _eq("Firdaria 夜生 B 40 岁 = NN 节点期", f_nb["lord"], "NN")
    ok &= _eq("Firdaria 节点期不切 L2", f_nb["sublord"], None)
    ok &= _eq("Firdaria 夜生 B 43 岁 = SN 节点期", E.firdaria(43.0, "nocturnal", node_position="B")["lord"], "SN")
    ok &= _raises("Firdaria 未知子期规则 → ValueError", lambda: E.firdaria(20.0, "diurnal", "weighted"))

    dasha = E.vimshottari(jd, 120.0, depth=1)
    ok &= _eq("Vimshottari 一轮总年数", dasha.get("total_years"), 120)

    prof = E.load_profile(None)
    ok &= _eq("默认读取 profiles/example-profile.yaml", prof.get("id"), "example-profile")
    ok &= _eq("示例 profile 为合成日期", prof.get("birth", {}).get("local"), "1990-01-01T12:00:00")

    res = E.compute(prof, None, "public selftest", backend="standish")
    ok &= _eq("compute() profile_id", res.get("profile_id"), "example-profile")
    ok &= _eq("compute() 四轨齐全",
              all(k in res for k in ("track_1_bazi", "track_2_jyotish",
                                     "track_3_japanese", "track_4_western")), True)
    fp = res["track_1_bazi"]["four_pillars"]
    ok &= _eq("示例盘四柱（己巳 丙子 丙寅 甲午）",
              [fp["year"], fp["month"], fp["day"], fp["hour"]],
              ["己巳", "丙子", "丙寅", "甲午"])
    ok &= _eq("示例盘存在吉凶判语隔离标记 synthesis_signals",
              "synthesis_signals" in res, True)
    ok &= _eq("输出 ayanamsa 模式显式标注线性近似",
              res["astronomy"]["ayanamsa_mode"], "LAHIRI_LINEAR_APPROX")
    ok &= _eq("输出 locks_hash 为 16 位十六进制",
              isinstance(res.get("locks_hash"), str) and len(res["locks_hash"]) == 16, True)
    t4 = res["track_4_western"]
    ok &= _eq("示例盘福点按锁参 task_given 输出", t4["pars_fortuna"]["formula"], "task_given")
    ok &= _eq("示例盘 Firdaria 输出夜生序列元数据字段存在",
              "sequence" in t4["firdaria"] and "node_position" in t4["firdaria"], True)
    t3 = res["track_3_japanese"]
    ok &= _eq("示例盘九星年按立春界（1990-01-01 → 1989 三碧木）",
              (t3["year"], t3["kyusei"], t3["kyusei_num"]), (1989, "三碧木", 3))
    ok &= _eq("示例盘九星流月按节气月（1990-01-01 小寒前 → 子月，第11月）",
              t3["kyusei_month"]["solar_month_index"], 11)
    ok &= _eq("示例盘 27 宿字段为字典（缺农历时可复算=False）",
              isinstance(t3["nakshatra_27"], dict) and "computable" in t3["nakshatra_27"], True)

    # 非东八区：同一钟点 2000-01-01 12:00 纽约，日柱/时柱仍按当地日期
    prof_ny = copy.deepcopy(prof)
    prof_ny["id"] = "synthetic-ny"
    prof_ny["birth"]["local"] = "2000-01-01T12:00:00"
    prof_ny["birth"]["tz_offset_hours"] = -5.0
    prof_ny["birth"]["lon_east"] = -74.006
    prof_ny["birth"]["lat_north"] = 40.7128
    prof_ny["birth"]["true_solar_time"] = False
    res_ny = E.compute(prof_ny, E.local_to_utc(2000, 2, 28, 12.0, -5.0),
                       "tz selftest", backend="standish")
    fpn = res_ny["track_1_bazi"]["four_pillars"]
    ok &= _eq("非东八区示例本地日/时柱 = 戊午/戊午",
              [fpn["day"], fpn["hour"]], ["戊午", "戊午"])
    ok &= _eq("非东八区目标日期按 profile 时区 = 2000-02-28",
              res_ny["target_local_date"], "2000-02-28")

    # Manglik 28 岁豁免
    pos_m = {"Mars": 90.0, "Jupiter": 150.0, "Moon": 0.0, "Venus": 0.0}
    m_under = E.manglik_status(pos_m, 0.0, age=27)
    m_over = E.manglik_status(pos_m, 0.0, age=28)
    ok &= _eq("Manglik 27 岁仍 active", (m_under["manglik"], m_under["active"]), (True, True))
    ok &= _eq("Manglik 28 岁豁免生效", (m_over["manglik"], m_over["active"]), (True, False))

    syn = E.synergy_report(prof, prof, None, backend="standish")
    ok &= _eq("synergy_report 可运行且返回跨盘四柱键",
              all(k in syn.get("bazi_pairs", {}) for k in ("year", "month", "day", "hour")), True)

    print("=" * 56)
    if ok:
        print("ALL PASS")
        return 0
    print("FAILED")
    return 1


if __name__ == "__main__":
    sys.exit(run_all())