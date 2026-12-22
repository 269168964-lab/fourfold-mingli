# 02 · 印度吠陀占星 Jyotish / Vedic Astrology：经典、义理与可计算性调研

> 用途：为「四轨命理运算与合参框架」之 Jyotish 轨提供**可运行的判断框架与算法库**依据，而非通俗算命文案。
> 调研日期：2026-11-14。全部结论按下列标记区分归属，正文 `[S#]` 对应文末「来源清单」。

## 0. 标注体系与来源纪律（先读）

- **`〔原文〕`** = 古籍英译/梵文/官方文档/源码里确实写着的句子（一手）。
- **`〔注〕`** = 后人注疏、现代教材、行业手册的归纳（不等于原典）。
- **`〔推断〕`** = 本调研据一手材料做的逻辑推演，**不冒充原典**。
- **`〔二手·学术〕`** = 期刊论文、学位论文、学术专著、法院判决、官方历法文件。
- **`〔待核〕`** = 关键结论只有转录/工具站支持，一手原文未取得；或 WebFetch/下载失败，仅得 WebSearch 摘要。
- **可信度**：一手 > 二手·学术 > 交叉校验（Wikipedia 仅用于交叉，不作唯一权威）> 待核。

**已主动排除**（依任务要求）：知乎、微信公众号、百度百科、SEO 算命站、商业占星博客、疑似 AI 生成内容站（Grokipedia、DBpedia/Wikipedia 镜像、各类 matching/compatibility 营销页）。这些站点里出现的量化表、判词一律**降级为「待核线索」，不作算法依据**；Wikipedia 类仅作交叉校验。

**WebFetch / 下载失败记录（依要求标「原文未取得，待核」）**：
- `archive.org` 上 BPHS 英译全文 `BrihatParasharaHoraSastraVedicAstrologyEbook_djvu.txt`：WebFetch 返回 `fetch failed`，PowerShell `Invoke-WebRequest` 与 curl 均「无法连接到远程服务器」，`bphs_tmp.txt` 未成功创建 [S8]。改用 WebSearch 摘要保留目录，转向可访问页面取得分章文本。
- `sacred-texts.com`：检索未找到 BPHS 英译，仅返回《Vishnu Purana》《Mahabharata》等结果 [S9]，**未取得**。
- Gita Press / R. Santhanam 译本说明、WisdomLib 经文 [S14][S15]、Kalachakra Dasha 完整规则、Ashtakoot 部分古典出处：**原文未取得，待核**。
- `astro.com` Swiss Ephemeris 文档 `swisseph.htm` 用 WebFetch 仅取得目录/发布史与 §2.1，§2.8 正文未含；改用 PowerShell `Invoke-WebRequest` 下载全文（约 897733 字节）后以 `Substring`+regex 去标签+`HtmlDecode` 抽取 §2.8.x 正文一手定义 [S1]；同法取得 `swephprg.htm` 常量表 [S2]。

---

## 1. 经典谱系表

| 序 | 典籍 | 年代（争议） | 核心贡献（在体系中的位置） | 层累 / 分歧 | 出处 |
|---|---|---|---|---|---|
| 1 | 《Vedanga Jyotisha》（Lagadha） | 传统托前 1200–1400 BCE；〔二手·学术〕多定较晚，成书下限争议大 | **纯天文历法，非论命**：5 年 yuga、置闰、tithi/nakshatra/karana、月球太阳运动推算、Lagna 雏形；为「时间坐标」奠基 | 两种传本（Ṛg 系 36 颂 / Yajur 系 43 颂）；**27 vs 28 Nakshatra**：本典含 Abhijit 作 28 宿，命理传统主用 27 宿 [§2] | 〔二手·学术/待核〕S13 |
| 2 | 《Yavanajātaka》（Yavaneśvara / Sphujidhvaja） | Pingree 定 149/269–270 CE；Bill Mak 定 4–6 世纪〔二手·学术，两说并列〕 | **希腊化占星传入印度最早系统证据**：十二宫、上升、行星吉凶、希腊术语音译（`horā`←ὥρα、`kendra`←κέντρον、`trikoṇa`←τρίγωνον）；由「Nakshatra 历法」转向「黄道 horoscopy」 | Yavaneśvara 与 Sphujidhvaja 是否同一人、散文原本与韵文改写成书年代、149 是「希腊王纪元」还是塞种纪元——**学界无定论，并列保留** | 〔二手·学术/待核〕S11 S12 |
| 3 | Varāhamihira《Bṛhat Jātaka》《Bṛhat Saṃhitā》 | 6 世纪（约 505–587 CE），年代较确定 | 《Bṛhat Jātaka》= genethlialogy（本命）标准教科书，系统整合 Rashi/Graha/Bhava/Dṛṣṭi/Yoga/Daśā；《Bṛhat Saṃhitā》为百科（含 Saṃhitā、Muhūrta） | 属「汇编定型」而非原创；后人常把晚出规则回挂其名 | 〔二手·学术〕S13 |
| 4 | 《Bṛhat Parāśara Horā Śāstra》(BPHS) | **层累成书，年代争议最大**：核心或 7–8 世纪，今本定型可晚至 10–16 世纪；Sitaram Jha 梵文本 1944、R. Santhanam 英译 1984、另有 1905 刊本 | **Parashari 体系集大成**：Vimśottarī 等 Daśā、Ṣoḍaśavarga 分盘、Yoga、Śaḍbala、Kāraka、Avasthā、Argala、functional benefic/malefic、Gochar | **典型层累复合文本**：章数不一（约 97–100 章）、Gonda/Pingree 认定非单一作者、不同章规则互斥（如 Daśā 适用条件、Dṛṣṭi）；详见 §8、§10，**框架不得替古人调和** | 〔原文·分章英译转录〕S3 S4；〔一手·全文未取得，待核〕S8；〔二手·学术〕S13 |
| 5 | 《Phaladīpikā》（Mantreśvara） | 约 13–16 世纪，争议 | 28 章，重 Yoga、Daśā、宫主判读、Gochar、行星性质；判读手册化 | 成书年代与作者籍贯无定论 | 〔二手·学术/待核〕S13 |
| 6 | 《Sārāvalī》（Kalyāṇa Varma） | 约 8–10 世纪 | 早期独立 horoscopy 文本，重行星本性、Yoga、Avasthā | 与 BPHS 先后关系有争议；部分章句与 BPHS 互见 | 〔二手·学术/待核〕S13 |
| 7 | 《Jātaka Parijāta》 | 约 14–15 世纪（托 Vaidyanātha，争议） | 汇编 Parashari + 补充，细化 Yoga、Daśā、Aṣṭakavarga 用法 | 作者/年代伪托；内容多转录前典 | 〔二手·学术/待核〕S13 |
| 8 | 《Uttara Kālāmṛta》 | 年代偏晚（约 16–17 世纪或更晚），作者「Kālidāsa」多认为伪托 | Nakshatra 级细化、Avasthā、Kāraka、配偶子女、Gochar | 伪托层累；与「Kālāmṛta」关系混乱 | 〔二手·学术/待核〕 |
| 9 | 《Jaimini Sūtras》 | 年代争议（早至公元初、晚至中世纪） | **与 Parashari 并行的独立体系**：Cara/Rāśi Daśā、7/8 Kāraka（AK…DK）、Argala、Ārūḍha Pada / Upapada Lagna、Rāśi Dṛṣṭi | 与 Parashari 的 Daśā、相位、Kāraka 定义**系统性不同**；7 vs 8 Kāraka、Rahu 是否参与分歧；经文残缺、注疏派别多 | 〔二手·学术/待核〕S13；BPHS Ch.32 相关句见 S3 转录 |
| 10 | 《Tājika Nīlakaṇṭhī》（Nīlakaṇṭha） | 1544 或 1587 CE，**两说并列** | **波斯-阿拉伯影响**：Varṣaphal 太阳返照年盘、Muntha、Varṣeśa、Saham、16 Tājika yoga、Mudda Daśā、接近西占的度数相位 | 属 Tājika（=阿拉伯 Ṭājik）传统，非本命 Parashari；年代、波斯源文本对应有争议 | 〔二手·学术/待核〕S13 |
| 11 | Kerala / Nādi 传统（附） | 中世纪至近世，文本多为 palm-leaf 传承 | Kalacakra / Nādi Daśā、D9 特殊读法、Nādi 断诀 | 口传/写本，**公开一手文本稀缺**，规则分歧最大 | 〔待核〕S17 |

