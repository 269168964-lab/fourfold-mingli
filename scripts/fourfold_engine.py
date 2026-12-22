# -*- coding: utf-8 -*-
"""
四轨命理运算与合参框架 · 可运行引擎 v2.2.0

设计纪律（对应 references/research/06-computation.md 已确认错误）：
  E01 Whole Sign 宫头 = floor(asc/30)*30，不用上升度数当宫头（旧脚本等宫制冒充整宫制）
  E02 九星单一 1-based 数组，基准 2026 = 二黑土
  E03 零硬编码本命盘，全部由 profile 实时算
  E04 节气统一用太阳【视】黄经，不用 J2000 几何黄经
  E05 Jupiter/Saturn 补 b/c/s/f 附加项（JPL Standish 表）
  E06 Profile -> engine.compute() 薄壳
  E07 ayanamsa J2000 基准 = 23.85320°（本框架锁参；纯 Python 为线性近似 B 级，非 true Lahiri）

精度声明：默认 backend=auto；无 Node/pyswisseph 时回退纯 Python（月亮 60 项 + Standish 行星），
行星黄经约角分量级；适用年份 1800–2050，超出范围禁止用近似根数输出行星位置。
时间：所有日期换算显式使用 profile 的 tz_offset_hours，不再在四柱/流运/目标日写死东八区。

版本：v2.2.0（2026-12-22 公开整理版：修日本 27 宿历日表、九星立春/流月、西占福点/Firdaria、
印占 ayanamsa 口径、全链时区硬编码，并清理被覆盖的旧定义）。

用法：
  python fourfold_engine.py --date 2026-11-14 --question "我什么时候结婚"
  python fourfold_engine.py --date 2026-11-14 --format json
  python fourfold_engine.py --selftest
"""
import sys, math, json, argparse, datetime as _dt, hashlib

# v2.0.0 pythonw guard: GUI-subsystem scheduled tasks have stdout/stderr=None
for _s in ("stdout", "stderr"):
    _o = getattr(sys, _s, None)
    if _o is not None and hasattr(_o, "reconfigure"):
        try:
            _o.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

D2R = math.pi / 180.0
SY = 365.2425
J2000 = 2451545.0


def norm(x):
    return x % 360.0


def sind(x):
    return math.sin(x * D2R)


def cosd(x):
    return math.cos(x * D2R)


# ---------------------------------------------------------------- 时间
def jd_from_utc(y, m, d, h=0.0, calendar="gregorian"):
    """公历(1582-10-15 后)日期 + UT 时 -> JD(UT)。儒略历分支见 calendar='julian'。"""
    yy, mm = y, m
    if mm <= 2:
        yy -= 1
        mm += 12
    A = yy // 100
    if calendar == "julian":
        B = 0
    else:
        B = 2 - A + A // 4
    return int(365.25 * (yy + 4716)) + int(30.6001 * (mm + 1)) + d + B - 1524.5 + h / 24.0


def jd_to_date(jd, tz_offset=0.0, calendar="gregorian"):
    """JD -> (Y, M, D_float)，显式时区。与 jd_from_utc 对称。"""
    z = jd + 0.5 + tz_offset / 24.0
    Z = int(z)
    F = z - Z
    if calendar == "julian" or Z < 2299161:
        A = Z
    else:
        a = int((Z - 1867216.25) / 36524.25)
        A = Z + 1 + a - a // 4
    B = A + 1524
    C = int((B - 122.1) / 365.25)
    D = int(365.25 * C)
    E = int((B - D) / 30.6001)
    day = B - D - int(30.6001 * E) + F
    mon = E - 1 if E < 14 else E - 13
    yr = C - 4716 if mon > 2 else C - 4715
    return yr, mon, day


def local_to_utc(y, m, d, h, tz_offset=8.0, lon_east=None, use_eot=False):
    """墙上钟点 -> JD(UT)。use_eot=True 时做【经度时差】修正（锁参后不可改）。

    标准子午线按 tz_offset*15° 计算（东八区=120°E，东九区=135°E，纽约=-75°），
    不再写死 120°E。方向：观测地在标准子午线以西时地方真太阳时比钟表晚，
    故加 (lon_east - tz_offset*15)*4 分钟。
    〔待核〕本函数仅做经度时差；完整真太阳时由 compute() 另加均时差 EoT。
    """
    jd = jd_from_utc(y, m, d, h - tz_offset)
    if use_eot and lon_east is not None:
        jd += (lon_east - tz_offset * 15.0) * 4.0 / 1440.0
    return jd


def ut_to_tt(jd_ut):
    """UT -> TT。standish 后端用近似 ΔT；装 swisseph 后应改 swe_deltat。"""
    y = jd_to_date(jd_ut)[0] + (jd_to_date(jd_ut)[1] - 7) / 12.0
    # NASA/Espenak 简化式，2000-2050 区间误差 < 1s，够本框架 B 级用途
    t = y - 2000
    delta_t = 62.92 + 0.32217 * t + 0.005589 * t * t
    return jd_ut + delta_t / 86400.0


# ---------------------------------------------------------------- 天文
# JPL Standish 近似轨道根数 (1800-2050)，a,e,I,L,peri,node + 每世纪变化率
ELEM = {
    "Mercury": (0.38709927, 0.20563593, 7.00497902, 252.25032350, 77.45779628, 48.33076593,
                0.00000037, 0.00001906, -0.00594749, 149472.67411175, 0.16047689, -0.12534081),
    "Venus":   (0.72333566, 0.00677672, 3.39467605, 181.97909950, 131.60246718, 76.67984255,
                0.00000390, -0.00004107, -0.00078890, 58517.81538729, 0.00268329, -0.27769418),
    "Earth":   (1.00000261, 0.01671123, -0.00001531, 100.46457166, 102.93768193, 0.0,
                0.00000562, -0.00004392, -0.01294668, 35999.37244981, 0.32327364, 0.0),
    "Mars":    (1.52371034, 0.09339410, 1.84969142, -4.55343205, -23.94362959, 49.55953891,
                0.00001847, 0.00007882, -0.00813131, 19140.30268499, 0.44441088, -0.29257343),
    "Jupiter": (5.20288700, 0.04838624, 1.30439695, 34.39644051, 14.72847983, 100.47390909,
                -0.00011607, -0.00013253, -0.00183714, 3034.74612775, 0.21252668, 0.20469106),
    "Saturn":  (9.53667594, 0.05386179, 2.48599187, 49.95424423, 92.59887831, 113.66242448,
                -0.00125060, -0.00050991, 0.00193609, 1222.49362201, -0.41897216, -0.28867794),
}

# JPL 表 b/c/s/f 附加项：M = L - peri + b*T^2 + c*cos(f*T) + s*sin(f*T)
# 仅七政需要 Jupiter / Saturn。系数按 Standish 表；标注〔待核〕：须与官方 PDF 逐位核对。
EXTRA_TERMS = {
    "Jupiter": (-0.00012452, 0.06064060, -0.35635438, 38.35125000),
    "Saturn":  (0.00025899, -0.13434469, 0.87320147, 38.35125000),
}


def _try_swisseph():
    try:
        import swisseph as swe
        return swe
    except Exception:
        return None


def planet_helio(name, T, with_extra_terms=True):
    a, e, I, L, p, node, da, de, dI, dL, dp, dn = ELEM[name]
    a += da * T; e += de * T; I += dI * T; L += dL * T; p += dp * T; node += dn * T
    M = norm(L - p)
    if M > 180:
        M -= 360
    if with_extra_terms and name in EXTRA_TERMS:
        b, c, s, f = EXTRA_TERMS[name]
        M += b * T * T + c * cosd(f * T) + s * sind(f * T)
    E = M * D2R
    for _ in range(20):
        dE = (E - e * math.sin(E) - M * D2R) / (1 - e * math.cos(E))
        E -= dE
        if abs(dE) < 1e-12:
            break
    xv = a * (math.cos(E) - e)
    yv = a * math.sqrt(1 - e * e) * math.sin(E)
    v = math.atan2(yv, xv)
    r = math.hypot(xv, yv)
    w = (p - node) * D2R
    om = node * D2R
    inc = I * D2R
    x = r * (math.cos(om) * math.cos(v + w) - math.sin(om) * math.sin(v + w) * math.cos(inc))
    y = r * (math.sin(om) * math.cos(v + w) + math.cos(om) * math.sin(v + w) * math.cos(inc))
    z = r * (math.sin(v + w) * math.sin(inc))
    return x, y, z


def sun_apparent_lon(jd_ut):
    """太阳【视】黄经（Meeus 低精度 + 章动/光行差）。节气与四柱统一用此口径（修 E04）。"""
    T = (jd_ut - J2000) / 36525.0
    L0 = 280.46646 + 36000.76983 * T + 0.0003032 * T * T
    M = 357.52911 + 35999.05029 * T - 0.0001537 * T * T
    C = ((1.914602 - 0.004817 * T - 0.000014 * T * T) * sind(M)
         + (0.019993 - 0.000101 * T) * sind(2 * M)
         + 0.000289 * sind(3 * M))
    om = 125.04 - 1934.136 * T
    return norm(L0 + C - 0.00569 - 0.00478 * sind(om))


def ayanamsa_lahiri(jd_ut, ayan_t0=23.85320, variant="IAE_APPROX"):
    """Lahiri/Chitrapaksha 锁定参考值的线性近似（B 级；非 Swiss Ephemeris true Lahiri）。

    J2000 锚点 = 23.85320°（本框架 v2.1.0 起锁参；旧 23.857092° 含冻结章动已废弃）。
    岁差率 0.0139722°/年。1800–2050 内误差为角秒量级；需要严格 A 级 true Lahiri 时
    应使用 Swiss Ephemeris 并复核。variant 仅作来源标签保留，不改变线性实现。
    """
    return ayan_t0 + 0.0139722 * (jd_ut - J2000) / 365.25


def obliquity(jd_ut):
    T = (jd_ut - J2000) / 36525.0
    return 23.439291 - 0.0130042 * T - 0.00000016 * T * T + 0.000000504 * T ** 3


def gmst_deg(jd_ut):
    """格林尼治平恒星时（度）。"""
    d = jd_ut - J2000
    T = d / 36525.0
    return norm(280.46061837 + 360.98564736629 * d + 0.000387933 * T * T - T ** 3 / 38710000)


def solar_altitude(jd_ut, lat_north, lon_east):
    """太阳地平高度（度）。>0 = 日生盘，<0 = 夜生盘。
    旧实现用「太阳黄经 − 上升黄经」判昼夜，那是黄道弧不是地平高度，会判错。"""
    lam = sun_apparent_lon(jd_ut) * D2R
    eps = obliquity(jd_ut) * D2R
    dec = math.asin(math.sin(eps) * math.sin(lam))
    ra = math.degrees(math.atan2(math.sin(lam) * math.cos(eps), math.cos(lam)))
    H = (gmst_deg(jd_ut) + lon_east - ra) * D2R
    phi = lat_north * D2R
    return math.degrees(math.asin(math.sin(phi) * math.sin(dec)
                                 + math.cos(phi) * math.cos(dec) * math.cos(H)))


def ascendant(jd_ut, lat_north, lon_east):
    """上升点（回归黄经）。GMST + 地方恒星时 + 黄赤交角。极圈返回 None。"""
    lst = norm(gmst_deg(jd_ut) + lon_east)
    eps = obliquity(jd_ut) * D2R
    phi = lat_north * D2R
    theta = lst * D2R
    den = math.sin(theta) * math.cos(eps) + math.tan(phi) * math.sin(eps)
    if abs(math.cos(theta)) < 1e-12 and abs(den) < 1e-12:
        return None
    return norm(math.degrees(math.atan2(-math.cos(theta), den)) + 180.0)


# ---------------------------------------------------------------- 节气 / 八字
SIGNS = ["白羊", "金牛", "双子", "巨蟹", "狮子", "处女", "天秤", "天蝎", "射手", "摩羯", "水瓶", "双鱼"]
GAN = "甲乙丙丁戊己庚辛壬癸"
ZHI = "子丑寅卯辰巳午未申酉戌亥"
TERMS = [("立春", 315), ("惊蛰", 345), ("清明", 15), ("立夏", 45), ("芒种", 75), ("小暑", 105),
         ("立秋", 135), ("白露", 165), ("寒露", 195), ("立冬", 225), ("大雪", 255), ("小寒", 285)]
MONTH_ZHI = ["寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥", "子", "丑"]
# 五虎遁：年干 -> 正月(寅)月干
MONTH_FIRST_STEM = {"甲": 2, "己": 2, "乙": 4, "庚": 4, "丙": 6, "辛": 6, "丁": 8, "壬": 8, "戊": 0, "癸": 0}
# 五鼠遁：日干 -> 子时天干
HOUR_FIRST_STEM = {"甲": 0, "己": 0, "乙": 2, "庚": 2, "丙": 4, "辛": 4, "丁": 6, "壬": 6, "戊": 8, "癸": 8}
HIDDEN = {"子": ["癸"], "丑": ["己", "癸", "辛"], "寅": ["甲", "丙", "戊"], "卯": ["乙"],
          "辰": ["戊", "乙", "癸"], "巳": ["丙", "庚", "戊"], "午": ["丁", "己"],
          "未": ["己", "丁", "乙"], "申": ["庚", "壬", "戊"], "酉": ["辛"],
          "戌": ["戊", "辛", "丁"], "亥": ["壬", "甲"]}
SIS = {"甲": "比肩", "乙": "劫财", "丙": "食神", "丁": "伤官", "戊": "偏财", "己": "正财",
       "庚": "七杀", "辛": "正官", "壬": "偏印", "癸": "正印"}
WX_G = {"甲": "木", "乙": "木", "丙": "火", "丁": "火", "戊": "土", "己": "土",
        "庚": "金", "辛": "金", "壬": "水", "癸": "水"}