**谱系主线**〔推断，据上表〕：历法层（Vedāṅga）→ 希腊黄道 horoscopy 输入（Yavanajātaka）→ 印度化定型（Varāhamihira）→ Parashari 集大成（BPHS，层累）→ 手册化与分科（Phaladīpikā/Sārāvalī/Jātaka Parijāta/Uttara Kālāmṛta）→ 并行体系（Jaimini）与外来源流（Tājika）。**本框架 Jyotish 轨以「Parashari + sidereal/Lahiri + Vimśottarī」为基线，Jaimini/Tājika/KP 作为可插拔参数层**（§8、§9）。

---

## 2. 宇宙观与时间观：sidereal 黄道、ayanāṃśa 与 27 Nakshatra

### 2.1 两套黄道与换算（全部可算法化）
- **tropical（回归黄道 / 西占）**：以春分点为 0° Aries，随岁差移动。**sidereal（恒星黄道 / 印占）**：以恒星背景固定，0° Aries 锚定在 Ashwinī 宿首（对齐 Spica/Citrā 180°）〔一手·官方定义〕S1。
- 换算核心式〔推断，据 S1 定义〕：`λ_sidereal = (λ_tropical − θ_aya(t)) mod 360`，其中 `θ_aya` 为 ayanāṃśa（岁差角）。ayanāṃśa 源于春分点每年西退约 `50.29″`、约 `1°/72 年`〔二手·天文常数，交叉校验〕。
- Swiss Ephemeris 以 `swe_set_sid_mode (int32 sid_mode, double t0, double ayan_t0)` 切换模式，并用 `SE_SIDM_*` 常量编号〔原文·官方源码手册〕S2：

| 常量 | 值 | 说明 |
|---|---|---|
| `SE_SIDM_FAGAN_BRADLEY` | 0 | 西占 sidereal 常用 |
| `SE_SIDM_LAHIRI` | 1 | 印度标准（默认） |
| `SE_SIDM_DELUCE` | 2 | — |
| `SE_SIDM_RAMAN` | 3 | B.V. Raman |
| `SE_SIDM_KRISHNAMURTI` | 5 | KP |
| `SE_SIDM_YUKTESHWAR` | 7 | Sri Yukteswar |
| `SE_SIDM_TRUE_CITRA` | 27 | True Chitrapaksha |
| `SE_SIDM_LAHIRI_1940` / `_VP285` / `_ICRC` | 43 / 44 / 46 | Lahiri 变体 |
| `SE_SIDM_KRISHNAMURTI_VP291` | 45 | KP 变体 |
| `SE_SIDM_USER` | 255 | 自定义 (t0, ayan_t0) |

### 2.2 Lahiri / Chitrapaksha 的精确定义（本次核实的关键一手）
- **印度历法改革委员会（ICRC）1955 年**将基于**恒星 Spica / Citrā** 的 ayanāṃśa 定为印度国家标准〔原文〕S1：*"The 'Lahiri ayanamsha' was introduced by the Indian Calendar Reform Committee (ICRC) on the occasion of the Indian calendar reform in 1955, when the ayanamsha based on the star Spica/Citra was declared the Indian standard."*
- IAE 1985 标准值〔原文〕S1：`ayanamsha = 23°15′00″.658 @ 21 March 1956, 0:00 TDT (Lahiri, Spica)`；官方 `swetest -b1.1.2000 ... -sid1` 输出 `ayanamsa = 23°51′25.5324 (Lahiri) (IAE 2019: 23°51′25″.53)`——**与任务要求「2000 年约 23°51′」吻合**〔原文〕S1。
- **True Chitrapaksha ≠ 标准 Lahiri**：S1 §2.8.5 明确 *"Spica is always exactly at 180° or 0° Libra in ecliptic longitude (not polar!)"*，并单列 `27) True Chitrapaksha ayanamsha`。即「Citrā 恒在黄经 180°」是 True 版定义，与 ICRC 版（1956 纪元值固定 + 岁差率）**不完全同一**〔原文〕S1；框架须把 `sid_mode` 存为参数，不可混用。

### 2.3 其他 ayanāṃśa 差异及对宫位的实际影响
〔原文·S1 §2.8.6/§2.8.9〕：Raman 用 zero ayanāṃśa year **389 CE**；Yukteshwar 用 **499 CE** 且岁差率取 `54″/year`（文档指出 2000 年因此与标准差约 `6′40″`）；Krishnamurti 与 Lahiri 相差约 **4–5 arcmin**。各值差异 0.1°–2° 级。
→ **对宫位的实际影响**〔推断，关键〕：Rashi 每宫 30°，1–2° 差通常**不改 Rashi 归属**，故 D1 多数不变；但会改 **①Nakshatra（13°20′）边界 → 宿主与 Vimśottarī 起点反转；②pada / D9（3°20′）边界 → Navāṃśa 全盘变；③KP sub（分钟级）→ sub-lord 变；④上升若贴近 Rashi 边界 → Lagna 换宫，进而 functional benefic/malefic、Kendra/Koṇa、Yoga Karaka 全链翻转**。这就是「ayanāṃśa 选择导致结论翻转」的机制，见 §9、§10。

### 2.4 27 Nakshatra（不是 28）
- `27 × 13°20′ = 360°`；每宿 4 **pada**，`13°20′ / 4 = 3°20′`〔原文/算法共识〕。
- **Vimśottarī 起点固定 `Ashwinī = Ketu`**，九主星循环 `Ketu→Venus→Sun→Moon→Mars→Rahu→Jupiter→Saturn→Mercury`〔原文·S4：BPHS Ch.46 年数序列；起点见 §5 表〕。
- **27 vs 28**：Vedāṅga Jyotisha 含 **Abhijit** 为第 28 宿〔二手·学术/待核〕；命理/历法主流用 **27**（Abhijit 降为 Rohinī/Aśleṣā 间的穿插），本框架取 27〔推断〕。
- **pada 与 D9 易混**：pada 从「宿首」起每 3°20′；Navāṃśa 是「从 Aries 0° 起每 3°20′ 一段、9 段循环」。二者宽度相同、起点机制不同，代码须分别实现〔推断〕。

---

## 3. 核心概念定义表

### 3.1 12 Rashi / 12 Bhava / 分宫制
| 概念 | 定义 | 算法/分歧 |
|---|---|---|
| **12 Rashi** | Meṣa…Mīna，各 30°，sidereal 固定自 Ashwinī 0° Aries 起 | λ_sid 整除 30° 取宫 |
| **12 Bhava** | 自 Lagna（上升）起编号 1–12 的「后天宫」 | 与 Rashi 编号可不同（整宫制下 Bhava k = Rashi (Lagna+k−1)） |
| **整宫 Rashi 制 (whole-sign)** | 一 Rashi = 一 Bhava，Parashari 判读主流 | 最简单、对上升度数不敏感（仅对 Lagna 所在 Rashi 敏感） |
| **Śrīpati / Bhava Chalit** | 不等宫，以 **Lagna 为 1 宫中点**、中天为 10 宫中点，四点插值定 cusp | 行星可「落 Rashi A 却在 Bhava B」，需 `bhava_madhya` 判定〔注〕 |
| **Placidus** | 西占主流分宫；**印占非主流，主要经 KP 引入** | KP 用 Placidus cusp + sub-lord，见 §8 |
| **BPHS 的 Bhava 中点** | 多以 Lagna 度数作 1st house 中点或参考点 | 与本命盘判读的整宫制并存，框架双轨存储〔推断〕 |

### 3.2 9 Graha
`Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn, Rāhu, Ketu`〔原文·体系共识〕。**Rāhu/Ketu 为月球交点（北/南交点），非实体行星，恒逆行**；**不含 Uranus / Neptune / Pluto**（印占体系不纳入）。Rāhu/Ketu 是否「有 own sign / 入庙落陷」各家分歧大，本框架不将其列入确定算法〔推断，见 §4、§8〕。

### 3.3 分盘（Varga）体系
| 分盘 | 别名 | 每份宽度 | 用途 |
|---|---|---|---|
| D1 | Rāśi | 30° | 本命主盘 |
| D2 | Horā | 15° | 财富 |
| D3 | Drekkāṇa | 10° | 兄弟 |
| D4 | Caturthāṃśa | 7°30′ | 居所 |
| D7 | Saptāṃśa | 30°/7 ≈ 4°17′ | 子女 |
| **D9** | **Navāṃśa** | **3°20′** | **配偶/婚姻、行星内在强度；合婚核心** |
| D10 | Daśāṃśa | 3° | 事业 |
| D12 | Dvādaśāṃśa | 2°30′ | 父母 |
| D16 / D20 / D24 / D27 / D30 / D60 | Ṣoḍaśavarga 等 | … / **D60 Shashtiamsa = 0°30′** | 精细吉凶 |
- **Ṣoḍaśavarga** = 16 种分盘的总称；以 D1/D9 权重最高〔注〕。
- **Vargottama**：某星 D1 与 D9 落在同 Rashi，视为增强〔注〕。
- **D9 计算分歧**：常规 Parashari「从 Aries 0° 起按 3°20′ 分段、依 Rashi 奇偶定顺/逆映射」vs Nādi / Krishna Mishra / Sanjay Rath / Kalacakra navāṃśa 的起点与顺逆之争——**并列保留，见 §8**，框架把 `navamsa_rule` 设为参数。

### 3.4 宫主星：functional benefic / malefic（依 Lagna 而变）
**自然吉凶**〔原文·体系共识〕：Jupiter、Venus、盈月、无染 Mercury 偏吉；Sun、Saturn、Mars、Rāhu、Ketu、亏月偏凶。**功能吉凶**则随上升重算——这是与「自然吉凶」并列、且判读时**优先级更高**的一套〔推断〕。

BPHS Ch.34 一手英译〔原文〕S3：
> *"Benefics owning Kendras will not give benefic effects, while malefics owning Kendras will not remain inauspicious. The lord of a Koṇ will give auspicious results."*
> *"If one and the same grah gets the lordships of a Koṇ as well as a Kendra ... it will prove specially a Yog Kārak."*

规则归纳〔推断，据 S3 + 通行本〕：
- **Koṇa（1/5/9）主** → 功能吉；**Kendra（1/4/7/10）主** → 中性偏吉，但「自然吉星守 Kendra 反不纯吉、自然凶星守 Kendra 反不纯凶」；**3/6/11 主** → 功能凶倾向；**8/12 主** → 不吉（8 主有条件）；**2/7 主 = Māraka**（BPHS Ch.44：*"Dhan and Yuvati Bhava are Marak Bhavas"*〔原文〕S3）。
- **Lagna 主**兼 Kendra+Koṇa，故特吉；**Yoga Karaka** = 一星兼 Kendra 与 Koṇa 主（典型：Cancer Lagna 之 Mars 主 5/10、Libra Lagna 之 Saturn 主 4/5）。
- **Rāja Yoga** = Kendra 主与 Koṇa 主「相合 / 相望 / 互垣（exchange）」〔原文·S3 归纳〕。
- **Māraka** = 2/7 宫主、2/7 宫内凶星等，主寿限相关〔原文〕S3。
- **框架决定**〔推断〕：`functional_role(lagna, planet)` 必须实现为查表 + Kendra/Koṇa 交集判定，**不可把自然吉凶写死为结论**；自然吉凶仅作次级权重。

---

## 4. 行星状态判定表

### 4.1 尊贵度（入庙/落陷精确度数）
| 行星 | 入庙 Ucca（度） | 落陷 Nīca（度） | 本宫 Swakṣetra | Mūlatrikoṇa〔注·各派范围不一，待核〕 |
|---|---|---|---|---|
| Sun | Aries **10°** | Libra **10°** | Leo | Leo 0°–10°（或 20°） |
| Moon | Taurus **3°** | Scorpio **3°** | Cancer | Taurus 4°–20° |
| Mars | Capricorn **28°** | Cancer **28°** | Aries, Scorpio | Aries 0°–12° |
| Mercury | Virgo **15°** | Pisces **15°** | Gemini, Virgo | Virgo 16°–20°（分歧大） |
| Jupiter | Cancer **5°** | Capricorn **5°** | Sagittarius, Pisces | Sagittarius 0°–10° |
| Venus | Pisces **27°** | Virgo **27°** | Taurus, Libra | Libra 0°–15° |
| Saturn | Libra **20°** | Aries **20°** | Capricorn, Aquarius | Aquarius 0°–20° |
| Rāhu / Ketu | **分歧，不列入确定算法** | 分歧 | 分歧 | 分歧 |

〔注·待核〕上表入庙/落陷度数为通行本共识，Mūlatrikoṇa 范围各家差异显著，且 Rāhu/Ketu 归属无定论；本框架对 Mūlatrikoṇa 与 Rāhu/Ketu 相关项**参数化并标待核**，不静默取一家。