def fmt(lon):
    l = norm(lon)
    return "%s%5.2f°" % (SIGNS[int(l // 30)], l % 30)


def find_solar_term(target_deg, guess_jd, tol_days=1e-8):
    """求太阳【视】黄经达到 target_deg 的 JD(UT)。
    视黄经单调递增，故 diff 在根处由负翻正；窗口收窄到 ±8 天避免收敛到相邻节气（间隔约 15.2 天）。"""
    def diff(j):
        return (sun_apparent_lon(j) - target_deg + 180) % 360 - 180
    lo, hi = guess_jd - 8.0, guess_jd + 8.0
    if diff(lo) > 0 or diff(hi) < 0:
        raise ValueError("节气初猜不在 ±8 天内: target=%s guess_jd=%s" % (target_deg, guess_jd))
    for _ in range(90):
        mid = (lo + hi) / 2.0
        if diff(mid) > 0:
            hi = mid
        else:
            lo = mid
        if hi - lo < tol_days:
            break
    return (lo + hi) / 2.0


def term_jd(year, idx):
    """第 idx 个节气（0=立春 .. 11=小寒）在该年的 JD(UT)。"""
    name, deg = TERMS[idx]
    guess_month = [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 1][idx]
    yy = year if guess_month >= 2 else year + 1
    guess_day = [4, 6, 5, 6, 6, 7, 8, 8, 8, 7, 7, 5][idx]
    return find_solar_term(deg, jd_from_utc(yy, guess_month, guess_day, 0.0))


def day_pillar(jd_ut, tz_offset=8.0):
    """日柱：以【当地民用日】的 JDN 计算。之前直接用 UT 的 JDN 会差一天（23:xx UT
    对应次日北京时间），属时区错误，故先还原本地日历日期再取 JDN。"""
    Y, M, Df = jd_to_date(jd_ut, tz_offset)
    D = int(Df)
    jdn = int(jd_from_utc(Y, M, D, 0.0) + 0.5)
    i = (jdn + 49) % 60
    return GAN[i % 10] + ZHI[i % 12], jdn


def four_pillars(jd_ut, year_boundary="lichun", day_boundary="zi_initial",
                 term_reference_jd=None, tz_offset=8.0):
    """四柱。年界立春、月界节气(定气)、日柱 (JDN+49)%60、时柱五鼠遁。
    day_boundary='zi_initial' 时 23:00 起换日；'zi_midnight' 时 00:00 换日。

    jd_ut          ：用于定年月日时（可传真太阳时修正后的时刻）
    term_reference_jd：用于判节气交接的【物理 UT 时刻】。节气是天文事件，
                      不能跟着真太阳时修正一起平移；缺省时与 jd_ut 相同。
    tz_offset      ：换算当地民用日后取日柱/时柱的时区偏移；东八区=8.0。
    """
    term_jd_base = term_reference_jd if term_reference_jd is not None else jd_ut
    Y, M, Df = jd_to_date(jd_ut, tz_offset)
    day = int(Df)
    hour = (Df - day) * 24.0
    # 子初换日：23:00 后日柱进位
    jd_for_day = jd_ut
    if day_boundary == "zi_initial" and hour >= 23.0:
        jd_for_day = jd_ut + 1.0 / 24.0
        Y2, M2, D2 = jd_to_date(jd_for_day, tz_offset)
        day = int(D2)
    # 年柱（立春界）
    lichun = find_solar_term(315, jd_from_utc(Y, 2, 4, 0.0))
    gan_year_idx = (Y - 4) % 10 if term_jd_base >= lichun else (Y - 5) % 10
    zhi_year_idx = (Y - 4) % 12 if term_jd_base >= lichun else (Y - 5) % 12
    year_p = GAN[gan_year_idx] + ZHI[zhi_year_idx]
    # 月柱：找出生前最后一个「节」(12 节，非中气)，取 <= 生日的最大者
    best = (-1e18, 0)
    for yy in (Y - 1, Y, Y + 1):
        for k in range(12):
            tj = term_jd(yy, k)
            if tj <= term_jd_base and tj > best[0]:
                best = (tj, k)
    month_idx = best[1]
    month_zhi = MONTH_ZHI[month_idx]
    first = MONTH_FIRST_STEM[year_p[0]]
    month_gan = GAN[(first + month_idx) % 10]
    month_p = month_gan + month_zhi
    day_p, _ = day_pillar(jd_for_day, tz_offset)
    hour_idx = int((hour + 1) / 2) % 12
    hour_gan = GAN[(HOUR_FIRST_STEM[day_p[0]] + hour_idx) % 10]
    hour_p = hour_gan + ZHI[hour_idx]
    return {"year": year_p, "month": month_p, "day": day_p, "hour": hour_p,
            "term_index": month_idx, "term_name": TERMS[month_idx][0],
            "jd_ut": jd_ut, "local_hour": hour}


def ten_gods(pillars):
    d = pillars["day"][0]
    out = {}
    for k in ("year", "month", "hour"):
        g = pillars[k][0]
        out[k] = {"gan": g, "ten_god": _rel(d, g), "element": WX_G[g]}
    out["day_zhi_hidden"] = [(h, _rel(d, h)) for h in HIDDEN[pillars["day"][1]]]
    counts = {"木": 0, "火": 0, "土": 0, "金": 0, "水": 0}
    for k in ("year", "month", "day", "hour"):
        p = pillars[k]
        counts[WX_G[p[0]]] += 1
        for h in HIDDEN[p[1]]:
            counts[WX_G[h]] += 1
    out["element_counts_all"] = counts
    counts_gan = {"木": 0, "火": 0, "土": 0, "金": 0, "水": 0}
    for k in ("year", "month", "day", "hour"):
        counts_gan[WX_G[pillars[k][0]]] += 1
    out["element_counts_gan_only"] = counts_gan
    return out


def _rel(day_stem, other):
    """十神：以日主五行为基准的生克 + 阴阳同异。"""
    di = GAN.index(day_stem)
    oi = GAN.index(other)
    dwx, owx = WX_G[day_stem], WX_G[other]
    same_yin = (di % 2) == (oi % 2)
    gen = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
    ke = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}
    if owx == dwx:
        return "比肩" if same_yin else "劫财"
    if gen[dwx] == owx:
        return "食神" if same_yin else "伤官"
    if ke[dwx] == owx:
        return "偏财" if same_yin else "正财"
    if ke[owx] == dwx:
        return "七杀" if same_yin else "正官"
    if gen[owx] == dwx:
        return "偏印" if same_yin else "正印"
    return "未知"


def dayun(birth_jd, month_pillar, direction, steps=8, year_length=SY):
    """大运序列。起运岁由「出生到下一/上一节的天数 / 3」外部算好传入 qy 年。"""
    mg = GAN.index(month_pillar[0])
    mz = ZHI.index(month_pillar[1])
    out = []
    for i in range(1, steps + 1):
        g = (mg + i * direction) % 10
        z = (mz + i * direction) % 12
        out.append(GAN[g] + ZHI[z])
    return out


def qiyun_years(birth_jd, direction):
    """起运年数：顺排取下一节、逆排取上一节，3 日折 1 年。"""
    best_next, best_prev = None, None
    for yy in (jd_to_date(birth_jd)[0] - 1, jd_to_date(birth_jd)[0], jd_to_date(birth_jd)[0] + 1):
        for k in range(12):
            tj = term_jd(yy, k)
            if tj > birth_jd and (best_next is None or tj < best_next):
                best_next = tj
            if tj < birth_jd and (best_prev is None or tj > best_prev):
                best_prev = tj
    delta = (best_next - birth_jd) if direction > 0 else (birth_jd - best_prev)
    return delta / 3.0, delta


# ---------------------------------------------------------------- 印占
NAK = ["Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra", "Punarvasu", "Pushya",
       "Ashlesha", "Magha", "P.Phalguni", "U.Phalguni", "Hasta", "Chitra", "Swati", "Vishakha",
       "Anuradha", "Jyeshtha", "Mula", "P.Ashadha", "U.Ashadha", "Shravana", "Dhanishta",
       "Shatabhisha", "P.Bhadra", "U.Bhadra", "Revati"]
DASHAS = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"]
YEARS = {"Ketu": 7, "Venus": 20, "Sun": 6, "Moon": 10, "Mars": 7,
         "Rahu": 18, "Jupiter": 16, "Saturn": 19, "Mercury": 17}
SIGN_LORD = ["Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury",
             "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter"]
CN_PLANET = {"Sun": "太阳", "Moon": "月亮", "Mercury": "水星", "Venus": "金星",
             "Mars": "火星", "Jupiter": "木星", "Saturn": "土星", "Rahu": "罗睺", "Ketu": "计都"}


def nakshatra(moon_sid_lon):
    span = 360.0 / 27
    idx = int(norm(moon_sid_lon) // span)
    frac = (norm(moon_sid_lon) % span) / span
    return {"index": idx + 1, "name": NAK[idx], "lord": DASHAS[idx % 9],
            "pada": int(frac * 4) + 1, "frac": frac}


def whole_sign_houses(asc_lon):
    """整宫制：宫头 = 上升所在星座 0°。返回 12 宫宫头黄经（修 E01）。"""
    start = math.floor(norm(asc_lon) / 30.0) * 30.0
    return [norm(start + i * 30.0) for i in range(12)]


def house_of(lon, house_cusps):
    return int((norm(lon) - house_cusps[0]) % 360 // 30) + 1


def vimshottari(birth_jd, moon_sid_lon, depth=3, year_length=SY):
    nak = nakshatra(moon_sid_lon)
    lord0 = nak["lord"]
    bal = YEARS[lord0] * (1 - nak["frac"])
    seq = DASHAS
    start_i = seq.index(lord0)
    maha = []
    cur, first, i = birth_jd, True, start_i
    while len(maha) < 9:
        L = seq[i % 9]
        yrs = bal if first else YEARS[L]
        maha.append({"lord": L, "start": cur, "end": cur + yrs * year_length, "years": yrs})
        cur += yrs * year_length
        first = False
        i += 1

    def subdivide(seg, level, start_lord_idx):
        if level >= depth:
            return []
        out = []
        c, i = seg["start"], start_lord_idx
        while c < seg["end"] - 0.001:
            L = seq[i % 9]
            yrs = seg["years"] * YEARS[L] / 120.0
            e = min(c + yrs * year_length, seg["end"])
            child = {"lord": L, "start": c, "end": e, "years": yrs}
            child["sub"] = subdivide({"start": c, "end": e, "years": yrs}, level + 1, i)
            out.append(child)
            c = e
            i += 1
        return out

    for m in maha:
        m["sub"] = subdivide(m, 1, seq.index(m["lord"]))
    return {"nakshatra": nak, "balance_years": bal, "mahadashas": maha, "total_years": sum(YEARS.values())}


def darakaraka(pos, scheme=7):
    """Jaimini Karaka：度数【降序】为 Atmakaraka…最低为 Darakaraka。
    〔待核〕7 星（不含 Rahu）vs 8 星（含 Rahu，度数 30−deg）分歧由 scheme 锁定。"""
    items = [(v % 30, k) for k, v in pos.items() if k in ("Sun", "Moon", "Mercury", "Venus", "Mars", "Jupiter", "Saturn")]
    items.sort(reverse=True)
    return {"order": [CN_PLANET[k] for _, k in items],
            "darakaraka": CN_PLANET[items[-1][1]], "scheme": scheme}


def navamsa(d1_lon):
    """D9 九分盘：火象起白羊(0)、土象起摩羯(9)、风象起天秤(6)、水象起巨蟹(3)。
    〔待核〕起点流派分歧存在，本实现为 harmonic 常规法。"""
    span = 30.0 / 9
    s = int(norm(d1_lon) // 30)
    p = int((norm(d1_lon) % 30) // span)
    start = [0, 9, 6, 3][s % 4]
    return {"sign_index": (start + p) % 12, "sign": SIGNS[(start + p) % 12], "pada": p + 1}


# ---------------------------------------------------------------- 西占
FIR_DAY = [("Sun", 10), ("Venus", 8), ("Mercury", 13), ("Moon", 9), ("Saturn", 11),
           ("Jupiter", 12), ("Mars", 7), ("NN", 3), ("SN", 2)]
FIR_NIGHT_A = [("Moon", 9), ("Saturn", 11), ("Jupiter", 12), ("Mars", 7),
               ("Sun", 10), ("Venus", 8), ("Mercury", 13), ("NN", 3), ("SN", 2)]
FIR_NIGHT_B = [("Moon", 9), ("Saturn", 11), ("Jupiter", 12), ("Mars", 7),
               ("NN", 3), ("SN", 2), ("Sun", 10), ("Venus", 8), ("Mercury", 13)]
# 兼容旧导入名：夜生默认 A（交点在七曜之后）
FIR_NIGHT = FIR_NIGHT_A
CHALDEAN_RING = ["Sun", "Venus", "Mercury", "Moon", "Saturn", "Jupiter", "Mars"]


def pars_fortuna(asc, sun, moon, sect="diurnal", formula="task_given"):
    """福点。三式互斥，必须锁一种；未知公式直接报错，不静默回退。

      task_given / spirit - 任务给定式：日 Asc+Sun−Moon，夜 Asc+Moon−Sun
      valens              - Valens 主流式：日 Asc+Moon−Sun，夜 Asc+Sun−Moon
      ptolemy             - Ptolemy 固定式：昼夜一律 Asc+Moon−Sun
    """
    f = (formula or "task_given").strip().lower()
    if f in ("task", "task_given", "spirit", "spirit_mirror"):
        return norm(asc + sun - moon) if sect == "diurnal" else norm(asc + moon - sun)
    if f == "valens":
        return norm(asc + moon - sun) if sect == "diurnal" else norm(asc + sun - moon)
    if f in ("ptolemy", "ptolemy_fixed"):
        return norm(asc + moon - sun)
    raise ValueError("未知福点公式: %s（可选 task_given / valens / ptolemy）" % formula)


def profection(age, asc_sign_index):
    """Annual Profection：0 岁 = 第 1 宫，age%12 定宫。"""
    h = age % 12
    sign = SIGNS[(asc_sign_index + h) % 12]
    return {"house": h + 1, "sign": sign, "lord": SIGN_LORD[(asc_sign_index + h) % 12]}


def firdaria(age_years, sect="diurnal", subperiod="equal7", node_position="A"):
    """Firdaria 主期/子期。夜生按 node_position 选 A（节点在七曜后）或 B（节点在火星后）。
    节点期不切 L2（传统）；equal7 子期按 Chaldean 降序自当前主星起循环。"""
    if subperiod != "equal7":
        raise ValueError("仅支持 firdaria subperiod='equal7'，收到: %s" % subperiod)
    if sect == "diurnal":
        seq, seq_id, np_used = FIR_DAY, "day", "n/a"
    else:
        np_used = (node_position or "A").upper()
        if np_used == "B":
            seq, seq_id = FIR_NIGHT_B, "night_B"
        else:
            np_used = "A"
            seq, seq_id = FIR_NIGHT_A, "night_A"
    t = 0.0
    cur = None
    for L, yr in seq:
        if t <= age_years < t + yr:
            cur = {"lord": L, "start": t, "end": t + yr, "years": yr,
                   "sect": sect, "sequence": seq_id, "node_position": np_used,
                   "subperiod": subperiod}
            break
        t += yr
    if cur is None:
        return {"note": "超过 75 年周期，按波斯续期规则处理（待核）",
                "sect": sect, "sequence": seq_id, "node_position": np_used}
    if cur["lord"] in ("NN", "SN"):
        cur["sublord"] = None
        cur["sub_start"] = None
        cur["sub_end"] = None
        cur["note"] = "节点期不切 L2（传统，非 bug）"
        return cur
    seg = cur["years"] / 7.0
    idx = min(int((age_years - cur["start"]) / seg), 6)
    base = CHALDEAN_RING.index(cur["lord"])
    cur["sublord"] = CHALDEAN_RING[(base + idx) % 7]
    cur["sub_start"] = cur["start"] + idx * seg
    cur["sub_end"] = cur["start"] + (idx + 1) * seg
    return cur


# ---------------------------------------------------------------- 日本
KYUSEI = ["一白水", "二黑土", "三碧木", "四绿木", "五黄土", "六白金", "七赤金", "八白土", "九紫火"]
ROKUYO = ["先勝", "友引", "先負", "仏滅", "大安", "赤口"]


def kyusei_year(y, base_year=2026, base_num=2):
    """九星年盘，1-based 单一数组（修 E02）。2026=二黑土, 2027=一白水, 2025=三碧木。"""
    return ((base_num - (y - base_year)) % 9) or 9


def kyusei_name(y):
    return KYUSEI[kyusei_year(y) - 1]


def kyusei_year_at(jd_ut, boundary="lichun", tz_offset=8.0, base_year=2026, base_num=2):
    """给定时刻的九星暦年（立春时刻界；可选元旦/公历界），及对应年星。
    立春用太阳视黄经 315° 的物理 UT 时刻；比较不随真太阳时修正平移。"""
    y_local = int(jd_to_date(jd_ut, tz_offset)[0])
    if boundary in ("gregorian", "new_year", "元旦", "solar"):
        y_ky = y_local
        lichun_jd = None
    else:
        lichun_jd = find_solar_term(315, jd_from_utc(y_local, 2, 4, 0.0))
        y_ky = y_local if jd_ut >= lichun_jd else y_local - 1
    num = kyusei_year(y_ky, base_year, base_num)
    return {"year": y_ky, "num": num, "name": KYUSEI[num - 1],
            "boundary": boundary, "lichun_jd": round(lichun_jd, 6) if lichun_jd else None}


def _solar_month_at(jd_ut, tz_offset=8.0):
    """目标时刻所在「节」月：返回 (立春界暦年, 月序 0=寅..11=丑, 交节 JD_UT)。"""
    y_local = int(jd_to_date(jd_ut, tz_offset)[0])
    best = (-1e18, 0, y_local)
    for yy in (y_local - 1, y_local, y_local + 1):
        for k in range(12):
            tj = term_jd(yy, k)
            if tj <= jd_ut and tj > best[0]:
                best = (tj, k, yy)
    return best[2], best[1], best[0]


def kyusei_month(y=None, m=None, boundary="lichun", target_jd=None,
                 tz_offset=8.0, base_year=2026, month_base_num=5):
    """流月九星（B 级；流派分歧较大，仅作周期基准旁注）。

    以立春起寅月、2026 寅月=五黄为基准逐月逆行；传 target_jd 时按真实节气月计算；
    仅传 (y,m) 时按公历月近似（会标记 approx）。
    """
    if target_jd is not None:
        solar_year, month_idx, term_ut = _solar_month_at(target_jd, tz_offset)
        mode = "solar_terms"
    else:
        if y is None or m is None:
            raise ValueError("kyusei_month 需要 target_jd 或 (y, m)")
        # 公历近似：2 月≈寅月(0)，…，12 月≈子月(10)，1 月≈丑月(11，属前一个立春年)
        y, m = int(y), int(m)
        month_idx = (m - 2) % 12
        solar_year = y - 1 if m == 1 else y
        term_ut = None
        mode = "calendar_month_approx"
    idx = ((month_base_num - ((solar_year - base_year) * 12 + month_idx)) % 9) or 9
    return {"num": idx, "name": KYUSEI[idx - 1], "solar_year": solar_year,
            "solar_month_index": month_idx + 1, "boundary": boundary, "mode": mode,
            "term_jd_ut": round(term_ut, 6) if term_ut is not None else None,
            "note": "〔待核〕流月九星起月流派分歧；本值为 2026 寅月=五黄基准的可复算周期，仅作旁注"}


# 宿曜道 27 宿：历日标签，不是月亮黄经（禁与印占 Nakshatra 互代）
SUKUYO_NAMES_27 = ["昴", "畢", "觜", "参", "井", "鬼", "柳", "星", "張", "翼", "軫", "角",
                   "亢", "氐", "房", "心", "尾", "箕", "斗", "女", "虚", "危", "室", "壁",
                   "奎", "婁", "胃"]
SUKUYO_MONTH_START_MODERN = ["室", "奎", "胃", "畢", "参", "鬼", "張", "角", "氐", "心", "斗", "虚"]
SUKUYO_WANG_15 = ["翼", "角", "氐", "心", "箕", "女", "室", "婁", "昴", "觜", "鬼", "星"]


def nakshatra_27_at(lunar_month=None, lunar_day=None, table="modern_27", is_leap=False):
    """日本宿曜道 27 宿（本命宿）：按旧历月/日查表，输出 1..27 序号与宿名。

    支持两套内置表（互斥，不得混用）：
      modern_27  - 现代表：每月朔日宿固定（正月室…十二月虚），无牛宿，初一起逐日顺数；
      wangsu_27  - 原典十二望宿法：每月十五日望宿固定，白月 1–15 自望宿逆数、黑月 16–30 顺数。
    缺农历月日或锁用未内置的 30 日「大唐月建図（含牛）」时返回 computable=False，不猜。
    """
    out = {"table": table, "lunar_month": lunar_month, "lunar_day": lunar_day,
           "leap": bool(is_leap), "computable": False}
    try:
        lm, ld = int(lunar_month), int(lunar_day)
    except (TypeError, ValueError):
        out["reason"] = "缺农历月日：需 taibu/Node 后端提供真实农历，禁止用月亮黄经或占位替代"
        return out
    if not (1 <= lm <= 12 and 1 <= ld <= 30):
        out["reason"] = "农历月/日超出范围: %s/%s" % (lunar_month, lunar_day)
        return out
    if table in ("modern", "modern_27"):
        start = SUKUYO_NAMES_27.index(SUKUYO_MONTH_START_MODERN[lm - 1])
        idx = (start + ld - 1) % 27
        source = "日本现代本命宿表（正月室、无牛；转入月朔日宿后顺数）"
    elif table in ("wangsu", "wangsu_27", "original_wangsu_27"):
        wang = SUKUYO_NAMES_27.index(SUKUYO_WANG_15[lm - 1])
        idx = (wang - (15 - ld)) % 27 if ld <= 15 else (wang + (ld - 15)) % 27
        source = "宿曜经十二望宿（白月逆数/黑月顺数；27 宿无牛）"
    else:
        out["reason"] = "未内置的 27 宿表: %s（大唐月建図含牛 30 日原表待核，不以推测表替代）" % table
        return out
    out.update({"computable": True, "index": idx + 1, "name": SUKUYO_NAMES_27[idx],
                "source": source,
                "note": "27 宿=旧历历日标签，非月亮恒星黄经；与印占 Nakshatra 不同源"})
    return out


def rokuyo(lunar_month, lunar_day):
    """六曜。需农历月日；本函数只做 mod6，历表依赖标注〔待核〕。"""
    return ROKUYO[(lunar_month + lunar_day - 2) % 6]


# ---------------------------------------------------------------- 相位 / 行运
ASPECTS = [(0, "合"), (60, "六合"), (90, "刑"), (120, "三合"), (180, "冲")]
DEFAULT_ORBS = {"合": 8, "六合": 5, "刑": 7, "三合": 7, "冲": 8}


def aspect(lon1, lon2, orbs=None, quincunx_enabled=False):
    orbs = orbs or DEFAULT_ORBS
    d = abs(norm(lon1 - lon2))
    d = min(d, 360 - d)
    for ang, name in ASPECTS:
        if abs(d - ang) <= orbs.get(name, 0):
            return {"name": name, "angle": ang, "actual": round(d, 3), "orb": round(d - ang, 3)}
    if quincunx_enabled and abs(d - 150) <= 3:
        return {"name": "梅花", "angle": 150, "actual": round(d, 3), "orb": round(d - 150, 3)}
    return None


def equation_of_time(jd_ut):
    """均时差 EoT（分钟）= 视太阳时 − 平太阳时。NOAA 闭式，误差 < 30s。
    零依赖 math；用于真太阳时校正（±16min 量级），天文位置仍用物理 UT。
    """
    n = jd_ut - 2451545.0
    L = norm(280.460 + 0.9856474 * n)            # 平黄经 0-360
    g = math.radians(norm(357.528 + 0.9856003 * n))  # 平近点角
    lam = math.radians(L + 1.915 * math.sin(g) + 0.020 * math.sin(2 * g))
    eps = math.radians(23.439 - 0.0000004 * n)
    # atan2 归一到 (-180,180]，再与 L(0-360) 对齐
    ra = math.degrees(math.atan2(math.cos(eps) * math.sin(lam), math.cos(lam))) % 360.0
    delta = (L - ra + 180.0) % 360.0 - 180.0
    return 4.0 * delta

def true_solar_time_detail(y, m, d, h, tz_offset=8.0, lon_east=None):
    """真太阳时三要素：经度时差 + EoT，明确物理 UT 与真太阳时分离。"""
    jd_phys = local_to_utc(y, m, d, h, tz_offset, lon_east, False)
    std_meridian = tz_offset * 15.0
    lon_term = (lon_east - std_meridian) * 4.0 if lon_east is not None else 0.0
    eot = equation_of_time(jd_phys)
    jd_tst = jd_phys + (lon_term + eot) / 1440.0
    return {
        "clock_local": "%04d-%02d-%02d %02d:%02d" % (y, m, d, int(h), int(round((h % 1) * 60))),
        "longitude_minutes": round(lon_term, 3),
        "eot_minutes": round(eot, 3),
        "total_correction_minutes": round(lon_term + eot, 3),
        "jd_physical_ut": round(jd_phys, 6),
        "jd_true_solar": round(jd_tst, 6),
        "note": "天文行星/上升/节气一律用 jd_physical_ut；八字时辰用 jd_true_solar（EoT ±16min）",
    }


def dasha_at_date(dasha_obj, target_jd, tz_offset=8.0):
    """目标日所在三层 Dasha（Mahadasha / Antardasha / Pratyantardasha）起止年月。"""
    def locate(segs, jd):
        for s in segs:
            if s["start"] - 1e-6 <= jd <= s["end"] + 1e-6:
                return s
        return None

    def period(s):
        if not s:
            return None
        return {
            "lord": s["lord"],
            "lord_cn": CN_PLANET.get(s["lord"], s["lord"]),
            "start_ym": "%04d-%02d" % jd_to_date(s["start"], tz_offset)[:2],
            "end_ym": "%04d-%02d" % jd_to_date(s["end"], tz_offset)[:2],
            "years": round(s["years"], 3),
        }

    maha = locate(dasha_obj["mahadashas"], target_jd)
    antar = locate(maha.get("sub", []), target_jd) if maha else None
    praty = locate(antar.get("sub", []), target_jd) if antar else None
    return {
        "target_jd": round(target_jd, 4),
        "mahadasha": period(maha),
        "antardasha": period(antar),
        "pratyantardasha": period(praty),
        "note": "Vimshottari 三层，起止精确由月亮宿度余额递推；宫位吉凶判语另按 02-印占轨规程",
    }


def navamsa_chart(pos_sid):
    """D9 九分盘：每行星在 D9 的星座与宫位（Whole Sign 以 D9 上升定宫）。"""
    d9 = {k: navamsa(v) for k, v in pos_sid.items()}
    # D9 上升：用本命上升的 navamsa（零依赖近似，标〔待核〕流派分歧）
    return {
        "method": "harmonic 常规法（火起白羊/土起摩羯/风起天秤/水起巨蟹）",
        "planets": {k: {"sign_index": v["sign_index"], "sign": v["sign"],
                        "pada": v["pada"]} for k, v in d9.items()},
        "note": "D9 上升流派分歧〔待核〕，本实现以本命上升落 D9 星座作参考，不单独支撑结论",
    }


def whole_sign_lords(asc_sid, pos_sid):
    """十二宫宫主星（Whole Sign）：宫头星座天然主 + 宫内行星（落宫主）。"""
    cusps = whole_sign_houses(asc_sid)
    out = []
    for i in range(12):
        sign_idx = (int(cusps[i] // 30) + i) % 12 if i else int(cusps[0] // 30)
        sign_idx = int(norm(cusps[i]) // 30)
        lord = SIGN_LORD[sign_idx]
        occ = [k for k, v in pos_sid.items() if house_of(v, cusps) == i + 1]
        out.append({
            "house": i + 1,
            "sign": SIGNS[sign_idx],
            "sign_lord": lord,
            "sign_lord_cn": CN_PLANET.get(lord, lord),
            "planets_in_house": occ,
        })
    return out


def moon_transit_gochara(target_jd, target_asc_sid=None):
    """当日月亮过宫（Gochara）：恒星黄经星座 / 宿 / 宫位。"""
    ay = ayanamsa_lahiri(target_jd)
    moon_sid = norm(moon_lon(target_jd) - ay)
    sign_idx = int(moon_sid // 30)
    nak = nakshatra(moon_sid)
    house = house_of(moon_sid, whole_sign_houses(target_asc_sid)) if target_asc_sid is not None else None
    return {
        "moon_sidereal_deg": round(moon_sid, 4),
        "sign": SIGNS[sign_idx],
        "nakshatra": nak["name"],
        "nakshatra_index": nak["index"],
        "nakshatra_lord": nak["lord"],
        "pada": nak["pada"],
        "house_from_asc": house,
        "note": "月行快，Gochara 仅作短时窗参考，不单独支撑事件预测",
    }


def parse_yaml_profile(path):
    """零依赖极简 YAML 解析（本技能 profiles/*.yaml 专用：映射/列表/标量）。
    不引 PyYAML；只读本技能自带锁参文档，支持缩进映射与行内注释。
    """
    def scalar(s):
        s = s.strip()
        if " #" in s:
            s = s.split(" #", 1)[0].strip()
        if s.startswith('"') and s.endswith('"'):
            return s[1:-1]
        if s.startswith("'") and s.endswith("'"):
            return s[1:-1]
        if s.lower() in ("true", "yes"):
            return True
        if s.lower() in ("false", "no"):
            return False
        if s.lower() in ("null", "~", ""):
            return None
        try:
            return int(s)
        except ValueError:
            pass
        try:
            return float(s)
        except ValueError:
            pass
        return s

    root = {}
    stack = [(-1, root)]
    with open(path, "r", encoding="utf-8") as f:
        for raw in f:
            if not raw.strip() or raw.lstrip().startswith("#"):
                continue
            indent = len(raw) - len(raw.lstrip(" "))
            line = raw.strip()
            if ":" not in line:
                continue
            k, _, v = line.partition(":")
            k = k.strip().strip('"')
            while stack and stack[-1][0] >= indent:
                stack.pop()
            parent = stack[-1][1] if stack else root
            if v.strip() == "":
                child = {}
                parent[k] = child
                stack.append((indent, child))
            else:
                parent[k] = scalar(v)
    return {"profile": root} if "profile" not in root else root


# ---------------------------------------------------------------- 汇总
DEFAULT_PROFILE = {
    "id": "example-profile",
    "local": "1990-01-01T12:00:00", "tz_offset_hours": 8.0,
    "lon_east": 116.40, "lat_north": 39.90,
    "true_solar_time": True,
    "locks": {"ephemeris_backend": "standish", "standish_valid_year": [1800, 2050],
              "bazi": {"day_boundary": "zi_initial", "year_boundary": "lichun", "dayun_direction": "auto"},
              "jyotish": {"ayanamsa_mode": "LAHIRI", "ayanamsa_t0_deg": 23.85320,
                          "house_system": "whole_sign", "karaka_scheme": 7, "vimshottari_depth": 3},
              "japanese": {"kyusei_boundary": "lichun", "kyusei_base_year": 2026,
                           "kyusei_base_num": 2, "sukuyo_table": "modern_27",
                           "liuxing_zhanshu": "off"},
              "western": {"house_system": "whole_sign", "pars_fortuna_formula": "task_given",
                          "sect_rule": "sun_altitude", "firdaria_subperiod": "equal7",
                          "firdaria_node_position": "A", "quincunx_enabled": False}},
}


def parse_local(s):
    return _dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%S")


def _load_profile_v20(path=None):
    if not path:
        return DEFAULT_PROFILE
    with open(path, "r", encoding="utf-8") as f:
        txt = f.read()
    try:
        data = json.loads(txt)
        return data.get("profile", data)
    except Exception:
        # v2.1.0：零依赖解析本技能自带 profiles/*.yaml（不引 PyYAML）
        if path.lower().endswith((".yaml", ".yml")):
            return parse_yaml_profile(path)
        raise SystemExit("--profile 仅支持 JSON 或本技能自带 YAML 锁参文档")


# ================================================================
# v2.2.0 · 天文高精覆盖层
# ================================================================
import os as _os
import glob as _glob
import shutil as _shutil
import subprocess as _subprocess

_MOON_LR_TERMS = [
    (0, 0, 1, 0, 6288774), (2, 0, -1, 0, 1274027), (2, 0, 0, 0, 658314),
    (0, 0, 2, 0, 213618), (0, 1, 0, 0, -185116), (0, 0, 0, 2, -114332),
    (2, 0, -2, 0, 58793), (2, -1, -1, 0, 57066), (2, 0, 1, 0, 53322),
    (2, -1, 0, 0, 45758), (0, 1, -1, 0, -40923), (1, 0, 0, 0, -34720),
    (0, 1, 1, 0, -30383), (2, 0, 0, -2, 15327), (0, 0, 1, 2, -12528),
    (0, 0, 1, -2, 10980), (4, 0, -1, 0, 10675), (0, 0, 3, 0, 10034),
    (4, 0, -2, 0, 8548), (2, 1, -1, 0, -7888), (2, 1, 0, 0, -6766),
    (1, 0, -1, 0, -5163), (1, 1, 0, 0, 4987), (2, -1, 1, 0, 4036),
    (2, 0, 2, 0, 3994), (4, 0, 0, 0, 3861), (2, 0, -3, 0, 3665),
    (0, 1, -2, 0, -2689), (2, 0, -1, 2, -2602), (2, -1, -2, 0, 2390),
    (1, 0, 1, 0, -2348), (2, -2, 0, 0, 2236), (0, 1, 2, 0, -2120),
    (0, 2, 0, 0, -2069), (2, -2, -1, 0, 2048), (2, 0, 1, -2, -1773),
    (2, 0, 0, 2, -1595), (4, -1, -1, 0, 1215), (0, 0, 2, 2, -1110),
    (3, 0, -1, 0, -892), (2, 1, 1, 0, -810), (4, -1, -2, 0, 759),
    (0, 2, -1, 0, -713), (2, 2, -1, 0, -700), (2, 1, -2, 0, 691),
    (2, -1, 0, -2, 596), (4, 0, 1, 0, 549), (0, 0, 4, 0, 537),
    (4, -1, 0, 0, 520), (1, 0, -2, 0, -487), (2, 1, 0, -2, -399),
    (0, 0, 2, -2, -381), (1, 1, 1, 0, 351), (3, 0, -2, 0, -340),
    (4, 0, -3, 0, 330), (2, -1, 2, 0, 327), (0, 2, 1, 0, -323),
    (1, 1, -1, 0, 299), (2, 0, 3, 0, 294), (2, 0, -1, -2, 0),
]


def moon_lon(jd_ut):
    """月球地心视黄经 · Meeus Ch.47 完整 60 项（ELP2000-82B 截断）。

    精度：黄经约 10″ 量级（Meeus 例证 1992-04-12 0h TT 差 1.5″；UT 已转 TT），
    取代 v2.0.0 的 16 项截断（原误差约 10′–30′）。含章动 Δψ 与 A1/A2/A3
    附加项；地心盘不含视差/地形修正。
    """
    jd_tt = ut_to_tt(jd_ut)  # Meeus Ch.47 的 T 必须用 TT；修 UT 直代导致的 ~32″ 偏移
    T = (jd_tt - J2000) / 36525.0
    Lp = 218.3164477 + 481267.88123421 * T - 0.0015786 * T * T + T ** 3 / 538841 - T ** 4 / 65194000
    D = 297.8501921 + 445267.1114034 * T - 0.0018819 * T * T + T ** 3 / 545868 - T ** 4 / 113065000
    M = 357.5291092 + 35999.0502909 * T - 0.0001536 * T * T + T ** 3 / 24490000
    Mp = 134.9633964 + 477198.8675055 * T + 0.0087414 * T * T + T ** 3 / 69699 - T ** 4 / 14712000
    F = 93.2720950 + 483202.0175233 * T - 0.0036539 * T * T - T ** 3 / 3526000 + T ** 4 / 863310000
    A1 = 119.75 + 131.849 * T
    A2 = 53.09 + 479264.290 * T
    E = 1.0 - 0.002516 * T - 0.0000074 * T * T
    s = 0.0
    for d, m, mp, f, c in _MOON_LR_TERMS:
        fac = 1.0
        if abs(m) == 1:
            fac = E
        elif abs(m) == 2:
            fac = E * E
        s += c * fac * sind(d * D + m * M + mp * Mp + f * F)
    # Meeus Ch.47 附加项（1e-6 度）
    s += 3958 * sind(A1) + 1962 * sind(Lp - F) + 318 * sind(A2)
    # 章动 Δψ（Meeus Ch.22 简化式，角秒）
    om = 125.04452 - 1934.136261 * T + 0.0020708 * T * T + T ** 3 / 450000.0
    lsun = 280.4665 + 36000.7698 * T
    lmoon = 218.3165 + 481267.8813 * T
    dpsi = (-17.20 * sind(om) - 1.32 * sind(2 * lsun)
            - 0.23 * sind(2 * lmoon) + 0.21 * sind(2 * om))
    return norm(Lp + s / 1000000.0 + dpsi / 3600.0)


def moon_lon_low(jd_ut):
    """v2.0.0 的 16 项截断月亮，仅作回归对照；生产路径不得使用。"""
    T = (jd_ut - J2000) / 36525.0
    Lp = 218.3164477 + 481267.88123421 * T - 0.0015786 * T * T + T ** 3 / 538841 - T ** 4 / 65194000
    D = 297.8501921 + 445267.1114034 * T - 0.0018819 * T * T + T ** 3 / 545868 - T ** 4 / 113065000
    M = 357.5291092 + 35999.0502909 * T - 0.0001536 * T * T + T ** 3 / 24490000
    Mp = 134.9633964 + 477198.8675055 * T + 0.0087414 * T * T + T ** 3 / 69699 - T ** 4 / 14712000
    F = 93.2720950 + 483202.0175233 * T - 0.0036539 * T * T - T ** 3 / 3526000 + T ** 4 / 863310000
    s = (6.289 * sind(Mp) + 1.274 * sind(2 * D - Mp) + 0.658 * sind(2 * D) + 0.214 * sind(2 * Mp)
         - 0.186 * sind(M) - 0.114 * sind(2 * F) + 0.059 * sind(2 * D - 2 * Mp)
         + 0.057 * sind(2 * D - M - Mp) + 0.053 * sind(2 * D + Mp) + 0.046 * sind(2 * D - M)
         + 0.041 * sind(Mp - M) - 0.035 * sind(D) - 0.031 * sind(Mp + M)
         - 0.015 * sind(2 * F - 2 * D) + 0.011 * sind(Mp - 4 * D))
    return norm(Lp + s)


_NODE_CACHE = {"exe": None}
_TAIBU_CACHE = {}
_TAIBU_FAIL = {"msg": None}


def _node_exe():
    """跨平台查找 Node：FOURFOLD_NODE 环境变量 > PATH 中的 node。"""
    if _NODE_CACHE["exe"]:
        return _NODE_CACHE["exe"]
    p = _os.environ.get("FOURFOLD_NODE") or _shutil.which("node")
    if p and _os.path.isfile(p):
        _NODE_CACHE["exe"] = p
        return p
    _NODE_CACHE["exe"] = None
    return None


def taibu_ephemeris(jd_ut, local_dt=None, timeout=30):
    """调本地 taibu_ephem.cjs（astronomy-engine + lunar-javascript），返回七政与农历。"""
    key = (round(jd_ut, 9), local_dt.strftime("%Y%m%d%H%M") if local_dt else "")
    if key in _TAIBU_CACHE:
        return _TAIBU_CACHE[key]
    if _TAIBU_FAIL["msg"]:
        raise RuntimeError(_TAIBU_FAIL["msg"])
    node = _node_exe()
    if not node:
        _TAIBU_FAIL["msg"] = "node.exe not found"
        raise RuntimeError(_TAIBU_FAIL["msg"])
    helper = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "taibu_ephem.cjs")
    if not _os.path.isfile(helper):
        _TAIBU_FAIL["msg"] = "taibu_ephem.cjs not found"
        raise RuntimeError(_TAIBU_FAIL["msg"])
    cmd = [node, helper, "--jd", "%.9f" % jd_ut]
    if local_dt is not None:
        cmd += ["--y", str(local_dt.year), "--m", str(local_dt.month), "--d", str(local_dt.day),
                "--hour", str(local_dt.hour), "--minute", str(local_dt.minute)]
    try:
        proc = _subprocess.run(
            cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=timeout, creationflags=getattr(_subprocess, "CREATE_NO_WINDOW", 0))
    except Exception as e:
        _TAIBU_FAIL["msg"] = "taibu_ephem failed: %s" % e
        raise RuntimeError(_TAIBU_FAIL["msg"])
    if proc.returncode != 0:
        _TAIBU_FAIL["msg"] = "taibu_ephem exit %s: %s" % (proc.returncode, (proc.stderr or "")[-300:])
        raise RuntimeError(_TAIBU_FAIL["msg"])
    line = ""
    for ln in (proc.stdout or "").splitlines():
        if ln.strip().startswith("{"):
            line = ln.strip()
    if not line:
        _TAIBU_FAIL["msg"] = "taibu_ephem empty stdout"
        raise RuntimeError(_TAIBU_FAIL["msg"])
    data = json.loads(line)
    if not data.get("ok"):
        _TAIBU_FAIL["msg"] = "taibu_ephem: %s" % data.get("error")
        raise RuntimeError(_TAIBU_FAIL["msg"])
    _TAIBU_CACHE[key] = data
    return data


def _standish_geo(name, jd_ut):
    if name == "Sun":
        return sun_apparent_lon(jd_ut)
    if name == "Moon":
        return moon_lon(jd_ut)
    T = (jd_ut - J2000) / 36525.0
    px, py, pz = planet_helio(name, T)
    ex, ey, ez = planet_helio("Earth", T)
    # v2.1.0 P0：Standish 根数给出 J2000 黄道几何黄经，须加岁差改正到当日真春分点
    precess = (5029.0966 * T + 1.11113 * T * T) / 3600.0
    return norm(math.degrees(math.atan2(py - ey, px - ex)) + precess)


def _body_speed(name, jd_ut, func, step=0.5):
    a = func(name, jd_ut - step)
    b = func(name, jd_ut + step)
    return ((b - a + 540.0) % 360.0 - 180.0) / (2.0 * step)


def ephemeris_batch(jd_ut, backend="auto", local_dt=None):
    """统一星历入口：taibu / swisseph / meeus_high / standish。

    返回 {backend_requested, backend_used, engine, bodies, lunar, notes}。
    bodies[name] = {lon, speed_deg_per_day, retrograde, station}。
    """
    backend = (backend or "auto").lower()
    notes = []
    if backend in ("auto", "taibu"):
        try:
            data = taibu_ephemeris(jd_ut, local_dt)
            return {
                "backend_requested": backend,
                "backend_used": "taibu",
                "engine": data.get("engine", "astronomy-engine"),
                "bodies": data["bodies"],
                "lunar": data.get("lunar"),
                "notes": notes,
            }
        except Exception as e:
            notes.append("taibu 不可用，回退 meeus_high：%s" % e)
            if backend == "taibu":
                backend = "meeus_high"
    if backend in ("swisseph", "auto"):
        swe = _try_swisseph()
        if swe is not None:
            ids = {"Sun": swe.SUN, "Moon": swe.MOON, "Mercury": swe.MERCURY,
                   "Venus": swe.VENUS, "Mars": swe.MARS, "Jupiter": swe.JUPITER, "Saturn": swe.SATURN}
            bodies = {}
            for name, pid in ids.items():
                try:
                    xx = swe.calc_ut(jd_ut, pid, swe.FLG_SWIEPH | swe.FLG_SPEED)[0]
                    sp = float(xx[3])
                    bodies[name] = {"lon": norm(xx[0]), "speed_deg_per_day": sp,
                                    "retrograde": sp < 0, "station": abs(sp) < 0.01}
                except Exception:
                    bodies[name] = None
            if all(v is not None for v in bodies.values()):
                return {"backend_requested": backend, "backend_used": "swisseph",
                        "engine": "pyswisseph", "bodies": bodies, "lunar": None,
                        "notes": notes + ["swisseph 提供黄经与速度"]}
            notes.append("pyswisseph 调用失败，回退 meeus_high")
            backend = "meeus_high"
    # meeus_high：月亮走完整 60 项；七政走 Standish + 中心差分速度
    if backend not in ("meeus_high", "standish"):
        backend = "meeus_high"
    used = "meeus_high" if backend == "meeus_high" else "standish"
    bodies = {}
    for name in ("Sun", "Moon", "Mercury", "Venus", "Mars", "Jupiter", "Saturn"):
        lon = _standish_geo(name, jd_ut)
        sp = _body_speed(name, jd_ut, _standish_geo)
        bodies[name] = {"lon": lon, "speed_deg_per_day": sp,
                        "retrograde": sp < 0, "station": abs(sp) < 0.01}
    return {"backend_requested": backend, "backend_used": used,
            "engine": "meeus_high+standish" if used == "meeus_high" else "standish",
            "bodies": bodies, "lunar": None, "notes": notes}


def geo_lon(name, jd_ut, backend="auto"):
    """地心黄经（兼容入口）；高精路径统一走 ephemeris_batch。"""
    return ephemeris_batch(jd_ut, backend)["bodies"][name]["lon"]


def _orb_to_angle(lon1, lon2, angle):
    d = abs(norm(lon1 - lon2))
    d = min(d, 360.0 - d)
    return d - angle


def transit(natal_pos, target_jd, bodies=None, quincunx_enabled=False, backend="auto"):
    """目标日行运相位。新增 speed / retrograde / station / applying / separating。

    applying = 0.5 天后 orb 绝对值变小；separating = 变大。相位是否成立仍按 aspect()。
    """
    eph = ephemeris_batch(target_jd, backend)
    bodies = bodies or ["Sun", "Moon", "Mercury", "Venus", "Mars", "Jupiter", "Saturn"]
    out = []
    for b in bodies:
        meta = eph["bodies"][b]
        tl = meta["lon"]
        sp = meta.get("speed_deg_per_day", 0.0)
        for k, nl in natal_pos.items():
            a = aspect(tl, nl, quincunx_enabled=quincunx_enabled)
            if a:
                future_orb = _orb_to_angle(tl + sp * 0.5, nl, a["angle"])
                out.append({
                    "transit": b, "transit_lon": round(tl, 3), "natal": k,
                    "aspect": a["name"], "actual": a["actual"], "orb": a["orb"],
                    "speed_deg_per_day": round(sp, 4),
                    "retrograde": bool(meta.get("retrograde")),
                    "station": bool(meta.get("station")),
                    "applying": abs(future_orb) < abs(a["orb"]),
                    "phase": "applying" if abs(future_orb) < abs(a["orb"]) else "separating",
                })
    return out


# ================================================================
# v2.2.0 · 印占强度/格局/合婚覆盖层
# ================================================================

JY_EXALT = {
    "Sun": (0, 10.0), "Moon": (1, 3.0), "Mars": (9, 28.0),
    "Mercury": (5, 15.0), "Jupiter": (3, 5.0), "Venus": (11, 27.0),
    "Saturn": (6, 20.0),
}
JY_OWN = {
    "Sun": [4], "Moon": [3], "Mars": [0, 7], "Mercury": [2, 5],
    "Jupiter": [8, 11], "Venus": [1, 6], "Saturn": [9, 10],
}
JY_MOOL = {
    "Sun": (4, 0.0, 10.0), "Moon": (1, 4.0, 20.0), "Mars": (0, 0.0, 12.0),
    "Mercury": (5, 16.0, 20.0), "Jupiter": (8, 0.0, 10.0),
    "Venus": (6, 0.0, 15.0), "Saturn": (10, 0.0, 20.0),
}
JY_COMBUST = {"Moon": 12.0, "Mars": 17.0, "Mercury": 14.0, "Mercury_retro": 12.0,
              "Jupiter": 11.0, "Venus": 10.0, "Venus_retro": 8.0, "Saturn": 10.0}

NATURAL_FRIENDS = {
    "Sun": {"Moon", "Mars", "Jupiter"},
    "Moon": {"Sun", "Mercury"},
    "Mars": {"Sun", "Moon", "Jupiter"},
    "Mercury": {"Sun", "Venus"},
    "Jupiter": {"Sun", "Moon", "Mars"},
    "Venus": {"Mercury", "Saturn"},
    "Saturn": {"Mercury", "Venus"},
}
NATURAL_ENEMIES = {
    "Sun": {"Venus", "Saturn"}, "Moon": set(), "Mars": {"Mercury"},
    "Mercury": {"Moon"}, "Jupiter": {"Mercury", "Venus"},
    "Venus": {"Sun", "Moon"}, "Saturn": {"Sun", "Moon", "Mars"},
}

# 02-印占轨 §4.5 逐行表（lagna 0=白羊 .. 11=双鱼）
FUNCTIONAL_TABLE = [
    {"benefic": ["Mars", "Sun", "Jupiter"], "malefic": ["Mercury", "Saturn"],
     "kendra": ["Moon", "Venus", "Saturn"], "maraka": ["Venus"], "yk": None},
    {"benefic": ["Venus", "Mercury", "Saturn"], "malefic": ["Moon", "Venus", "Jupiter"],
     "kendra": ["Sun", "Mars", "Saturn"], "maraka": ["Mercury", "Mars"], "yk": "Saturn"},
    {"benefic": ["Mercury", "Venus", "Saturn"], "malefic": ["Sun", "Mars"],
     "kendra": ["Mercury", "Jupiter"], "maraka": ["Moon", "Jupiter"], "yk": None},
    {"benefic": ["Moon", "Mars", "Jupiter"], "malefic": ["Mercury", "Jupiter", "Venus"],
     "kendra": ["Venus", "Saturn", "Mars"], "maraka": ["Sun", "Saturn"], "yk": "Mars"},
    {"benefic": ["Sun", "Jupiter", "Mars"], "malefic": ["Venus", "Saturn", "Mercury"],
     "kendra": ["Mars", "Saturn", "Venus"], "maraka": ["Mercury", "Saturn"], "yk": "Mars"},
    {"benefic": ["Mercury", "Saturn", "Venus"], "malefic": ["Mars", "Saturn", "Moon"],
     "kendra": ["Jupiter", "Mercury"], "maraka": ["Venus", "Jupiter"], "yk": None},
    {"benefic": ["Venus", "Saturn", "Mercury"], "malefic": ["Jupiter", "Sun"],
     "kendra": ["Saturn", "Mars", "Moon"], "maraka": ["Mars"], "yk": "Saturn"},
    {"benefic": ["Mars", "Jupiter", "Moon"], "malefic": ["Saturn", "Mars", "Mercury"],
     "kendra": ["Saturn", "Venus", "Sun"], "maraka": ["Jupiter", "Venus"], "yk": None},
    {"benefic": ["Jupiter", "Mars", "Sun"], "malefic": ["Saturn", "Venus"],
     "kendra": ["Jupiter", "Mercury"], "maraka": ["Saturn", "Mercury"], "yk": None},
    {"benefic": ["Saturn", "Venus", "Mercury"], "malefic": ["Jupiter", "Mercury", "Mars"],
     "kendra": ["Mars", "Moon", "Venus"], "maraka": ["Saturn", "Moon"], "yk": "Venus"},
    {"benefic": ["Saturn", "Mercury", "Venus"], "malefic": ["Mars", "Moon", "Jupiter"],
     "kendra": ["Venus", "Sun", "Mars"], "maraka": ["Jupiter", "Sun"], "yk": "Venus"},
    {"benefic": ["Jupiter", "Moon", "Mars"], "malefic": ["Venus", "Sun", "Saturn"],
     "kendra": ["Mercury", "Jupiter"], "maraka": ["Mars", "Mercury"], "yk": None},
]


def jyotish_combustion(pos, speeds=None):
    """印占灼伤：太阳距角 ≤ 阈值。逆行的水/金用更小阈值（02 §4.3）。"""
    out = {}
    sun = pos["Sun"]
    for p in ("Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"):
        d = abs(norm(pos[p] - sun))
        d = min(d, 360.0 - d)
        retro = bool(speeds and speeds.get(p, {}).get("retrograde"))
        key = p + "_retro" if retro and p in ("Mercury", "Venus") else p
        th = JY_COMBUST.get(key, JY_COMBUST[p])
        out[p] = {"orb_deg": round(d, 4), "threshold_deg": th,
                  "combust": d <= th, "retrograde": retro}
    return out


def _friend_relation(a, b):
    if a == b:
        return "self"
    if b in NATURAL_FRIENDS.get(a, set()):
        return "friend"
    if b in NATURAL_ENEMIES.get(a, set()):
        return "enemy"
    return "neutral"


def jyotish_dignity(pos_sid):
    """印占入庙/落陷/本宫/Mūlatrikoṇa + 宫主友谊（02 §4.3）。"""
    out = {}
    for p, lon in pos_sid.items():
        if p not in JY_EXALT:
            continue
        sign = int(norm(lon) // 30)
        deg = norm(lon) % 30
        lord = SIGN_LORD[sign]
        exalt_sign, exalt_deg = JY_EXALT[p]
        deb_sign = (exalt_sign + 6) % 12
        mool = JY_MOOL.get(p)
        if mool and sign == mool[0] and mool[1] <= deg <= mool[2]:
            dignity = "moolatrikona"
        elif sign == exalt_sign:
            dignity = "exalted_exact" if abs(deg - exalt_deg) <= 1.0 else "exalted_sign"
        elif sign in JY_OWN.get(p, []):
            dignity = "own_sign"
        elif sign == deb_sign:
            dignity = "debilitated"
        else:
            dignity = "neutral"
        out[p] = {
            "sign": SIGNS[sign], "deg_in_sign": round(deg, 4),
            "sign_lord": lord, "relation_to_sign_lord": _friend_relation(p, lord),
            "dignity": dignity,
            "exalt_deg": exalt_deg if sign == exalt_sign else None,
            "debilitated": dignity == "debilitated",
        }
    return out


def functional_roles(asc_sid, pos_sid):
    """按 02 §4.5 表输出功能吉/凶/Kendra/Māraka/Yoga Kāraka，逐星不合并。"""
    lagna = int(norm(asc_sid) // 30)
    row = FUNCTIONAL_TABLE[lagna]
    out = {"lagna_sign": SIGNS[lagna], "yogakaraka": row["yk"], "planets": {}}
    for p in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"):
        roles = []
        if p == row["yk"]:
            roles.append("yogakaraka")
        if p in row["benefic"]:
            roles.append("functional_benefic")
        if p in row["malefic"]:
            roles.append("functional_malefic")
        if p in row["kendra"]:
            roles.append("kendra_lord")
        if p in row["maraka"]:
            roles.append("maraka")
        houses = []
        for h in range(1, 13):
            if SIGN_LORD[(lagna + h - 1) % 12] == p:
                houses.append(h)
        if "functional_benefic" in roles and "functional_malefic" in roles:
            role = "mixed"
        elif p == row["yk"]:
            role = "yogakaraka"
        elif "functional_benefic" in roles:
            role = "functional_benefic"
        elif "functional_malefic" in roles:
            role = "functional_malefic"
        else:
            role = "neutral"
        out["planets"][p] = {"houses_ruled": houses, "roles": roles,
                             "functional_role": role,
                             "natural": "benefic" if p in ("Jupiter", "Venus", "Mercury") else "malefic"}
    return out


def _sign_of(lon):
    return int(norm(lon) // 30)


def _house_from(ref_lon, lon):
    return int((norm(lon) - math.floor(norm(ref_lon) / 30.0) * 30.0) % 360 // 30) + 1


def detect_yogas(pos_sid, asc_sid, dignity=None, combustion=None):
    """Gajakesari / Budhaditya / Rajayoga / Dhana / Neecha Bhanga / Pancha Mahapurusha。

    只输出「条件是否成立」与理由；有力/吉凶终裁仍按 02 §4.7 标 C 级。
    """
    signs = {k: _sign_of(v) for k, v in pos_sid.items()}
    asc_sign = _sign_of(asc_sid)
    lagna = asc_sign
    dignity = dignity or jyotish_dignity(pos_sid)
    combustion = combustion or {}
    out = {"gajakesari": [], "budhaditya": [], "rajayoga": [], "dhana": [],
           "neecha_bhanga": [], "pancha_mahapurusha": [], "kemadruma": None,
           "note": "条件检测；有力/吉凶终裁属 C 级，不落布尔断言"}

    # Gaja Kesari
    jup_h = _house_from(pos_sid["Moon"], pos_sid["Jupiter"])
    if jup_h in (1, 4, 7, 10):
        out["gajakesari"].append({
            "formed": True, "jupiter_house_from_moon": jup_h,
            "strong": (dignity.get("Jupiter", {}).get("dignity") not in ("debilitated",)
                       and not combustion.get("Jupiter", {}).get("combust", False)),
            "note": "有派要求 Jupiter 非落陷/非灼伤〔待核〕",
        })
    # Budha-Aditya
    if signs["Sun"] == signs["Mercury"]:
        out["budhaditya"].append({
            "formed": True, "same_sign": SIGNS[signs["Sun"]],
            "strong": not combustion.get("Mercury", {}).get("combust", False),
            "note": "水星灼伤时力量减〔待核〕",
        })

    # Kendra / Trikona lords
    kendra_lords = {SIGN_LORD[(lagna + h - 1) % 12] for h in (1, 4, 7, 10)}
    trikona_lords = {SIGN_LORD[(lagna + h - 1) % 12] for h in (1, 5, 9)}
    for p in sorted(kendra_lords):
        for q in sorted(trikona_lords):
            if p == q:
                continue
            same = signs[p] == signs[q]
            mutual7 = ((signs[q] - signs[p]) % 12) + 1 == 7
            exchange = (SIGN_LORD[signs[p]] == q and SIGN_LORD[signs[q]] == p)
            if same or mutual7 or exchange:
                out["rajayoga"].append({
                    "kendra_lord": p, "trikona_lord": q,
                    "relation": "same_sign" if same else ("mutual_7th" if mutual7 else "exchange"),
                    "formed": True,
                })
    # Dhana
    for a, b, label in [("2", "11", "2-11"), ("5", "9", "5-9")]:
        la = SIGN_LORD[(lagna + int(a) - 1) % 12]
        lb = SIGN_LORD[(lagna + int(b) - 1) % 12]
        if la != lb and (signs[la] == signs[lb] or ((signs[lb] - signs[la]) % 12) + 1 == 7):
            out["dhana"].append({"pair": label, "lords": [la, lb],
                                 "relation": "same_sign" if signs[la] == signs[lb] else "mutual_7th",
                                 "formed": True})

    # Neecha Bhanga
    for p, d in dignity.items():
        if d.get("debilitated"):
            deb_sign = _sign_of(pos_sid[p])
            dispositor = SIGN_LORD[deb_sign]
            exalt_lord = SIGN_LORD[JY_EXALT[p][0]]
            reasons = []
            if _house_from(pos_sid["Moon"], pos_sid[dispositor]) in (1, 4, 7, 10):
                reasons.append("dispositor_in_kendra_from_moon")
            if _house_from(asc_sid, pos_sid[dispositor]) in (1, 4, 7, 10):
                reasons.append("dispositor_in_kendra_from_lagna")
            if _house_from(pos_sid["Moon"], pos_sid[exalt_lord]) in (1, 4, 7, 10):
                reasons.append("exaltation_lord_in_kendra_from_moon")
            out["neecha_bhanga"].append({
                "planet": p, "debilitated_sign": SIGNS[deb_sign],
                "dispositor": dispositor, "reasons": reasons,
                "formed": bool(reasons),
            })

    # Pancha Mahapurusha
    names = {"Mars": "Rucaka", "Mercury": "Bhadra", "Jupiter": "Hamsa",
             "Venus": "Malavya", "Saturn": "Sasa"}
    for p, nm in names.items():
        if _house_from(asc_sid, pos_sid[p]) in (1, 4, 7, 10):
            own_or_exalt = (signs[p] in JY_OWN[p] or signs[p] == JY_EXALT[p][0])
            if own_or_exalt:
                out["pancha_mahapurusha"].append({
                    "planet": p, "yoga": nm, "formed": True,
                    "house_from_lagna": _house_from(asc_sid, pos_sid[p]),
                })

    # Kemadruma：月亮 2/12 宫无行星（不含日月）
    h2 = (signs["Moon"] + 1) % 12
    h12 = (signs["Moon"] - 1) % 12
    occ2 = [p for p in signs if p not in ("Sun", "Moon") and signs[p] == h2]
    occ12 = [p for p in signs if p not in ("Sun", "Moon") and signs[p] == h12]
    out["kemadruma"] = {"formed": not occ2 and not occ12,
                        "second_house_planets": occ2, "twelfth_house_planets": occ12,
                        "note": "豁免各派不一〔待核〕"}
    return out


def dasamsa(d1_lon):
    """D10 Dasamsa：每星座 3°；阳/奇数星座同宫起，阴/偶数星座第 9 宫起。"""
    sign = int(norm(d1_lon) // 30)
    part = int((norm(d1_lon) % 30) // 3.0)
    start = sign if sign % 2 == 0 else (sign + 8) % 12
    idx = (start + part) % 12
    return {"sign_index": idx, "sign": SIGNS[idx], "part": part + 1}


def dasamsa_chart(pos_sid, asc_sid=None):
    out = {k: dasamsa(v) for k, v in pos_sid.items()}
    if asc_sid is not None:
        out["Asc"] = dasamsa(asc_sid)
    return {"method": "D10 每星座 3°；阳/奇数同宫起、阴/偶数第9宫起",
            "planets": out, "note": "D10 用于事业结构旁证，不单独支撑事件"}


def manglik_status(pos_sid, asc_sid, age=None):
    """Maṅgal/Kuja：Mars 在 Lagna/Moon/Venus 起算 1/2/4/7/8/12 宫。"""
    mars = pos_sid["Mars"]
    refs = {"lagna": asc_sid, "moon": pos_sid["Moon"], "venus": pos_sid["Venus"]}
    houses = {}
    for k, ref in refs.items():
        houses[k] = _house_from(ref, mars)
    hit = {k: h for k, h in houses.items() if h in (1, 2, 4, 7, 8, 12)}
    mars_sign = _sign_of(mars)
    own = mars_sign in JY_OWN["Mars"]
    exalt = mars_sign == JY_EXALT["Mars"][0]
    jup_sign = _sign_of(pos_sid["Jupiter"])
    jup_aspects_mars = ((mars_sign - jup_sign) % 12) + 1 in (5, 7, 9)
    exemptions = []
    if own:
        exemptions.append("mars_own_sign")
    if exalt:
        exemptions.append("mars_exalted")
    if jup_aspects_mars:
        exemptions.append("jupiter_aspects_mars")
    if age is not None and age >= 28:
        exemptions.append("age_28_plus")
    age_exempt = age is not None and age >= 28
    return {"mars_sign": SIGNS[mars_sign], "houses_from": houses,
            "hits": hit, "manglik": bool(hit),
            "active": bool(hit) and not (own or exalt or jup_aspects_mars or age_exempt),
            "exemptions": exemptions,
            "note": "南印不含2宫/或含5宫；豁免传统分歧大〔待核〕；age>=28 豁免已生效"}


# ---------------- Ashtakoot 36 分 ----------------
VARNA_BY_ELEMENT = {0: 3, 1: 2, 2: 1, 3: 4}  # fire=Kshatriya, earth=Vaishya, air=Shudra, water=Brahmin
VASHYA_GROUP = ["chatushpada", "chatushpada", "manava", "jalachara", "vanachara",
                "manava", "manava", "keeta", "chatushpada", "chatushpada",
                "manava", "jalachara"]
# 27 宿 → 14 Yoni（北印 Parashari 通行表；个别版本有差异，标待核）
NAK_YONI = ["Horse", "Elephant", "Goat", "Serpent", "Serpent", "Dog", "Cat", "Goat", "Cat",
            "Rat", "Rat", "Cow", "Buffalo", "Tiger", "Buffalo", "Tiger", "Deer", "Deer",
            "Dog", "Monkey", "Mongoose", "Monkey", "Lion", "Horse", "Lion", "Cow", "Elephant"]
YONI_ENEMY = {frozenset(x) for x in [
    ("Horse", "Buffalo"), ("Elephant", "Lion"), ("Goat", "Monkey"),
    ("Serpent", "Mongoose"), ("Dog", "Deer"), ("Cat", "Rat"), ("Cow", "Tiger")]}
YONI_FRIENDLY = {frozenset(x) for x in [
    ("Horse", "Elephant"), ("Serpent", "Horse"), ("Cat", "Dog"),
    ("Deer", "Monkey"), ("Cow", "Goat"), ("Buffalo", "Tiger"), ("Mongoose", "Serpent")]}
NAK_GANA = ["Deva", "Manushya", "Rakshasa", "Manushya", "Deva", "Manushya", "Deva",
            "Deva", "Rakshasa", "Rakshasa", "Manushya", "Manushya", "Deva", "Rakshasa",
            "Deva", "Rakshasa", "Deva", "Rakshasa", "Rakshasa", "Manushya", "Manushya",
            "Deva", "Manushya", "Manushya", "Rakshasa", "Rakshasa", "Deva"]
NAK_NADI = ["Adi", "Madhya", "Antya", "Antya", "Madhya", "Adi", "Adi", "Madhya", "Antya",
            "Antya", "Madhya", "Adi", "Adi", "Madhya", "Antya", "Antya", "Madhya", "Adi",
            "Adi", "Madhya", "Antya", "Antya", "Madhya", "Adi", "Adi", "Madhya", "Antya"]


def _varna(sign):
    return VARNA_BY_ELEMENT[sign % 4]


def _vashya_score(a, b):
    ga, gb = VASHYA_GROUP[a], VASHYA_GROUP[b]
    if ga == gb:
        return 2.0
    if {ga, gb} in ({"manava", "chatushpada"}, {"manava", "jalachara"}, {"chatushpada", "jalachara"}):
        return 1.5
    if "vanachara" in (ga, gb) and "keeta" in (ga, gb):
        return 0.0
    return 0.5


def _tara_score(na, nb):
    def num(a, b):
        n = ((b - a) % 27) + 1
        return ((n - 1) % 9) + 1
    t1, t2 = num(na, nb), num(nb, na)
    good = lambda x: x in (1, 2, 4, 6, 8, 9)
    if good(t1) and good(t2):
        return 3.0
    if good(t1) or good(t2):
        return 1.5
    return 0.0


def _yoni_score(na, nb):
    a, b = NAK_YONI[na], NAK_YONI[nb]
    if a == b:
        return 4.0
    if frozenset((a, b)) in YONI_ENEMY:
        return 0.0
    if frozenset((a, b)) in YONI_FRIENDLY:
        return 3.0
    return 2.0


def _graha_maitri_score(la, lb):
    if la == lb:
        return 5.0
    if lb in NATURAL_FRIENDS.get(la, set()) and la in NATURAL_FRIENDS.get(lb, set()):
        return 5.0
    if lb in NATURAL_FRIENDS.get(la, set()) or la in NATURAL_FRIENDS.get(lb, set()):
        if lb in NATURAL_ENEMIES.get(la, set()) or la in NATURAL_ENEMIES.get(lb, set()):
            return 1.0
        return 4.0
    if lb in NATURAL_ENEMIES.get(la, set()) and la in NATURAL_ENEMIES.get(lb, set()):
        return 0.0
    if lb in NATURAL_ENEMIES.get(la, set()) or la in NATURAL_ENEMIES.get(lb, set()):
        return 1.0
    return 3.0


def _gana_score(na, nb):
    a, b = NAK_GANA[na], NAK_GANA[nb]
    if a == b:
        return 6.0
    pair = {a, b}
    if pair == {"Deva", "Manushya"}:
        return 5.0
    if pair == {"Manushya", "Rakshasa"}:
        return 1.0
    if pair == {"Deva", "Rakshasa"}:
        return 0.0
    return 0.0


def _bhakoot_score(sign_a, sign_b):
    d = ((sign_b - sign_a) % 12) + 1
    la, lb = SIGN_LORD[sign_a], SIGN_LORD[sign_b]
    exception = None
    if d in (2, 12, 5, 9, 6, 8):
        # 宫主同星或互为友星时，Bhakoot 煞可豁免（版本差异，标待核）
        if la == lb or (lb in NATURAL_FRIENDS.get(la, set()) and la in NATURAL_FRIENDS.get(lb, set())):
            exception = "same_or_mutual_friend_lords"
            return 7.0, d, exception
        return 0.0, d, exception
    return 7.0, d, exception


def _nadi_score(na, nb, pada_a, pada_b):
    a, b = NAK_NADI[na], NAK_NADI[nb]
    if a != b:
        return 8.0, None
    if na == nb and pada_a != pada_b:
        return 8.0, "same_nakshatra_different_pada"
    return 0.0, None


def ashtakoota(moon_sign_a, nak_a, moon_sign_b, nak_b, pada_a=1, pada_b=1):
    """Ashtakoot 八项 36 分（表版本 v2.1-standard-approx-20261207）。

    表源以 02-印占轨 §6.1 的分值与分类为准；Yoni/Gana/Nadi 细表为通行
    Parashari 整理，个别版本有差异，全部标〔待核〕，不得当精确断言。
    """
    varna = 1.0 if _varna(moon_sign_a) >= _varna(moon_sign_b) else 0.5
    vashya = _vashya_score(moon_sign_a, moon_sign_b)
    tara = _tara_score(nak_a, nak_b)
    yoni = _yoni_score(nak_a, nak_b)
    maitri = _graha_maitri_score(SIGN_LORD[moon_sign_a], SIGN_LORD[moon_sign_b])
    gana = _gana_score(nak_a, nak_b)
    bhakoot, bhakoot_d, bhakoot_ex = _bhakoot_score(moon_sign_a, moon_sign_b)
    nadi, nadi_ex = _nadi_score(nak_a, nak_b, pada_a, pada_b)
    detail = [
        {"kuta": "Varna", "max": 1, "score": varna, "note": "Moon sign 元素四类"},
        {"kuta": "Vashya", "max": 2, "score": vashya, "note": "5 类简化矩阵〔待核〕"},
        {"kuta": "Tara", "max": 3, "score": tara, "note": "双向取优；3/5/7 为凶"},
        {"kuta": "Yoni", "max": 4, "score": yoni, "note": "14 动物；同/友/中/敌"},
        {"kuta": "Graha Maitri", "max": 5, "score": maitri, "note": "天然友谊（未计临时友谊）"},
        {"kuta": "Gana", "max": 6, "score": gana, "note": "Deva/Manushya/Rakshasa"},
        {"kuta": "Bhakoot", "max": 7, "score": bhakoot,
         "note": "距离 d=%d；坏宫 2/12/5/9/6/8%s" % (bhakoot_d, "，宫主友星豁免" if bhakoot_ex else "")},
        {"kuta": "Nadi", "max": 8, "score": nadi,
         "note": "同 Nadi 0；例外=%s" % (nadi_ex or "无")},
    ]
    total = sum(x["score"] for x in detail)
    return {"detail": detail, "total": total, "max": 36,
            "percent": round(total / 36.0 * 100.0, 2),
            "band": "优秀" if total >= 25 else ("及格" if total >= 18 else "不及格"),
            "threshold_note": "18/25 为行业惯例，非经典明文〔待核〕",
            "table_version": "v2.1-standard-approx-20261207",
            "moon_signs": [SIGNS[moon_sign_a], SIGNS[moon_sign_b]],
            "nakshatras": [NAK[nak_a], NAK[nak_b]],
            "nadi_exception": nadi_ex,
            "bhakoot_exception": bhakoot_ex}


# ================================================================
# v2.2.0 · 八字关系 / 西占尊贵 / 跨轨信号覆盖层
# ================================================================

STEM_HE = {frozenset(x) for x in [("甲", "己"), ("乙", "庚"), ("丙", "辛"), ("丁", "壬"), ("戊", "癸")]}
STEM_CHONG = {frozenset(x) for x in [("甲", "庚"), ("乙", "辛"), ("丙", "壬"), ("丁", "癸")]}
BRANCH_HE = {frozenset(x) for x in [
    ("子", "丑"), ("寅", "亥"), ("卯", "戌"), ("辰", "酉"), ("巳", "申"), ("午", "未")]}
BRANCH_CHONG = {frozenset(x) for x in [
    ("子", "午"), ("丑", "未"), ("寅", "申"), ("卯", "酉"), ("辰", "戌"), ("巳", "亥")]}
BRANCH_HAI = {frozenset(x) for x in [
    ("子", "未"), ("丑", "午"), ("寅", "巳"), ("卯", "辰"), ("申", "亥"), ("酉", "戌")]}
BRANCH_PO = {frozenset(x) for x in [
    ("子", "酉"), ("卯", "午"), ("辰", "丑"), ("未", "戌"), ("寅", "亥"), ("巳", "申")]}
BRANCH_XING_PAIR = {frozenset(x) for x in [
    ("寅", "巳"), ("巳", "申"), ("寅", "申"), ("丑", "戌"), ("戌", "未"),
    ("丑", "未"), ("子", "卯"), ("卯", "子")]}
SELF_XING = {"辰", "午", "酉", "亥"}
SANHE = [("申", "子", "辰"), ("亥", "卯", "未"), ("寅", "午", "戌"), ("巳", "酉", "丑")]
SANHUI = [("寅", "卯", "辰"), ("巳", "午", "未"), ("申", "酉", "戌"), ("亥", "子", "丑")]


def _weighted_hidden(branch):
    hs = HIDDEN.get(branch, [])
    if len(hs) == 1:
        return [(hs[0], 1.0)]
    if len(hs) == 2:
        return [(hs[0], 0.7), (hs[1], 0.3)]
    return [(hs[0], 0.6), (hs[1], 0.3), (hs[2], 0.1)]


def bazi_weighted_elements(pillars):
    """地支藏干本气/中气/余气加权：1/2/3 藏分别 1.0；0.7/0.3；0.6/0.3/0.1。"""
    counts = {"木": 0.0, "火": 0.0, "土": 0.0, "金": 0.0, "水": 0.0}
    detail = {}
    for pos in ("year", "month", "day", "hour"):
        p = pillars[pos]
        stem = p[0]
        counts[WX_G[stem]] += 1.0
        detail.setdefault(pos, []).append({"kind": "stem", "char": stem, "weight": 1.0})
        for hs, w in _weighted_hidden(p[1]):
            counts[WX_G[hs]] += w
            detail.setdefault(pos, []).append({"kind": "hidden", "char": hs, "weight": w})
    total = sum(counts.values())
    pct = {k: round(v / total * 100.0, 2) if total else 0.0 for k, v in counts.items()}
    return {"counts": {k: round(v, 3) for k, v in counts.items()},
            "percent": pct, "total_weight": round(total, 3),
            "weights_note": "藏干权重 1 / 0.7+0.3 / 0.6+0.3+0.1；流派差异〔待核〕",
            "detail": detail}


def _items(pillars, prefix=""):
    labels = {"year": "年", "month": "月", "day": "日", "hour": "时"}
    return [{"label": prefix + labels[k], "pillar": pillars[k],
             "stem": pillars[k][0], "branch": pillars[k][1]} for k in ("year", "month", "day", "hour")]


def bazi_relations(items):
    """天干五合/冲、地支六合/六冲/六害/六破/相刑/三合/三会。"""
    out = []

    def add(t, members, detail):
        out.append({"type": t, "members": [m["label"] + m["pillar"] for m in members],
                    "detail": detail})

    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a, b = items[i], items[j]
            fs = frozenset((a["stem"], b["stem"]))
            fb = frozenset((a["branch"], b["branch"]))
            if fs in STEM_HE:
                add("天干五合", [a, b], "%s%s合" % (a["stem"], b["stem"]))
            if fs in STEM_CHONG:
                add("天干冲", [a, b], "%s%s冲" % (a["stem"], b["stem"]))
            if fb in BRANCH_HE:
                add("地支六合", [a, b], "%s%s六合" % (a["branch"], b["branch"]))
            if fb in BRANCH_CHONG:
                add("地支六冲", [a, b], "%s%s冲" % (a["branch"], b["branch"]))
            if fb in BRANCH_HAI:
                add("地支六害", [a, b], "%s%s害" % (a["branch"], b["branch"]))
            if fb in BRANCH_PO:
                add("地支相破", [a, b], "%s%s破" % (a["branch"], b["branch"]))
            if fb in BRANCH_XING_PAIR:
                add("地支相刑", [a, b], "%s%s刑" % (a["branch"], b["branch"]))
            if a["branch"] == b["branch"] and a["branch"] in SELF_XING:
                add("地支自刑", [a, b], "%s%s自刑" % (a["branch"], b["branch"]))
    for group in SANHE:
        found = []
        for br in group:
            for it in items:
                if it["branch"] == br:
                    found.append(it)
                    break
        if len(found) == 3:
            add("三合局", found, "%s%s%s三合" % group)
    for group in SANHUI:
        found = []
        for br in group:
            for it in items:
                if it["branch"] == br:
                    found.append(it)
                    break
        if len(found) == 3:
            add("三会方", found, "%s%s%s三会" % group)
    return out


def bazi_relation_summary(rels):
    c = {}
    for r in rels:
        c[r["type"]] = c.get(r["type"], 0) + 1
    return c


def current_dayun(target_jd, birth_jd, qiyun_years, dayun_list):
    age = (target_jd - birth_jd) / SY
    idx = int((age - qiyun_years) // 10.0)
    if age < qiyun_years or idx < 0 or idx >= len(dayun_list):
        return None
    return {"index": idx, "pillar": dayun_list[idx],
            "start_age": round(qiyun_years + idx * 10.0, 2),
            "end_age": round(qiyun_years + (idx + 1) * 10.0, 2)}


def bazi_flowing(jd_target, birth_pillars, tz_offset=8.0, current_dayun_pillar=None):
    """目标日流年/流月/流日 + 与本命/大运的刑冲合害。修正 v2.0.0 的立春错位。"""
    dp = four_pillars(jd_target, "lichun", "zi_initial", term_reference_jd=jd_target, tz_offset=tz_offset)
    flow = {"year": dp["year"], "month": dp["month"], "day": dp["day"]}
    natal_items = _items(birth_pillars, "")
    flow_items = [
        {"label": "流年", "pillar": flow["year"], "stem": flow["year"][0], "branch": flow["year"][1]},
        {"label": "流月", "pillar": flow["month"], "stem": flow["month"][0], "branch": flow["month"][1]},
        {"label": "流日", "pillar": flow["day"], "stem": flow["day"][0], "branch": flow["day"][1]},
    ]
    all_items = natal_items + flow_items
    if current_dayun_pillar:
        all_items.append({"label": "大运", "pillar": current_dayun_pillar,
                          "stem": current_dayun_pillar[0], "branch": current_dayun_pillar[1]})
    rels = bazi_relations(all_items)
    # 标注 scope，供合参只取跨轨/流运关系
    for r in rels:
        has_flow = any(m.startswith("流") or m.startswith("大运") for m in r["members"])
        has_natal = any(m.startswith(("年", "月", "日", "时")) for m in r["members"])
        r["scope"] = "cross" if has_flow and has_natal else ("flow_only" if has_flow else "natal")
    return {
        "target_date": "%04d-%02d-%02d" % jd_to_date(jd_target, tz_offset)[:3],
        "year": flow["year"], "month": flow["month"], "day": flow["day"],
        "flow_year": flow["year"], "flow_month": flow["month"], "flow_day": flow["day"],
        "flow_year_pillar": flow["year"], "flow_month_pillar": flow["month"], "flow_day_pillar": flow["day"],
        "relations": rels, "relation_summary": bazi_relation_summary(rels),
        "cross_relations": [r for r in rels if r["scope"] == "cross"],
        "note": "流年以立春为界（v2.1.0 修正 v2.0.0 用清明作参照的错位）；流月以节为界",
    }


# ---------------- 西方古典 Essential Dignity ----------------
W_DOMICILE = {"Sun": [4], "Moon": [3], "Mercury": [2, 5], "Venus": [1, 6],
              "Mars": [0, 7], "Jupiter": [8, 11], "Saturn": [9, 10]}
W_EXALT = {"Sun": (0, 19.0), "Moon": (1, 3.0), "Mercury": (5, 15.0), "Venus": (11, 27.0),
           "Mars": (9, 28.0), "Jupiter": (3, 15.0), "Saturn": (6, 21.0)}
W_DETRIMENT = {k: [(s + 6) % 12 for s in v] for k, v in W_DOMICILE.items()}
W_FALL = {k: (v[0] + 6) % 12 for k, v in W_EXALT.items()}
# 四元素三分性：昼主 / 夜主 / 参与主（Dorothean）
TRIPLICITY = {0: ("Sun", "Jupiter", "Saturn"), 1: ("Venus", "Moon", "Mars"),
              2: ("Saturn", "Mercury", "Jupiter"), 3: ("Venus", "Mars", "Moon")}
# 埃及界（Egyptian bounds）：每星座按 0→30° 的界主与终点
W_TERMS = [
    [("Jupiter", 6), ("Venus", 12), ("Mercury", 20), ("Mars", 25), ("Saturn", 30)],
    [("Venus", 8), ("Mercury", 14), ("Jupiter", 22), ("Saturn", 27), ("Mars", 30)],
    [("Mercury", 6), ("Jupiter", 12), ("Venus", 17), ("Mars", 24), ("Saturn", 30)],
    [("Mars", 7), ("Venus", 13), ("Mercury", 19), ("Jupiter", 26), ("Saturn", 30)],
    [("Jupiter", 6), ("Venus", 11), ("Saturn", 18), ("Mercury", 24), ("Mars", 30)],
    [("Mercury", 7), ("Venus", 17), ("Jupiter", 21), ("Mars", 28), ("Saturn", 30)],
    [("Saturn", 6), ("Mercury", 14), ("Jupiter", 21), ("Venus", 28), ("Mars", 30)],
    [("Mars", 7), ("Venus", 11), ("Mercury", 19), ("Jupiter", 24), ("Saturn", 30)],
    [("Jupiter", 12), ("Venus", 17), ("Mercury", 21), ("Saturn", 26), ("Mars", 30)],
    [("Mercury", 7), ("Jupiter", 14), ("Venus", 22), ("Saturn", 26), ("Mars", 30)],
    [("Mercury", 7), ("Venus", 13), ("Jupiter", 20), ("Mars", 25), ("Saturn", 30)],
    [("Venus", 12), ("Jupiter", 16), ("Mercury", 19), ("Mars", 28), ("Saturn", 30)],
]
FACE_ORDER = ["Mars", "Sun", "Venus", "Mercury", "Moon", "Saturn", "Jupiter"]


def _term_ruler(sign, deg):
    for p, end in W_TERMS[sign]:
        if deg < end:
            return p
    return W_TERMS[sign][-1][0]


def _face_ruler(sign, deg):
    return FACE_ORDER[(sign * 3 + int(deg // 10.0)) % 7]


def essential_dignity(pos, sect="day"):
    """西占本命 Essential Dignity 五项 + 失势/落陷；按通行 +5/+4/+3/+2/+1 计分。"""
    out = {}
    for p, lon in pos.items():
        if p not in W_DOMICILE:
            continue
        sign = int(norm(lon) // 30)
        deg = norm(lon) % 30
        bd = {"domicile": 0, "exaltation": 0, "triplicity": 0, "term": 0, "face": 0,
              "detriment": 0, "fall": 0}
        if sign in W_DOMICILE[p]:
            bd["domicile"] = 5
        if sign == W_EXALT[p][0]:
            bd["exaltation"] = 4
        if sign in W_DETRIMENT[p]:
            bd["detriment"] = -5
        if sign == W_FALL[p]:
            bd["fall"] = -4
        tri = TRIPLICITY[sign % 4]
        tri_ruler = tri[0] if sect == "day" else tri[1]
        if p == tri_ruler:
            bd["triplicity"] = 3
        if p == _term_ruler(sign, deg):
            bd["term"] = 2
        if p == _face_ruler(sign, deg):
            bd["face"] = 1
        total = sum(bd.values())
        label = "peregrine"
        if bd["domicile"] or bd["exaltation"]:
            label = "dignified"
        if bd["detriment"] or bd["fall"]:
            label = "afflicted"
        if (bd["domicile"] or bd["exaltation"]) and (bd["detriment"] or bd["fall"]):
            label = "mixed"
        out[p] = {"sign": SIGNS[sign], "deg_in_sign": round(deg, 4),
                  "breakdown": bd, "total": total, "label": label,
                  "exact_exaltation": bool(sign == W_EXALT[p][0] and abs(deg - W_EXALT[p][1]) <= 1.0),
                  "sect": sect}
    return {"sect": sect, "scale": "domicile+5/exalt+4/triplicity+3/term+2/face+1; detriment-5/fall-4",
            "planets": out, "note": "界/面表为埃及界与 Chaldean face；不同复原版本有差异〔待核〕"}


# ---------------- 跨轨 synthesis_signals ----------------
def _bazi_polarity(relations):
    sup = [r for r in relations if r["type"] in ("地支六合", "三合局", "三会方", "天干五合")]
    cha = [r for r in relations if r["type"] in ("地支六冲", "地支相刑", "地支自刑", "地支六害", "地支相破", "天干冲")]
    if sup and cha:
        return "mixed", {"supportive": [r["detail"] for r in sup], "challenging": [r["detail"] for r in cha]}
    if sup:
        return "supportive", {"supportive": [r["detail"] for r in sup]}
    if cha:
        return "challenging", {"challenging": [r["detail"] for r in cha]}
    return None, {}


def _jyotish_polarity(dasha_at, functional):
    roles = {}
    for key in ("mahadasha", "antardasha", "pratyantardasha"):
        seg = (dasha_at or {}).get(key)
        if seg:
            roles[key] = seg["lord"]
    score = 0
    ev = []
    for key, lord in roles.items():
        fr = functional.get("planets", {}).get(lord, {}).get("functional_role", "neutral")
        if fr in ("functional_benefic", "yogakaraka"):
            score += 1
            ev.append("%s=%s(%s)" % (key, lord, fr))
        elif fr == "functional_malefic":
            score -= 1
            ev.append("%s=%s(%s)" % (key, lord, fr))
        else:
            ev.append("%s=%s(%s)" % (key, lord, fr))
    if score > 0:
        return "supportive", {"periods": ev}
    if score < 0:
        return "challenging", {"periods": ev}
    return None, {"periods": ev}


def _western_polarity(transits):
    sup = [t for t in transits if t["aspect"] in ("三合", "六合")]
    cha = [t for t in transits if t["aspect"] in ("刑", "冲")]
    if sup and cha:
        return "mixed", {"supportive": [ "%s-%s %s" % (t["transit"], t["natal"], t["aspect"]) for t in sup],
                         "challenging": ["%s-%s %s" % (t["transit"], t["natal"], t["aspect"]) for t in cha]}
    if sup:
        return "supportive", {"supportive": ["%s-%s %s" % (t["transit"], t["natal"], t["aspect"]) for t in sup]}
    if cha:
        return "challenging", {"challenging": ["%s-%s %s" % (t["transit"], t["natal"], t["aspect"]) for t in cha]}
    return None, {}


def synthesis_signals(profile, target_jd, target_date, bazi_flow, dasha_at, functional, transits):
    """跨轨同窗同向不同源交汇 / 明确分歧 / 伪交汇 / 时辰敏感度。

    只做「结构并置」，不做概率投票；同向=两轨 polarity 相同且至少 2 个独立源。
    """
    window = "%04d-%02d" % (target_date[0], target_date[1])
    bz_p, bz_e = _bazi_polarity(bazi_flow.get("cross_relations", []))
    jy_p, jy_e = _jyotish_polarity(dasha_at, functional)
    we_p, we_e = _western_polarity(transits)
    tracks = {"bazi": bz_p, "jyotish": jy_p, "western": we_p}
    ev = {"bazi": bz_e, "jyotish": jy_e, "western": we_e}
    signals = []
    if bz_p and jy_p and we_p and bz_p == jy_p == we_p and bz_p != "mixed":
        signals.append({
            "kind": "convergence", "polarity": bz_p,
            "tracks": ["bazi", "jyotish", "western"],
            "window": {"type": "month", "label": window},
            "evidence": ev, "source_independence": True, "confidence": "B",
            "note": "三轨同向不同源；仅结构交汇，不是事件概率",
        })
    else:
        for a, b, pa, pb in (("bazi", "jyotish", bz_p, jy_p),
                             ("bazi", "western", bz_p, we_p),
                             ("jyotish", "western", jy_p, we_p)):
            if pa and pb and pa == pb and pa != "mixed":
                signals.append({
                    "kind": "convergence", "polarity": pa, "tracks": [a, b],
                    "window": {"type": "month", "label": window},
                    "evidence": {a: ev[a], b: ev[b]},
                    "source_independence": True, "confidence": "B",
                    "note": "两轨同向不同源",
                })
            elif pa and pb and pa != pb and "mixed" not in (pa, pb):
                signals.append({
                    "kind": "divergence", "polarity": "mixed", "tracks": [a, b],
                    "window": {"type": "month", "label": window},
                    "evidence": {a: ev[a], b: ev[b]},
                    "source_independence": True, "confidence": "C",
                    "note": "两轨明确分歧；不得强行合参",
                })
    # 伪交汇：同名不同源，禁止当同向证据
    signals.append({
        "kind": "pseudo_convergence", "polarity": "n/a",
        "tracks": ["jyotish", "western"],
        "window": {"type": "month", "label": window},
        "evidence": {"same_name_not_same_frame": [
            "西占 Mercury ≠ 印占 Mercury（前者行星/后者 Navagraha，宫位与尊贵体系不同）",
            "西占 12 宫 ≠ 印占 12 Bhava（宫制与起宫不同）",
            "日本 27 宿 ≠ 印占 27 Nakshatra（原典表与起点不同）",
        ]},
        "source_independence": False, "confidence": "C",
        "note": "名字相同但体系不同，不计入交汇计数",
    })
    threshold = (profile.get("locks", {}).get("synthesis", {}) or {}).get("clock_uncertainty_downgrade_threshold_min", 60)
    unc = (profile.get("birth", {}) or {}).get("clock_uncertainty_min", 0)
    if unc is not None and unc >= threshold:
        signals.append({
            "kind": "sensitivity", "polarity": "n/a",
            "tracks": ["bazi", "jyotish", "western"],
            "window": {"type": "month", "label": window},
            "evidence": {"clock_uncertainty_min": unc, "threshold_min": threshold},
            "source_independence": True, "confidence": "C",
            "note": "时辰不确定 ≥%s 分钟：时柱/上升/D9/宫位类结论降级，只保留日期级/行星级结论" % threshold,
        })
    counts = {}
    for s in signals:
        counts[s["kind"]] = counts.get(s["kind"], 0) + 1
    return {"target_window": window, "signals": signals, "counts": counts,
            "tracks": tracks,
            "protocol": "05-合参协议 Step2-4；同向需至少两独立源，分歧保留不折中",
            "note": "synthesis_signals 是确定性结构标签，非预测；不输出概率/准确率"}


# ================================================================
# v2.2.0 · 汇总 / 合盘 / CLI 覆盖层
# ================================================================
_LOAD_PROFILE_V20 = _load_profile_v20
DEFAULT_PROFILE["locks"]["ephemeris_backend"] = "auto"
DEFAULT_PROFILE["locks"]["precision_grade"] = "A（taibu）/A-（回退）"


def load_profile(path=None):
    """加载 profile；缺省读取仓库内 profiles/example-profile.yaml（示例数据）。"""
    if path is None:
        default_path = _os.path.join(
            _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))),
            "profiles", "example-profile.yaml")
        if _os.path.isfile(default_path):
            p = _LOAD_PROFILE_V20(default_path)
            if isinstance(p, dict) and isinstance(p.get("profile"), dict):
                return p["profile"]
            return p
    p = _LOAD_PROFILE_V20(path)
    if isinstance(p, dict) and isinstance(p.get("profile"), dict):
        return p["profile"]
    return p


def _local_dt_from_jd(jd_ut, tz_offset=8.0):
    y, m, df = jd_to_date(jd_ut, tz_offset)
    day = int(df)
    frac = df - day
    hh = int(frac * 24.0)
    mm = int(round((frac * 24.0 - hh) * 60.0))
    if mm >= 60:
        hh += 1
        mm -= 60
    if hh >= 24:
        # 极少数进位：交给 datetime 规范化
        base = _dt.datetime(y, m, day) + _dt.timedelta(days=1)
        y, m, day = base.year, base.month, base.day
        hh -= 24
    return _dt.datetime(y, m, day, hh, mm)


def compute(profile, target_jd=None, question="", backend=None):
    """Profile -> 四轨可复算量 v2.2.0（不含吉凶判语）。"""
    if isinstance(profile, dict) and isinstance(profile.get("profile"), dict):
        profile = profile["profile"]
    birth = profile.get("birth", {}) or {}
    local_s = birth.get("local") or profile.get("local")
    dt = parse_local(local_s)
    clock_h = dt.hour + dt.minute / 60.0
    tz = birth.get("tz_offset_hours", profile.get("tz_offset_hours", 8.0))
    lon = birth.get("lon_east", profile.get("lon_east"))
    lat = birth.get("lat_north", profile.get("lat_north"))
    true_solar = birth.get("true_solar_time", profile.get("true_solar_time", False))
    if lon is None or lat is None:
        raise ValueError("profile 缺少 lon_east / lat_north")

    jd_clock = local_to_utc(dt.year, dt.month, dt.day, clock_h, tz, lon, False)
    if true_solar and lon is not None:
        jd_bazi = jd_clock + ((lon - tz * 15.0) * 4.0 + equation_of_time(jd_clock)) / 1440.0
    else:
        jd_bazi = jd_clock
    jd = jd_clock
    jd_tt = ut_to_tt(jd_clock)
    locks = profile.get("locks", {}) or {}
    bazi_l = locks.get("bazi", {}) or {}
    jyo_l = locks.get("jyotish", {}) or {}
    wes_l = locks.get("western", {}) or {}
    jap_l = locks.get("japanese", {}) or {}

    backend_req = (backend or locks.get("ephemeris_backend", "auto") or "auto").lower()
    eph = ephemeris_batch(jd, backend_req, local_dt=dt)
    pos = {k: v["lon"] for k, v in eph["bodies"].items()}
    speeds = {k: v for k, v in eph["bodies"].items()}

    asc = ascendant(jd, lat, lon)
    ay = ayanamsa_lahiri(jd, jyo_l.get("ayanamsa_t0_deg", 23.85320))
    pos_sid = {k: norm(v - ay) for k, v in pos.items()}
    asc_sid = norm(asc - ay) if asc is not None else None

    # --- 八字 ---
    pillars = four_pillars(jd_bazi, bazi_l.get("year_boundary", "lichun"),
                           bazi_l.get("day_boundary", "zi_initial"),
                           term_reference_jd=jd_clock, tz_offset=tz)
    tg = ten_gods(pillars)
    sex = str(profile.get("sex", birth.get("sex", "male"))).lower()
    year_yang = GAN.index(pillars["year"][0]) % 2 == 0
    if sex in ("female", "女", "f", "woman"):
        direction = 1 if not year_yang else -1
    else:
        direction = 1 if year_yang else -1
    qy, qdays = qiyun_years(jd_clock, direction)
    dy = dayun(jd_clock, pillars["month"], direction)
    target_jd = jd if target_jd is None else target_jd
    age = int((target_jd - jd) / SY)
    cur_dy = current_dayun(target_jd, jd, qy, dy)
    natal_items = _items(pillars)
    natal_rels = bazi_relations(natal_items)
    for r in natal_rels:
        r["scope"] = "natal"
    dayun_rels = []
    for idx, p in enumerate(dy):
        rel = bazi_relations(natal_items + [{"label": "大运", "pillar": p,
                                            "stem": p[0], "branch": p[1]}])
        dayun_rels.append({"index": idx, "pillar": p,
                           "age_start": round(qy + idx * 10.0, 2),
                           "relations": [r for r in rel if any(m.startswith("大运") for m in r["members"])]})
    bazi_flow = bazi_flowing(target_jd, pillars, tz, cur_dy["pillar"] if cur_dy else None)
    weighted = bazi_weighted_elements(pillars)

    # --- 印占 ---
    wsh_sid = whole_sign_houses(asc_sid) if asc_sid is not None else None
    houses_sid = {k: house_of(v, wsh_sid) for k, v in pos_sid.items()} if wsh_sid else {}
    nak = nakshatra(pos_sid["Moon"])
    dasha = vimshottari(jd, pos_sid["Moon"], depth=jyo_l.get("vimshottari_depth", 3))
    dk = darakaraka(pos_sid, jyo_l.get("karaka_scheme", 7))
    dignity = jyotish_dignity(pos_sid)
    combustion = jyotish_combustion(pos, speeds)
    functional = functional_roles(asc_sid, pos_sid) if asc_sid is not None else None
    yogas = detect_yogas(pos_sid, asc_sid, dignity, combustion) if asc_sid is not None else None
    d10 = dasamsa_chart(pos_sid, asc_sid)
    manglik = manglik_status(pos_sid, asc_sid, age) if asc_sid is not None else None
    dasha_at = dasha_at_date(dasha, target_jd, tz)

    # --- 西占 ---
    wsh_trop = whole_sign_houses(asc) if asc is not None else None
    houses_trop = {k: house_of(v, wsh_trop) for k, v in pos.items()} if wsh_trop else {}
    alt = solar_altitude(jd, lat, lon)
    sect = "diurnal" if alt > 0 else "nocturnal"
    pf_formula = wes_l.get("pars_fortuna_formula", "task_given")
    pf = pars_fortuna(asc, pos["Sun"], pos["Moon"], sect, pf_formula)
    prof = profection(age, int(asc // 30)) if asc is not None else None
    fir = firdaria(age, sect, wes_l.get("firdaria_subperiod", "equal7"),
                   wes_l.get("firdaria_node_position", "A"))
    essential = essential_dignity(pos, "day" if sect == "diurnal" else "night")

    # --- 日本 ---
    target_dt = _local_dt_from_jd(target_jd, tz)
    yr, mo, day_f = jd_to_date(target_jd, tz)
    yr = int(yr)
    ky_boundary = jap_l.get("kyusei_boundary", "lichun")
    ky_at = kyusei_year_at(target_jd, ky_boundary, tz,
                           jap_l.get("kyusei_base_year", 2026), jap_l.get("kyusei_base_num", 2))
    ky_natal = kyusei_year_at(jd, ky_boundary, tz,
                              jap_l.get("kyusei_base_year", 2026), jap_l.get("kyusei_base_num", 2))
    ky = ky_at["name"]
    target_eph = ephemeris_batch(target_jd, backend_req, local_dt=target_dt)
    lunar = target_eph.get("lunar")
    if lunar and "rokuyo" in lunar:
        rokuyo_val = lunar["rokuyo"]
        rokuyo_src = "lunar-javascript/taibu_ephem"
        lunar_month, lunar_day = lunar.get("month_abs"), lunar.get("day")
        lunar_leap = bool(lunar.get("leap"))
    else:
        lunar_month, lunar_day, lunar_leap = None, None, False
        rokuyo_val = None
        rokuyo_src = "uncomputable（缺真实农历，禁止用占位 1/1 或 mod6 冒充六曜）"
    suk_table = jap_l.get("sukuyo_table", "modern_27")
    naka27 = nakshatra_27_at(lunar_month, lunar_day, suk_table, lunar_leap)
    birth_lunar = eph.get("lunar")
    if birth_lunar and birth_lunar.get("month_abs") and birth_lunar.get("day"):
        naka27_natal = nakshatra_27_at(birth_lunar.get("month_abs"), birth_lunar.get("day"),
                                       suk_table, bool(birth_lunar.get("leap")))
    else:
        naka27_natal = nakshatra_27_at(None, None, suk_table, False)
    ky_month = kyusei_month(target_jd=target_jd, tz_offset=tz, boundary=ky_boundary,
                            base_year=jap_l.get("kyusei_base_year", 2026))

    tr = transit(pos, target_jd, quincunx_enabled=wes_l.get("quincunx_enabled", False), backend=backend_req)
    synth = synthesis_signals(profile, target_jd, (yr, int(mo), int(day_f)),
                              bazi_flow, dasha_at, functional or {}, tr)

    locks_hash = hashlib.sha256(
        json.dumps(locks, ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")
    ).hexdigest()[:16]
    return {
        "profile_id": profile.get("id"), "question": question,
        "computed_at_jd_ut": jd, "target_jd_ut": target_jd,
        "tz_offset_hours": tz,
        "target_local_date": "%04d-%02d-%02d" % (yr, int(mo), int(day_f)),
        "locks_hash": locks_hash,
        "backend": backend_req, "backend_used": eph["backend_used"],
        "ephemeris_engine": eph["engine"], "ephemeris_notes": eph["notes"],
        "precision_grade": "A" if eph["backend_used"] in ("taibu", "swisseph") else "A-",
        "backend_range": "taibu/astronomy-engine 1800–2200（声明）" if eph["backend_used"] == "taibu"
                         else "standish/meeus_high 1800–2050（声明）",
        "year_range_warning": (None if yr <= 2050 else
                               ("2050 年后 taibu 仍可出，但只作 B 级旁证" if eph["backend_used"] == "taibu"
                                else "2050 年后禁止用 Standish 根数输出行星位置")),
        "param_locks": locks,
        "astronomy": {
            "jd_ut": round(jd_clock, 6), "jd_tt": round(jd_tt, 6),
            "jd_bazi_true_solar": round(jd_bazi, 6),
            "time_split_note": "天文用物理UT；八字时辰用地方真太阳时（经度基准=tz*15°，含EoT ±16min）；节气交接用物理UT（容差 ±10min，回退残差 ±5.3min）",
            "true_solar_detail": true_solar_time_detail(dt.year, dt.month, dt.day, clock_h, tz, lon),
            "asc_tropical": round(asc, 4) if asc is not None else None,
            "asc_tropical_fmt": fmt(asc) if asc is not None else None,
            "asc_sidereal": round(asc_sid, 4) if asc_sid is not None else None,
            "ayanamsa_deg": round(ay, 6),
            "ayanamsa_mode": "LAHIRI_LINEAR_APPROX",
            "ayanamsa_reference_j2000": 23.85320,
            "ayanamsa_note": "纯 Python 线性近似（B 级，非 Swiss Ephemeris true Lahiri）；与印占其余恒星量同一 ayanamsa",
            "ephemeris_engine": eph["engine"],
            "ephemeris_notes": eph["notes"],
            "planets_tropical": {
                k: {"deg": round(v["lon"], 4), "fmt": fmt(v["lon"]),
                    "speed_deg_per_day": round(v["speed_deg_per_day"], 4),
                    "retrograde": bool(v["retrograde"]), "station": bool(v["station"])}
                for k, v in speeds.items()},
            "planets_sidereal": {
                k: {"deg": round(pos_sid[k], 4), "fmt": fmt(pos_sid[k]),
                    "speed_deg_per_day": round(speeds[k]["speed_deg_per_day"], 4),
                    "retrograde": bool(speeds[k]["retrograde"]), "station": bool(speeds[k]["station"])}
                for k in pos_sid},
            "speed_note": "中心差分 1 天；station=|speed|<0.01°/day 近似，非精确留点",
        },
        "track_1_bazi": {
            "four_pillars": {k: pillars[k] for k in ("year", "month", "day", "hour")},
            "term": pillars["term_name"], "ten_gods": tg,
            "term_tolerance_min": 10,
            "term_fallback_residual_min": 5.3,
            "term_boundary_note": ("节气交接按物理 UT 定月；节气时刻本身容差 ±10 分钟"
                                   "（离线回退路径残差约 ±5.3 分钟），"
                                   "落在边界 ±10 分钟内必须用 taibu 复核"),
            "element_counts_weighted": weighted,
            "natal_relations": natal_rels,
            "natal_relation_summary": bazi_relation_summary(natal_rels),
            "qiyun_years": round(qy, 4), "qiyun_days": round(qdays, 4),
            "qiyun_date": jd_to_date(jd + qy * SY, tz),
            "dayun_direction": "顺" if direction > 0 else "逆",
            "dayun": dy,
            "current_dayun": cur_dy,
            "dayun_relations": dayun_rels,
            "target_day_flow": bazi_flow,
            "target_relations": bazi_flow["relations"],
            "precision": "A(干支/节气/流年月日) / B(起运/EoT/藏干权重流派) / C(旺衰用神)",
        },
        "track_2_jyotish": {
            "ayanamsa": round(ay, 6), "asc_sign": SIGNS[int(asc_sid // 30)] if asc_sid is not None else None,
            "whole_sign_cusps_sid": [round(x, 2) for x in wsh_sid] if wsh_sid else None,
            "houses_sidereal": houses_sid, "nakshatra": nak,
            "darakaraka": dk, "dasha_total_years": dasha["total_years"],
            "mahadashas": [{"lord": m["lord"],
                            "start": "%04d-%02d" % jd_to_date(m["start"], tz)[:2],
                            "end": "%04d-%02d" % jd_to_date(m["end"], tz)[:2],
                            "years": round(m["years"], 3)} for m in dasha["mahadashas"]],
            "dasha_at_target": dasha_at,
            "d9_navamsa": navamsa_chart(pos_sid),
            "d10_dasamsa": d10,
            "twelve_house_lords": whole_sign_lords(asc_sid, pos_sid) if asc_sid is not None else None,
            "moon_gochara": moon_transit_gochara(target_jd, asc_sid),
            "dignity": dignity,
            "combustion": combustion,
            "functional_roles": functional,
            "yogas": yogas,
            "manglik": manglik,
            "precision": "A(宿/三层Dasha/D9/D10/宫主/灼伤表/功能吉凶表) / B(合婚细表/月亮边界/ayanamsa 线性近似) / C(格局吉凶终裁)",
        },
        "track_3_japanese": {
            "year": ky_at["year"], "kyusei": ky, "kyusei_num": ky_at["num"],
            "kyusei_boundary": ky_boundary, "kyusei_at_target": ky_at,
            "natal_kyusei_year": ky_natal["year"], "natal_kyusei": ky_natal["name"],
            "natal_kyusei_num": ky_natal["num"],
            "liuxing_zhanshu": jap_l.get("liuxing_zhanshu", "off"),
            "uncomputable": ["運命数原表", "運命グラフ起运点", "12 类型判定", "方位断语"],
            "kyusei_month": ky_month,
            "nakshatra_27": naka27,
            "nakshatra_27_natal": naka27_natal,
            "sukuyo_table": suk_table,
            "rokuyo": rokuyo_val,
            "rokuyo_source": rokuyo_src,
            "lunar_date": lunar,
            "birth_lunar": eph.get("lunar"),
            "implemented_features": ["九星年盘(立春界)", "九星流月(节气月基准)", "宿曜二十七宿(历日表)",
                                     "六曜(需真实农历)"],
            "precision": "B(九星年盘/流月周期/27宿查表/六曜；依赖农历与流派表，缺农历则标不可算) / 不可算法化(六星占术)",
            "note": "本轨仅作旁证，不得单独支撑事件预测；27 宿不是月亮黄经",
        },
        "track_4_western": {
            "house_system": "whole_sign",
            "whole_sign_cusps_trop": [round(x, 2) for x in wsh_trop] if wsh_trop else None,
            "houses_tropical": houses_trop, "sect": sect,
            "solar_altitude_deg": round(alt, 4),
            "sect_basis": "太阳地平高度（非黄经差）〔待核：未纳入大气折射与视半径〕",
            "pars_fortuna": {"deg": round(pf, 4), "fmt": fmt(pf),
                             "house": house_of(pf, wsh_trop) if wsh_trop else None,
                             "formula": ("task_given" if str(pf_formula).lower() in
                                         ("task", "task_given", "spirit", "spirit_mirror")
                                         else ("valens" if str(pf_formula).lower() == "valens"
                                               else "ptolemy")),
                             "formula_requested": pf_formula, "sect": sect},
            "profection": prof, "firdaria": fir,
            "firdaria_subperiod": wes_l.get("firdaria_subperiod", "equal7"),
            "firdaria_node_position": wes_l.get("firdaria_node_position", "A"),
            "essential_dignity": essential,
            "zodiacal_releasing": "off（现代复原、周期未决，不进硬算法）",
            "precision": "A(宫位/年主/相位度数/速度/入出相位) / B(界/面表版本/Firdaria 节点流派) / C(尊贵吉凶终裁)",
        },
        "transits_at_target": tr[:60],
        "synthesis_signals": synth,
        "synergy": None,
    }


def synergy_report(prof_a, prof_b, target_jd=None, backend=None):
    """双人合盘 v2.2.0：Ashtakoot 36 真表 + 双人 Manglik/Nadi/Bhakoot 例外 + 八字跨盘刑冲合害。"""
    if isinstance(prof_a, dict) and isinstance(prof_a.get("profile"), dict):
        prof_a = prof_a["profile"]
    if isinstance(prof_b, dict) and isinstance(prof_b.get("profile"), dict):
        prof_b = prof_b["profile"]

    def one(prof):
        birth = prof.get("birth", {}) or {}
        local_s = birth.get("local") or prof.get("local")
        dtp = parse_local(local_s)
        tzv = birth.get("tz_offset_hours", prof.get("tz_offset_hours", 8.0))
        lonv = birth.get("lon_east", prof.get("lon_east"))
        latv = birth.get("lat_north", prof.get("lat_north"))
        true_solar = birth.get("true_solar_time", prof.get("true_solar_time", False))
        jp = local_to_utc(dtp.year, dtp.month, dtp.day, dtp.hour + dtp.minute / 60.0, tzv, lonv, False)
        if true_solar and lonv is not None:
            jp += ((lonv - tzv * 15.0) * 4.0 + equation_of_time(jp)) / 1440.0
        lock_backend = (prof.get("locks", {}) or {}).get("ephemeris_backend", "auto")
        eph = ephemeris_batch(jp, backend or lock_backend, local_dt=dtp)
        p = {k: v["lon"] for k, v in eph["bodies"].items()}
        av = ascendant(jp, latv, lonv)
        ayv = ayanamsa_lahiri(jp, (prof.get("locks", {}) or {}).get("jyotish", {}).get("ayanamsa_t0_deg", 23.85320))
        psid = {k: norm(v - ayv) for k, v in p.items()}
        asid = norm(av - ayv) if av is not None else None
        pillars = four_pillars(jp, "lichun", "zi_initial", term_reference_jd=jp, tz_offset=tzv)
        nakv = nakshatra(psid["Moon"])
        tgt = target_jd
        if tgt is None:
            _now = _dt.datetime.now(_dt.timezone.utc)
            tgt = jd_from_utc(_now.year, _now.month, _now.day, _now.hour + _now.minute / 60.0)
        return {"profile": prof, "jd": jp, "pos": p, "pos_sid": psid,
                "asc": av, "asc_sid": asid, "pillars": pillars, "nak": nakv,
                "moon_sign": int(norm(psid["Moon"]) // 30),
                "age": int((tgt - jp) / SY) if tgt else None,
                "clock_uncertainty_min": (prof.get("birth", {}) or {}).get("clock_uncertainty_min", 0) or 0}

    a, b = one(prof_a), one(prof_b)
    ak = ashtakoota(a["moon_sign"], a["nak"]["index"] - 1,
                    b["moon_sign"], b["nak"]["index"] - 1,
                    a["nak"]["pada"], b["nak"]["pada"])
    ma = manglik_status(a["pos_sid"], a["asc_sid"], a.get("age")) if a["asc_sid"] is not None else None
    mb = manglik_status(b["pos_sid"], b["asc_sid"], b.get("age")) if b["asc_sid"] is not None else None
    both = bool(ma and mb and ma["active"] and mb["active"])

    items_a = _items(a["pillars"], "A-")
    items_b = _items(b["pillars"], "B-")
    cross_rels = bazi_relations(items_a + items_b)
    # 只保留真正跨盘的关系
    cross_rels = [r for r in cross_rels if any(m.startswith("A-") for m in r["members"])
                  and any(m.startswith("B-") for m in r["members"])]
    for r in cross_rels:
        r["scope"] = "cross_profile"

    def pair_bool(a_p, b_p):
        return {"stem_he": frozenset((a_p[0], b_p[0])) in STEM_HE,
                "branch_he": frozenset((a_p[1], b_p[1])) in BRANCH_HE,
                "branch_chong": frozenset((a_p[1], b_p[1])) in BRANCH_CHONG}
    bazi_pairs = {k: pair_bool(a["pillars"][k], b["pillars"][k])
                  for k in ("year", "month", "day", "hour")}

    def pos_of_pair(p):
        return {"Sun": p["pos"]["Sun"], "Moon": p["pos"]["Moon"], "Asc": p["asc"]}
    x, y = pos_of_pair(a), pos_of_pair(b)
    aspects = []
    for k in ("Sun", "Moon", "Asc"):
        if x[k] is None or y[k] is None:
            continue
        for l in ("Sun", "Moon", "Asc"):
            if y[l] is None:
                continue
            aspc = aspect(x[k], y[l])
            if aspc:
                aspects.append({"a": k, "b": l, "aspect": aspc["name"], "orb": aspc["orb"]})

    # D9 月亮对照（仅旁证）
    d9a = navamsa(a["pos_sid"]["Moon"])
    d9b = navamsa(b["pos_sid"]["Moon"])
    uncertainty = max(a["clock_uncertainty_min"] or 0, b["clock_uncertainty_min"] or 0)
    placeholder = uncertainty >= 60
    ak["placeholder_only"] = placeholder
    ak["placeholder_reason"] = ("对方时辰不确定 %d 分钟 ≥ 60：月亮宿/上升/D9 结论降级，"
                                "Ashtakoot 只作结构演示" % uncertainty) if placeholder else ""
    return {
        "partner_a": prof_a.get("id"), "partner_b": prof_b.get("id"),
        "ashtakoot": ak,
        "manglik": {"a": ma, "b": mb, "both_active": both,
                    "note": "双方都 active 才计双重 Kuja；单方 active 只标注不否决"},
        "bazi_pairs": bazi_pairs,
        "bazi_cross_relations": cross_rels,
        "bazi_cross_summary": bazi_relation_summary(cross_rels),
        "western_aspects": aspects,
        "d9_moon": {"a": d9a, "b": d9b},
        "partner_clock_uncertainty_min": uncertainty,
        "summary": {
            "ashtakoot_total": ak["total"], "ashtakoot_band": ak["band"],
            "nadi_exception": ak["nadi_exception"], "bhakoot_exception": ak["bhakoot_exception"],
            "both_manglik_active": both,
            "placeholder_only": placeholder,
            "clock_note": ("对方时辰不确定 ≥60 分钟：月亮宿/上升/D9 结论降级" if uncertainty >= 60
                           else "双方时辰不确定度低"),
        },
        "precision": "A(干支/相位度数/行星星历) / B(印占宿度) / C(Ashtakoot 细表/Manglik 豁免)",
        "note": "合婚分只做结构旁证，不替代双方相处与真实了解；Ashtakoot 细表版本标〔待核〕",
    }


def main():
    ap = argparse.ArgumentParser(description="四轨命理运算引擎 v2.2.0")
    ap.add_argument("--profile", help="JSON/YAML profile 路径（缺省读取 profiles/example-profile.yaml）")
    ap.add_argument("--date", help="目标日期 YYYY-MM-DD（缺省＝出生日）")
    ap.add_argument("--question", default="", help="本次问题（写入输出便于回溯）")
    ap.add_argument("--format", choices=["text", "json"], default="text")
    ap.add_argument("--out", default="", help="可选：把 JSON 结果另存到新文件（不覆盖已有文件）")
    ap.add_argument("--selftest", action="store_true", help="跑内置断言")
    ap.add_argument("--backend", choices=["auto", "taibu", "meeus_high", "standish", "swisseph"], default=None,
                    help="覆盖 profile 的 ephemeris_backend；auto 优先 taibu，失败回退 meeus_high")
    ap.add_argument("--partner-profile", default="",
                    help="双人合盘：对方 profile（JSON/YAML）路径")
    args = ap.parse_args()

    if args.selftest:
        from selftest import run_all
        return run_all()

    prof = load_profile(args.profile)
    birth_cfg = prof.get("birth", {}) or {}
    tz = birth_cfg.get("tz_offset_hours", prof.get("tz_offset_hours", 8.0))
    target = None
    if args.date:
        y, m, d = [int(x) for x in args.date.split("-")]
        target = local_to_utc(y, m, d, 12.0, tz, None, False)  # profile 时区当地正午
    res = compute(prof, target, args.question, backend=args.backend)
    if args.partner_profile:
        other = load_profile(args.partner_profile)
        res["synergy"] = synergy_report(prof, other, target, backend=args.backend)
    if args.out:
        import os
        if os.path.exists(args.out):
            raise SystemExit("拒绝覆盖已有文件：%s" % args.out)
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=2)
        print("已另存 JSON → %s" % args.out)
    if args.format == "json":
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        a = res["astronomy"]
        print("=" * 78)
        print("四轨命理运算 · 可复算量 v2.2.0（不含吉凶判语）")
        print("profile=%s  backend=%s→%s  精度=%s" %
              (res["profile_id"], res["backend"], res["backend_used"], res["precision_grade"]))
        print("=" * 78)
        print("JD(UT)=%.4f  上升(回归)=%s  ayanamsa=%.6f°" %
              (a["jd_ut"], a["asc_tropical_fmt"], a["ayanamsa_deg"]))
        if res["year_range_warning"]:
            print("⚠ " + res["year_range_warning"])
        print("\n【轨一 八字】")
        t1 = res["track_1_bazi"]
        print("  四柱：%s %s %s %s   （月建 %s）" %
              (t1["four_pillars"]["year"], t1["four_pillars"]["month"],
               t1["four_pillars"]["day"], t1["four_pillars"]["hour"], t1["term"]))
        print("  加权五行：%s   起运 %.3f 年  大运%s排" %
              (t1["element_counts_weighted"]["percent"], t1["qiyun_years"], t1["dayun_direction"]))
        print("  本命关系：%s" % t1["natal_relation_summary"])
        print("\n【轨二 印占】")
        t2 = res["track_2_jyotish"]
        print("  上升(恒星)=%s  月亮宿 第%d宿 %s（宿主 %s, pada %d）" %
              (t2["asc_sign"], t2["nakshatra"]["index"], t2["nakshatra"]["name"],
               t2["nakshatra"]["lord"], t2["nakshatra"]["pada"]))
        print("  大限：%s / %s / %s" %
              (t2["dasha_at_target"]["mahadasha"]["lord"] if t2["dasha_at_target"]["mahadasha"] else "—",
               t2["dasha_at_target"]["antardasha"]["lord"] if t2["dasha_at_target"]["antardasha"] else "—",
               t2["dasha_at_target"]["pratyantardasha"]["lord"] if t2["dasha_at_target"]["pratyantardasha"] else "—"))
        print("  D10 月亮=%s  灼伤=%s  功能吉凶表=%s" %
              (t2["d10_dasamsa"]["planets"]["Moon"]["sign"],
               [k for k, v in t2["combustion"].items() if v["combust"]] or "无",
               "已输出" if t2["functional_roles"] else "缺上升"))
        print("\n【轨三 日本】")
        t3 = res["track_3_japanese"]
        print("  %d 年 九星年盘＝%s（%d）  六曜=%s（%s）" %
              (t3["year"], t3["kyusei"], t3["kyusei_num"], t3["rokuyo"], t3["rokuyo_source"]))
        print("\n【轨四 西占】")
        t4 = res["track_4_western"]
        print("  sect=%s  福点=%s 第%d宫  Profection=%s  Firdaria=%s" %
              (t4["sect"], t4["pars_fortuna"]["fmt"], t4["pars_fortuna"]["house"],
               t4["profection"], t4["firdaria"]))
        print("  Essential Dignity：%s" %
              {k: v["total"] for k, v in t4["essential_dignity"]["planets"].items()})
        print("\n【行运相位 @ 目标日】 %d 条（applying/separating 已标）" % len(res["transits_at_target"]))
        for x in res["transits_at_target"][:12]:
            print("    行运%s %s  %s  本命%s  (实际 %.2f°, orb %+.2f°, %s)" %
                  (x["transit"], fmt(x["transit_lon"]), x["aspect"], x["natal"],
                   x["actual"], x["orb"], x["phase"]))
        s = res["synthesis_signals"]
        print("\n【跨轨信号】 %s" % s["counts"])
        for sig in s["signals"][:8]:
            print("    %s %s %s：%s" % (sig["kind"], sig["polarity"], "+".join(sig["tracks"]), sig["note"]))
        print("\n" + "=" * 78)
        print("命理给的是结构与时间窗，不是事件。不承诺准确率。")
        print("四轨并列是独立判断的并置，不是投票，也不是概率相乘。")


if __name__ == "__main__":
    main()