### 4.2 燃烧（combustion / Astangata）阈值
与 Sun 的角距小于下列值即「燃烧」〔注·通行表，一手原文未逐条核，待核〕：Moon `12°`、Mars `17°`、Mercury `14°`（逆行 `12°`）、Jupiter `11°`、Venus `10°`（逆行 `8°`）、Saturn `10°`。Rāhu/Ketu 无实体、不适用。燃烧削弱该星「施吉」能力，但各家对「逆行是否改变阈值」「燃烧是否反而增凶」有分歧。

### 4.3 逆行 / Śaḍbala / Avasthā
- **逆行**：外行星（Mars 起）在会合周期附近逆行；Rāhu/Ketu 恒逆。逆行对强度（Chesṭā Bala）与判读的影响各派不一〔注〕。
- **Śaḍbala 六力**〔原文·BPHS 体系〕：① Sthāna Bala（位置力，含 Ucca/三合/本宫/…）② Dig Bala（方向力）③ Kāla Bala（时间力）④ Chesṭā Bala（运动力）⑤ Naisargika Bala（固有强度，Sun 最强）⑥ Dṛk Bala（相视力）。以 **Rūpa / Ṣaṣṭyāṃśa（60 单位）** 计，各行星有「强」阈值，用于判定「能否兑现 Yoga」〔注·数值表待核〕。
- **Avasthā**：BPHS Ch.45 五态〔原文〕S3：*"Bāl, Kumār, Yuv, Vṛddh, and Mṛt Avastha ... at the rate of six degrees in odd rāśis. In the case of even rāśis this arrangement is in reverse order."* 即奇数宫每 6° 顺行授态、偶数宫逆序；另有九态 Śayanādi / Lajjitādi 等体系〔注〕。

### 4.4 Dṛṣṭi：印占「相望」≠ 西占「度数相位」
**根本差异**〔推断〕：西占以精确角距（0/60/90/120/180°）定义相位；**印占以「Rāśi 相望 / 行星相望」定义**——行星从第 n 宫「望向」第 (n+k) 宫，与宫内具体度数无关，是「星座对星座」的离散关系。所有行星普遍第 **7** 宫相望；特殊相望如下（**规则互斥，并列保留**）：

| 行星 | 特殊相望（常见 Parashari 整理） | 任务给定 / 另系 | 说明 |
|---|---|---|---|
| Mars | **4 / 7 / 8** | **4 / 7 / 10** | 用户给定 4/7/10；检索到的多数整理作 4/7/8。**A 系说 8，B 系说 10，不调和，框架设为参数**〔待核〕 |
| Jupiter | **5 / 7 / 9** | 5 / 7 / 9 | 一致 |
| Saturn | **3 / 7 / 10** | 3 / 7 / 10 | 一致 |
| Rāhu / Ketu | 有说 **5/7/9**（同 Jupiter）、有说**仅 7**、有说**无特殊相望**、有说按逆数取 | 分歧 | 与 Jaimini Rāśi Dṛṣṭi 又不同；**一律并列，待核** |

### 4.5 Argala（干预 /  obstruction）
〔原文·BPHS Ch.31 / Jaimini 转录，待校〕：`2nd / 4th / 11th` 对某宫起 **Argala**（助推）；`3rd / 10th / 12th` 起 **Virodha Argala**（阻碍）；`5th` 为特殊 Argala、`9th` 为阻碍；**Rāhu/Ketu 逆数取宫**；最终以 Argala 与 Virodha 的**数量/强度比较**决定是否成立。此「数量与强度比较」属判读，不可完全算法化（§9）。

### 4.6 Yogas 条件表
| Yoga | 成立条件 | 备注 |
|---|---|---|
| **Gaja Keśarī** | Jupiter 在 Moon 起算的 Kendra（1/4/7/10 宫） | 常见；有派要求 Jupiter 非落陷/非燃烧〔注〕 |
| **Pañca Mahāpuruṣa** | Mars/Mercury/Jupiter/Venus/Saturn 各自**本宫或入庙**且居 Lagna 起算的 Kendra → Rucaka/Bhadra/Haṃsa/Mālavya/Śaśa | 5 种 |
| **Rāja Yoga** | Kendra 主 + Koṇa 主 相合/相望/互垣；或 Yoga Karaka 得力 | §3.4 |
| **Dhana Yoga** | 2/5/9/11 主星关联，或 2 主 + 11 主、5 主 + 9 主 相合/相望 | 组合繁多，各派列举不一〔注〕 |
| **Kemadruma** | Moon 的**第 2 与第 12 宫皆无行星** | 豁免：Kendra 有行星 / 有相望 / Moon 与 Jupiter 关联等，各派不一〔注〕 |
| **Guru Cāṇḍāla** | Jupiter 与 Rāhu 同宫 | 判词争议大 |
| 其他 | Guru Maṅgala、Budha-Āditya、Nīcabhaṅga、Viparīta Rāja Yoga 等 | 条件多，作可选特征层〔推断〕 |

---

## 5. Nakshatra 与 Dasha 对照表

`27 宿 × 13°20′ = 360°`；宿主九星循环；Vimśottarī 年数 `Ketu7 / Venus20 / Sun6 / Moon10 / Mars7 / Rahu18 / Jupiter16 / Saturn19 / Mercury17`，总和 **120**〔原文·S4 BPHS Ch.46 + 起点共识〕。每宿 4 pada，各 `3°20′`（pada 用于 D9/性格细分，见 §2.4）。黄经为 sidereal。

| # | Nakshatra | 黄经范围（sidereal） | 宿主 | Daśā 年 | # | Nakshatra | 黄经范围 | 宿主 | Daśā 年 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Aśvinī | Aries 0°–13°20′ | **Ketu** | 7 | 15 | Svātī | Libra 6°40′–20° | Rahu | 18 |
| 2 | Bharaṇī | Aries 13°20′–26°40′ | Venus | 20 | 16 | Viśākhā | Libra 20°–Scorpio 3°20′ | Jupiter | 16 |
| 3 | Kṛttikā | Aries 26°40′–Taurus 10° | Sun | 6 | 17 | Anurādhā | Scorpio 3°20′–16°40′ | Saturn | 19 |
| 4 | Rohiṇī | Taurus 10°–23°20′ | Moon | 10 | 18 | Jyeṣṭhā | Scorpio 16°40′–30° | Mercury | 17 |
| 5 | Mṛgaśīrṣa | Taurus 23°20′–Gemini 6°40′ | Mars | 7 | 19 | Mūla | Sagittarius 0°–13°20′ | Ketu | 7 |
| 6 | Ārdrā | Gemini 6°40′–20° | Rahu | 18 | 20 | Pūrvāṣāḍhā | Sagittarius 13°20′–26°40′ | Venus | 20 |
| 7 | Punarvasu | Gemini 20°–Cancer 3°20′ | Jupiter | 16 | 21 | Uttarāṣāḍhā | Sag. 26°40′–Capricorn 10° | Sun | 6 |
| 8 | Puṣya | Cancer 3°20′–16°40′ | Saturn | 19 | 22 | Śravaṇa | Capricorn 10°–23°20′ | Moon | 10 |
| 9 | Āśleṣā | Cancer 16°40′–30° | Mercury | 17 | 23 | Dhaniṣṭhā | Cap. 23°20′–Aquarius 6°40′ | Mars | 7 |
| 10 | Maghā | Leo 0°–13°20′ | Ketu | 7 | 24 | Śatabhiṣaj | Aquarius 6°40′–20° | Rahu | 18 |
| 11 | Pūrvaphalgunī | Leo 13°20′–26°40′ | Venus | 20 | 25 | Pūrvabhādrapadā | Aqu. 20°–Pisces 3°20′ | Jupiter | 16 |
| 12 | Uttaraphalgunī | Leo 26°40′–Virgo 10° | Sun | 6 | 26 | Uttarabhādrapadā | Pisces 3°20′–16°40′ | Saturn | 19 |
| 13 | Hasta | Virgo 10°–23°20′ | Moon | 10 | 27 | Revatī | Pisces 16°40′–30° | Mercury | 17 |
| 14 | Citrā | Virgo 23°20′–Libra 6°40′ | Mars | 7 | | | | | |

**校验**〔推断〕：`7+20+6+10+7+18+16+19+17 = 120` ✓；9 宿主 × 3 轮 = 27 宿 ✓。**Citrā（14）正是 Spica/Citrā 对齐 180° Libra 之锚**（§2.2）——Lahiri 定义与宿表在此耦合。

---

## 6. Dasha 多层嵌套算法（最关键）

### 6.1 Vimśottarī 余额与主序列
输入：出生时刻 Moon 的 sidereal 黄经 `λ`（依赖 `sid_mode`，§2.1）、`ayanāṃśa`。设 `W = 13°20′ = 13.333…°`，九星年数表 `Y = {Ketu:7, Venus:20, Sun:6, Moon:10, Mars:7, Rahu:18, Jupiter:16, Saturn:19, Mercury:17}`，序 `ORD = [Ketu, Venus, Sun, Moon, Mars, Rahu, Jupiter, Saturn, Mercury]`。

```
idx   = floor((λ mod 360) / W)          # 0-based Janma Nakshatra
start = idx * W
f     = (λ - start) / W                 # 已在宿内比例 (0..1)
lord0 = ORD[idx mod 9]
bal   = Y[lord0] * (1 - f)              # 出生时大限余额 ★
```

**与一手原文的对应**〔原文·S4，BPHS Ch.46〕：*"Multiply the Dasha period of the Planet concerned by the period of the stay of Moon in Janma Nakshatra, that has expired and divide that amount by the total period ... If this figure is deducted from the total period of the Dasha, we will get the Balance of Dasha at the time of birth."* 即 `bal = Y − Y·f = Y·(1−f)`，与任务给定式完全等价〔推断〕。

主序列：自 `lord0` 起按 `ORD` 循环，`t_0 = birth_time + bal`（首段结束），此后逐段 `t_{k+1} = t_k + Y[ORD[(idx+k+1) mod 9]]` 年。

### 6.2 多层嵌套（bhukti → … → prāṇa，统一递归式）
〔推断 + 现代实现约定；比例法为体系公理 `ΣY=120`〕以**天**为单位避免浮点年长误差：

```
MahaDays        = Y[M] * YEAR_LEN
AntarDays(B)    = MahaDays     * Y[B] / 120        # bhukti 年数 = Y[M]*Y[B]/120
Pratyantar(P)   = AntarDays(B) * Y[P] / 120        # 三期 = bhukti 时长 * Y[P]/120
Sookshma(S)     = Pratyantar   * Y[S] / 120
Prana(N)        = Sookshma     * Y[N] / 120
（更深层 Deha / … 继续同式递归）
```

- 每层内部子段序均从**该层主星**起按 `ORD` 循环 9 段；因 `Σ_{p∈ORD} Y[p] = 120`，`Σ_9 AntarDays = MahaDays` 自洽 ✓〔推断〕。
- `YEAR_LEN` 分歧〔注·待核〕：多数现代实现用 `365.25` 天（回归/savana 约定）；BPHS 语境另有 saura / 360 tithi 年之说，Narasimha Rao 等用 `365.2425`。**框架把 `YEAR_LEN` 设为参数，不写死**，否则长程 Dasha 日期会漂移。
- 实现要点〔推断〕：全部用儒略日 / `pyswisseph` 累加，不要「年→月→日」逐级取整；每一层起止为绝对时刻，便于与 Gochar、Varṣaphal 对齐。

### 6.3 其他 Dasha 体系与适用条件
| 体系 | 周期 | 年数 / 结构 | 适用条件（分歧并列） |
|---|---|---|---|
| **Aṣṭottarī** | **108 年** | 8 星去 Ketu：`Sun6, Moon15, Mars8, Mercury17, Saturn10, Jupiter19, Rahu12, Venus21`（和 = 108） | 〔原文·S4，BPHS Ch.46〕常见译本：**Rāhu 不在 Lagna、且居 Lagna 主星之 Kendra/Koṇa** 时用；另有版本作「Rahu 在 Lagna 起算之 Kendra/Koṇa」。**各译本条件文字有出入，待核** |
| **Yoginī** | **36 年** | 8 Yoginī 年数 1..8：`Maṅgalā1, Piṅgalā2, Dhānyā3, Bhrāmarī4, Bhadrikā5, Ulkā6, Siddhā7, Saṅkaṭā8`（和 = 36）；起点由 Janma Nakshatra + 3 推算，各派略异〔注·待核〕 | 部分传统用于短周期细断 |
| **Kalacakra** | 常作 108 年 / 含 Paramāyus | Nakshatra-based，含 deha/jīva 参数、顺逆轮、Kerala/Nādi 传统 | 规则复杂、派别分歧最大，**公开一手未取得，待核** S17 |
| **Jaimini Cara / Rāśi Daśā** | 非固定 120 | 12 Rāśi 逐宫，依 Lagna 奇偶与 9th 强宫定方向、以宫到主星距离定每段年数 | 与 Parashari 完全不同的时间模型，见 §8 |

### 6.4 行运 / 返照 / 择时（时间推演的其余部件）
- **Gochar（transit）**：行星过宫，以 **natal Moon**（Janma Rāśi）为基准看吉凶，辅以 **Aṣṭakavarga**（SAV/BAV/Vedha）量化〔注〕。
- **Sade Sati**：Saturn 过 natal Moon 所在 Rāśi 的**第 12 / 1 / 2 宫**，三宫各约 2.5 年、共约 **7.5 年**〔注·通行〕；起止按「入 Rāśi 边界」还是「入 Nakshatra/度数」有分歧，标待核。
- **Varṣaphal（Tājika 年盘）**：太阳返照（solar return）时刻起年盘；**Muntha**（每年推进一宫的「岁点」）、**Varṣeśa**（年主星）、**Saham**（敏感点）、16 Tājika yoga、**Mudda Daśā**（月/日级）〔二手·学术/待核〕S13。
- **Muhūrta（择时）**：依赖 Pañcāṅga 五支（Tithi/Vāra/Nakshatra/Yoga/Karaṇa），查 Tārābala/Candrabala、避 Rāhu Kāla/Gulikā、处理各类 doṣa 豁免〔注〕。

---

## 7. Ashtakoot 36 分完整打分表（Ashtakuta / Aṣṭakūṭa）

合婚八项权重 `1+2+3+4+5+6+7+8 = 36`〔原文/通行体系〕。以下逐项给定义 + 完整分值规则；**多数打分细则来自后人教材/匹配手册，标〔注·待核〕，非严格经典阈值**。

### 7.1 八项总表
| # | Kūṭa | 满分 | 比较对象 | 核心算法 |
|---|---|---|---|---|
| 1 | **Varṇa** | 1 | 双方 Moon Rāśi（或 Lagna，分歧）所属 Varṇa | 4 类 Brahmin/Kṣatriya/Vaiśya/Śūdra；同性或男≥女得 1，反向 0/0.5〔注·版本不一〕 |
| 2 | **Vaśya** | 2 | Moon Rāśi 的「可驯服类」 | 5 类（Manuṣya 人 / Jalacara 水 / Vanacara 林 / Kīṭa 虫 / Sarpa 蛇，另有 Pashu 四足分法）；同类 2、友好 1.5/1、不配 0/0.5〔注·待核〕 |
| 3 | **Tārā** | 3 | 双方 Janma Nakshatra | 见 §7.2，9 星算法 |
| 4 | **Yoni** | 4 | Nakshatra 对应动物 | 14 动物 + 敌对表，见 §7.3 |
| 5 | **Graha Maitrī** | 5 | 双方 Moon Rāśi 宫主星的天然/临时友谊 | Naisargika + Tātkālika Maitrī 复合，5/4/3/1/0〔注·待核〕 |
| 6 | **Gaṇa** | 6 | Nakshatra 三性 | Deva / Manuṣya / Rākṣasa；同 Gaṇa 6，Deva+Manuṣya 5，Manuṣya+Rākṣasa 1，Deva+Rākṣasa 0〔注·分组各派略异〕 |
| 7 | **Bhakūṭa** | 7 | 双方 Moon Rāśi 距离 | 见 §7.2 |
| 8 | **Nādī** | 8 | Nakshatra 三类 | Ādi / Madhya / Antya；**同 Nādī = 0**（Nādī Doṣa，最重），异 = 8 |

### 7.2 Tārā（9 星）与 Bhakūṭa 算法
**Tārā**〔注·通行〕：从**新郎宿**数到**新娘宿**（含起、+1），`mod 9` 得序号；再反数一次取较优者（部分版本双向取吉）。9 星：`1 Janma, 2 Sampat, 3 Vipat, 4 Kṣema, 5 Pratyari, 6 Sādhaka, 7 Vadha, 8 Mitra, 9 Atimitra`。吉星（1/2/4/6/8/9）得 3 分内分配（常 3/1.5 档），**凶星 3 Vipat / 5 Pratyari / 7 Vadha = 0**；分值细表各手册不一〔待核〕。

**Bhakūṭa**〔注·通行〕：设男方 Moon Rāśi 为 `r1`、女方为 `r2`，`d = ((r2 − r1 + 12) mod 12) + 1`（1..12）。

| d | 2/12 | 5/9 | 6/8 | 其余（含 1/1、3/11、4/10、7/7） |
|---|---|---|---|---|
| 得分 | **0** | **0**（部分版本给 7，分歧） | **0** | **7** |

即 **2/12、6/8 忌配**为共识；**5/9 是否忌配各派不一，并列保留**〔待核〕。

### 7.3 Yoni：14 动物与 7 对宿敌
〔注·通行，古典出处待核〕27 宿各配一动物，归 14 类：**马、象、羊/山羊、蛇、狗、猫、鼠、牛、水牛、虎、鹿、猴、獴、狮**。7 对宿敌：

| 敌对 | 敌对 | 敌对 | 敌对 |
|---|---|---|---|
| 马 ↔ 水牛 | 象 ↔ 狮 | 狗 ↔ 鹿 | 蛇 ↔ 獴 |
| 猫 ↔ 鼠 | 猴 ↔ 羊 | 牛 ↔ 虎 | （猴/羊/山羊归类各版本略异） |

评分：同类 `4`、友好 `3`、中性 `2`、敌对 `1` 或 `0`〔注·版本分歧〕。

### 7.4 及格线、Mangal Dosha 与合盘 Kāraka
- **18 分及格 / 25 分优秀**：行业惯例，常引 `Muhūrta Cintāmaṇi` / BIVS 类教材〔注·二手·待核〕S16，**非严格经典阈值**；框架应把阈值存为可配置参数，不写死。
- **Maṅgal / Kuja Doṣa**：Mars 在自 **Lagna / Moon / Venus** 起算的 `1, 2, 4, 7, 8, 12` 宫（南印部分不含 2、或含 5 的不同表 → 并列）；豁免含「双方皆 Maṅglik」「Mars 本宫/入庙」「Jupiter 相望」「28 岁后」等，**传统间差异极大，全部参数化并标待核**。
- **7 个 Jaimini Kāraka**：把 Sun→Saturn 七星按**其所在 Rāśi 内的度数降序**排列 → `AK(Ātma) / AmK(Amātya) / BK(Bhrātṛ) / MK(Mātṛ) / PK(Putra) / GK(Gnāti) / DK(Dāra)`；**DK = Darakāraka** 主配偶〔原文·BPHS Ch.32 相关句见 S3 转录；细则〔注〕〕。
- **7 vs 8 Kāraka 分歧**：8 星方案**加入 Rāhu**，因 Rāhu 逆行故度数取 `30 − degree`，并在 PK 与 GK 间插入 **Pitrikāraka (PiK)**；Ketu 通常**不参与**。**A 系 7 星、B 系 8 星，并列保留**（§8）。
- **Upapada Lagna (UL)**：Jaimini 句 `Upapadaṁ padaṁ pitranucarāt`〔原文·经文转录，待核〕；UL = **第 12 宫的 Ārūḍha Pada**。算法「从某宫数到其宫主，再从宫主数同样步数」；**1/7、4/10 例外是否采用，K.N. Rao 等各家分歧**〔注〕。UL 用于配偶/婚姻，D9 用于配偶质量与婚后走势。
- **D9 合盘**：比较双方 Navāṃśa，看 DK、UL、7 宫主在 D9 的状态；判读部分不可完全算法化（§9）。

---

## 8. 流派分歧表

**规则互斥一律并列保留，写明「A 系说 X，B 系说 Y」，不替古人调和。**

| 维度 | A 系 | B 系 | 对算法/结论的后果 |
|---|---|---|---|
| **Daśā 主干** | Parashari：Vimśottarī（Nakshatra 起点，120 年） | Jaimini：Cara/Rāśi Daśā（Rāśi 起点，非 120）；另有 Aṣṭottarī/Kalacakra/Yoginī 条件体系 | 时间推演**完全不同轨**，须按流派切换整个时间模型 |
| **Kāraka** | 7 星（Sun→Saturn 度数降序） | 8 星（加 Rāhu，`30−deg`，插 PiK） | DK/GK 排位不同 → 配偶/亲属判读翻转 |
| **Rāhu/Ketu 参与** | 参与 Kāraka / 有 own sign / 有特殊相望 | 不参与 Kāraka / 无 own sign / 无特殊相望 | 是否纳入 9 Graha 强度链 |
| **Dṛṣṭi 特殊相位** | Mars **4/7/8**、Jupiter 5/7/9、Saturn 3/7/10 | 任务/另系：Mars **4/7/10**；Rāhu/Ketu 有说 5/7/9、有说仅 7、有说无 | 相望图差异，影响 Yoga 成立判定 |
| **相位范式** | Parashari：Graha/Rāśi 相望（离散宫差） | Jaimini：Rāśi Dṛṣṭi（依 Rāśi 奇偶的方向规则）；Tājika：接近西占度数相位 | 三套相位不可混用 |
| **ayanāṃśa** | Lahiri/ICRC（1955 官方，J2000 ≈ 23°51′） | True Chitrapaksha / Raman / KP / Yukteshwar / Fagan-Bradley / Lahiri_1940/VP285 | Nakshatra/pada/D9/sub 边界可翻转（§2.3） |
| **分宫制** | 整宫 Rāśi 制（Parashari 判读主流）；Śrīpati/Bhava Chalit | Placidus（KP 引入）；BPHS 以 Lagna 为 1 宫中点 | 行星 Bhava 归属与 KP cusp 不同 |
| **KP / Krishnamurti Paddhati** | 整宫 + Vimśottarī | Placidus cusp + **249 sub-lords** + KP ayanāṃśa；27 宿 × 9 不等 sub = 243，6 个跨 Rāśi 边界被拆 → **249**，sub 宽度按 Vimśottarī 年数比例（如 Ketu sub = `7/120 × 13°20′ ≈ 0°46′40″`） | **对出生时间精度要求极高**（sub 边界分钟级），误差放大最甚 |
| **D9 Navāṃśa 计算** | 常规 Parashari：从 Aries 0° 起 3°20′ 分段、依 Rāśi 奇偶定顺逆映射 | Nādi / Krishna Mishra / Sanjay Rath / Kalacakra navāṃśa 的起点与顺逆之争；另有 harmonic 公式与 classical mapping 之别 | 同一 D1 可得不同 D9 → 合婚/配偶结论翻转 |
| **排盘样式** | 北印 diamond：宫位固定、Rāśi 旋转 | 南印 square：Rāśi 固定、宫位移动；另有东印/Bengali 变体 | **数据相同、仅表示不同**，对算法无影响，对界面/读盘有影响〔推断〕 |
| **Maṅgal Doṣa 宫表与豁免** | `1,2,4,7,8,12`，豁免多项 | 南印不含 2 或含 5，参照点 Lagna/Moon/Venus 择一或全取 | 是否判为 Maṅglik 不同 |
| **18/25 分阈值** | 后人教材/行业惯例（Muhūrta Cintāmaṇi 系） | 部分手册另设 20/24 等 | 非经典硬阈值，参数化 |
| **Tājika Nīlakaṇṭhī 年代** | 1544 CE | 1587 CE | 并列 |
| **BPHS 内部** | 某章规则 X | 另章规则 Y（层累所致） | **不调和**，见 §10 |
| **法律地位常见误读** | 「最高法院认定占星是科学」 | 判决仅不干预 UGC 课程设定，**未裁定 astrology 为 science** | 须纠正，见 §10 |

---

## 9. 可计算性清单

| 档 | 项目 | 输入 → 输出 | 参数 / 分歧 |
|---|---|---|---|
| **A 精确可算（确定性）** | sidereal↔tropical 换算 | `λ_trop, sid_mode → λ_sid` | 给定 `sid_mode` 即确定 [S1][S2] |
| A | Nakshatra / pada 定位 | `λ_sid → idx, pada` | 27 宿固定 [§5] |
| A | Vimśottarī 余额 + 全层级 Dasha 起止 | `λ_sid, birth_jd → 时间轴` | `YEAR_LEN` 须参数化 [§6] |
| A | D1/D9/D10/D7/D60 等 varga | `λ_sid → varga Rāśi` | `navamsa_rule` 参数化 |
| A | 入庙/落陷/燃烧/逆行 判定 | `λ_sid, sun_λ → 布尔/等级` | 阈值表待核，Rāhu/Ketu 排除 |
| A | Śaḍbala 数值、Avasthā | `盘 → 六力分数/态` | 数值表待核 |
| A | Aṣṭakoot 各项打分 | `双方 Moon Rāśi/Nakshatra → 0..36` | kūṭa 表待核、Bhakūṭa 5/9 分歧 |
| A | Tārā 序号、Sade Sati 区间、Gochar 过宫时刻、Kāraka 排序、UL/Ārūḍha Pada | 盘 → 值 | 7/8 Kāraka、UL 例外须参数化 |
| **B 参数可算、结论依赖参数** | ayanāṃśa 选择 | `sid_mode → 结论可能翻转` | §2.3 |
| B | 分宫制、D9 流派、Dṛṣṭi 表、Maṅgal 豁免、18/25 阈值、年长 | 参数化开关 | §8 |
| **C 纯判读（不可完全算法化）** | Yoga 是否「成立且有力」 | 多规则冲突时需人裁 | 〔推断〕 |
| C | Dasha 结果语义（事件类目吉凶） | 语义映射 | 不可查表穷尽 |
| C | 功能吉凶最终裁定、Kāraka 取象、D9 配偶质量断语、Argala 数量/强度比较、Vargottama 增益幅度、Tājika Saham、Muhūrta 综合择时 | 解释层 | 〔推断〕 |

**关键放大效应**〔推断〕：出生时间误差 → 上升约 `1°/4 分钟`，D9（3°20′）对度数更敏感，KP sub 为分钟级；**ayanāṃśa 差 1–2° 不改 Rāśi 但改 Nakshatra/pada/D9/sub**（§2.3）。故框架须为每张盘持久化 `(sid_mode, year_len, house_system, navamsa_rule, drishti_table, karaka_scheme)` 六元组参数，否则结果不可复现。

**开源实现**〔一手·源码/README，据检索摘要，源码未逐行核，待核〕：`PyJHora` 默认 `_DEFAULT_AYANAMSA_MODE='LAHIRI'`，基于 `pyswisseph`，支持 17 种 bhava 算法（equal/KP/Śrīpati/Placidus…）、divisional charts、Panchanga、compatibility、KP/Naadi Prasna [S6]；另有 `VedicAstro` / `VedicAstroEngineLite` / `yaegi` 作交叉 [S18]。算法基线可对接 Swiss Ephemeris `swe_set_sid_mode` [S2]。

---

## 10. 盲区与学术检验

1. **文本层累导致规则互斥**：BPHS 非一人一时之作、章数不一、不同章对 Daśā 适用条件/Dṛṣṭi/Argala 给出互斥表述。**框架并列保留，不调和**；凡「某章说 X、另章说 Y」以参数分支实现〔推断，据 S3 S4 S13〕。
2. **ayanāṃśa 选择导致结论翻转**：机制见 §2.3 / §9；`Lahiri(ICRC)` 与 `True Chitrapaksha` 定义本就不同 [S1]，不可当作同一值。
3. **出生时间误差放大**：上升、D9、KP sub 逐级敏感（§9），须记录 `birth_time_precision`。
4. **Rāhu/Ketu 是否参与 Kāraka / 是否有 own sign / 是否有特殊相望**：分歧未决（§8）。
5. **统计检验**：Carlson, S. (1985), *"A double-blind test of astrology"*, **Nature 318, 419–425**〔二手·学术，DOI 10.1038/318419a0〕S7：28 位占星师、116 次 CPI 与 natal chart 匹配试验、命中约 40（≈ 1/3 随机期望），结论 **"clearly refutes the astrological hypothesis"**。后续对实验设计有方法学复议（如 Ertel 等），但针对**本命占星核心主张**的主结论未被推翻〔二手·学术·待核〕。**该结论针对占星整体，非专门针对 Jyotish 算法自洽性**；本框架只沉淀其可计算结构，不宣称预测效力〔推断〕。
6. **印度法律/学术地位**：2001 年 UGC 拟在大学开设 **Jyotir Vigyan** 占星课程，科学界（P.M. Bhargava 等）反对并诉至法院；**最高法院 2004-05-05 判决** `P.M. Bhargava & Ors Vs. University Grants Commission & Anr, [2004] INSC 369`〔一手·判决文本，WebSearch 取得〕S5：法院**不干预 UGC 学术课程决策**、驳回相关请愿。**重要边界**〔二手·学术〕：**法院并未裁定 astrology 是 science**，仅认定属学术自治范畴、法院不宜介入；「最高法院认定占星为科学」是常见误读，框架文档中须明确纠正（§8）。
7. **待核清单（原文未取得）**：archive.org BPHS 全文 [S8]、sacred-texts.com BPHS 英译 [S9]、Gita Press / R. Santhanam 译本说明 [S14]、WisdomLib 经文 [S15]、Kalacakra Dasha 完整规则 [S17]、Aṣṭakoot 古典原文出处与 18/25 阈值 [S16]、combustion/Mūlatrikoṇa/Yoni/Vaśya/Gaṇa 若干细表。以上**均标〔待核〕，不作算法硬依据**。

---

## 11. 来源清单(带URL)

| 编号 | 来源 | URL | 可信度 | 取得状态 |
|---|---|---|---|---|
| [S1] | Swiss Ephemeris 官方文档 `swisseph.htm`（§2.8 Sidereal / §2.8.5 Spica-Citra-Lahiri / Appendix E） | https://www.astro.com/ftp/swisseph/doc/swisseph.htm | **一手·官方** | 全文已下载抽取（本地 ~897733 字节） |
| [S2] | Swiss Ephemeris Programmer's Manual `swephprg.htm`（`swe_set_sid_mode`、`SE_SIDM_*`） | https://www.astro.com/ftp/swisseph/doc/swephprg.htm | **一手·官方** | 全文已下载抽取（~1196899 字节） |
| [S3] | BPHS 英译 Ch.34–45（functional benefic / Maraka / Avasthā / Yoga Karaka） | https://sanskritdocuments.org/doc_z_misc_sociology_astrology/horaashaastraEng34-45.html | **一手·古籍英译转录** | WebFetch 已取得 |
| [S4] | BPHS 英译 Ch.46（Vimśottarī 年数 / 余额公式 / Aṣṭottarī 条件） | https://www.astrojyoti.com/?p=5089/ | **一手·古籍英译转录（准一手）** | WebFetch 已取得 |
| [S5] | Supreme Court of India, `P.M. Bhargava & Ors v. UGC & Anr, [2004] INSC 369 (5 May 2004)` | http://www.liiofindia.org/in/cases/INSC/2004/369.html ；https://www.advocatekhoj.com/library/judgments/index.php?go=2004/may/23.php | **一手·判决文本** | WebSearch 取得判决/摘要 |
| [S6] | `PyJHora` README / 源码 | https://github.com/naturalstupid/PyJHora | **一手·源码/README** | WebSearch 摘要取得，源码未逐行核，标待核 |
| [S7] | Carlson, S. (1985) "A double-blind test of astrology", *Nature* 318, 419–425 | https://doi.org/10.1038/318419a0 | **二手·学术（同行评议期刊）** | DOI/书目确定，正文全文未取得，结论为学界共识，标待核 |
| [S8] | archive.org BPHS 英译全文 `..._djvu.txt` | https://archive.org/details/ParasharaHoraSastra （全文 `/download/ParasharaHoraSastra/BrihatParasharaHoraSastraVedicAstrologyEbook_djvu.txt`） | 一手候选 | **WebFetch/下载均失败，原文未取得，待核**（仅 WebSearch 目录） |
| [S9] | sacred-texts.com（BPHS 英译检索） | https://www.sacred-texts.com/ | 一手候选 | **未找到 BPHS 英译，未取得，待核** |
| [S10] | sanskritdocuments.org 主站 | https://sanskritdocuments.org/ | 一手·文档库 | 可访问，交叉定位用 |
| [S11] | D. Pingree, *The Yavanajātaka of Sphujidhvaja*, Harvard Oriental Series 48 (1978) | 学术专著，无稳定开放 URL | **二手·学术** | 书目确定，在线全文未取得，待核 |
| [S12] | Bill Mak, Yavanajātaka 年代/性质相关论文（4–6 世纪说） | 学术论文，DOI/链接待核 | **二手·学术** | 待核 |
| [S13] | Gonda / Pingree / 各类 Vedic astrology 文本史论著（BPHS 层累、Varāhamihira、Tājika 等） | 学术专著，链接待核 | **二手·学术** | 部分据 WebSearch 摘要，待核 |
| [S14] | Gita Press 梵文本 / R. Santhanam (trans.) *Brihat Parasara Hora Sastra*, Ranjan Pub., 1984 | 译本，无稳定 URL | 一手候选 | **译本说明未取得，待核** |
| [S15] | WisdomLib 经文 | https://www.wisdomlib.org/ | 一手候选 | 未检索/未取得，待核 |
| [S16] | `Muhūrta Cintāmaṇi` / BIVS 类教材（18/25 分阈值） | 后人教材，链接待核 | **注·二手** | 待核 |
| [S17] | Kalacakra / Nādi / Kerala 传统二手整理 | 无稳定 URL | **注·待核** | 待核 |
| [S18] | 其他开源库 `VedicAstro` / `VedicAstroEngineLite` / `yaegi` | GitHub（据 WebSearch 摘要） | **一手·源码** | 源码未逐行核，待核 |

**交叉校验（不作唯一权威）**：Wikipedia / DBpedia 镜像仅用于年代、术语拼写的旁证；Grokipedia、SEO 算命站、商业占星博客、疑似 AI 生成内容一律排除或降级为「待核线索」，未进入上表算法依据。
