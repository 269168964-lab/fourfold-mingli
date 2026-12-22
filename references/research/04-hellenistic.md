# 04 · 西方古典占星 Hellenistic / Medieval / Traditional：谱系、时间主星法与可计算性调研

> 用途：为「四轨命理运算与合参框架」之**第四轨**提供公元前 2 世纪—17 世纪**预测型**占星体系及其时间主星法的文献与算法依据，而非现代心理占星文案。
> 调研日期：2026-11-14。全部结论按下列标记区分归属，正文 `[S#]` 对应文末「来源清单」。

## 0. 标注体系与来源纪律（先读）

- **`〔原文〕`** = 古典典籍、译本导言、官方/机构文档、源码里确实写着的句子（一手）。本轨的一手多为**英译本与译者导言**，因希腊文/阿拉伯文原文非本次可及。
- **`〔现代复原〕`** = 1990s 起 Project Hindsight 以降对残缺技法的**重建**，包括术语定名、算法补全、参数补齐。**不等于古典原文**，是本轨最需显式隔离的一层。
- **`〔注〕`** = 后人注疏、现代教材、行业手册、软件商技术文档的归纳。
- **`〔二手·学术〕`** = 期刊论文、学术专著、权威百科、图书馆书目、同行评议实验。
- **`〔推断〕`** = 本调研据一手/复原材料做的逻辑推演，**不冒充原典**。
- **`〔待核〕`** = 关键结论只有转录或工具站支持、一手页面未取得，或 WebFetch 打不开仅得 WebSearch 摘要。
- **可信度**：一手 > 二手·学术 > 现代复原（须标明复原者）> 交叉校验（Wikipedia 仅作交叉）> 待核。

**已主动排除**（依任务要求）：知乎、微信公众号、百度百科、SEO 星座站、商业占星博客、AI 生成内容站（**Grokipedia 及其镜像** `grokipedia.com` / `grokipedia.opelly.me` 一律不采）。中文 SEO 站（xinglai、yi958、sectastrology、aizhanxing 的搬运页）仅作线索，其独有量化规则**不进入算法依据**。Wikipedia 镜像（WikiZero、Wikiwand、Wikiredia）仅作交叉校验、不作唯一权威。

**来源分层的一个关键判断**〔推断〕：本次大量命中 `astrolium`、`astrocodex`、`tropicalastro`、`astrostarcheck`、`yourhearth`、`stellium.readthedocs`、`kerykeion.net` 等**现代算法站/开源库文档**。它们不是 SEO 星座站，而是有源码、有文献引用的复原者技术文档；但按纪律一律定位为**〔现代复原/注·待核〕**，核心结论必须回挂到 Project Hindsight、Skyscript、Encyclopædia Iranica、Britannica、图书馆书目、同行评议期刊或 GitHub 源码，不得单独作为权威。

**WebFetch 实际失败记录（依要求标「原文未取得，待核」）**：
- Benjamin Dykes 为 Bonatti《Book of Astronomy》所写 `Translator's introduction`（archive.org PDF）[S5]：`fetch failed`。其 whole-sign 原制与「dynamical houses」论述改由 **WebSearch 返回的页面正文摘要**取得（含大段原文），标注 `〔原文·据检索摘要，页面未直接取得，待校〕`。
- ZR 的 Mark Riley《Anthology》Book IV 逐字措辞：stellium 研究文档 [S16] 自述「PDF 抓取被截断到 Book I，引文来自 Riley-via-secondary-citation、Schmidt/Ellen Black、Brennan」，并建议核 Riley PDF pp.~71–82。本调研**未取得该逐字原文**，相关规则一律标 `〔现代复原·待核〕`。
- `projecthindsight.com` 的 TARES 页 [S1]、Valens 目录页 [S2]、Skyscript 词条 [S6][S7][S8]、Project Hindsight《占星家目录》[S4]：**WebFetch 全文取得成功**。

**规则互斥时的处理**：任务给定的福点公式与主流复原式**互为昼夜反转**（§3.5），Ptolemy 又是第三式。三者并列保留、不调和，框架以 `lot_formula_profile` 参数化。凡「A 系说 X、B 系说 Y」一律写明。

---

## 1. 谱系断代表

| 序 | 人物 / 典籍 | 年代（争议） | 核心贡献（在体系中的位置） | 层累 / 分歧 | 出处 |
|---|---|---|---|---|---|
| 1 | 《Enūma Anu Enlil》/ 巴比伦星座占 | 约 2000–1600 BCE 编纂；5 世纪 BCE 十二星座各 30° 标准化；最早个人命盘 **410 BCE** | **预兆占（mundane omen）**：约 7000 条天象—国家/君王对应；供观测与算术；**无上升、无宫位**。经阿契美尼德时期西传埃及/希腊/印度 | 410 BCE 命盘仅列行星位置、无 Asc 无 houses（Francesca Rochberg 研究）；Berossus 约 280 BCE 传入希腊〔二手·学术/待核〕 | 〔二手·学术〕[S10][S60][S61] |
| 2 | 希腊化埃及综合（亚历山大里亚） | 约 2 世纪 BCE 起 | 巴比伦观测/算术 + 埃及 **36 decans** + 希腊地心几何/斯多亚 *sympatheia* 三源合流，创**本命 horoscopy**：固定出生时刻东方升起度数（*hōroskopos*）、十二 *topoi*、相位、宫主、Lots | 史家多认为由埃及神庙附近的一个学者圈**短时设计**而非民俗渐变；Nechepso/Petosiris 文本「以晦涩韵文写成」 | 〔二手·学术〕[S10][S60] |
| 3 | Nechepso–Petosiris / Hermes Trismegistus 伪托 | **2 世纪 BCE**（Firmicus 传承链：Hermes→Asclepius→Nechepso/Petosiris）；「没有理由认为早于亚历山大征服」 | 奠基根文本：日蚀判读、寿限、**福点计算**、十二宫位、《Panaretus》**七个 Lots**、decans 与 faces、iatromathematics | **明确伪托**：法老 Nechepso + 祭司 Petosiris；原书佚，仅存后世引文；Valens 论福点的若干异文「可能源于对根文本的不同解读」；*Liber Hermetis* 部分材料或出其系统 | 〔原文〕[S4]；〔二手·学术〕[S10][S60] |
| 4 | Dorotheus of Sidon《Carmen Astrologicum / Pentateuch》 | 1 世纪 CE；Pingree 据书中命盘定活动期 **25–75 CE** | 五卷教谕诗：I 本命要素与尊贵、II 婚姻子女与相位、III *haylāj/kadhkhudāh* 寿限、IV 太阳返照/行运/推运、V **katarchic（择时/卜卦）主要源头**；「几乎每个论题都要考察 trigon lords」；对阿拉伯本命占星影响最大 | 3 世纪译中古波斯语 → 约 800 CE `Omar Tiberiades / ʿUmar al-Ṭabarī` 阿拉伯译本（含波斯语、梵语术语 → 萨珊增补）；希腊文仅存残片；Pingree 1976 Teubner 校勘 / 英译 | 〔原文〕[S4][S21] |
| 5 | Manilius《Astronomica》、Thrasyllus《Table》、Teucer of Babylon、Balbillus | c. 10 CE / d. 36 CE / 1 世纪 / 1 世纪末 | 拉丁教谕诗、福点起算的衍生宫、**octotopos 八宫**、decans 首次系统判读、最早希腊语纪年命盘（43/72 BCE） | **Thrasyllus 主张春分点在白羊 8°**——希腊化内部并非铁板一块的回归黄道〔原文〕[S4]；目录评 Manilius「未必真懂其所诗化的传统」 | 〔原文〕[S4]；〔二手·学术〕[S61] |
| 6 | **Vettius Valens《Anthology》** | 2 世纪 CE（Ptolemy 的年轻同代） | **实操派主干**：九卷、含大量真实命例；《Anthology》「或于 5 世纪被大幅编辑」；**Book IV 集中多套时间主星系统**、Lots、dodekatemorion、界、年主星；被目录判为「最可能代表希腊化主流」 | 目录明言：其 Book IV 众多 time-lord 系统「在后世传统中几乎无存」——这正是 20 世纪必须复原的原因；Abram 的「从福点/精神点释放」被 Valens 引用 | 〔原文〕[S2][S4] |
| 7 | **Ptolemy《Tetrabiblos》** | 2 世纪 CE | 四卷；以**斯多亚/亚里士多德自然哲学**重构占星，按季节性质论证回归黄道（I.10）；系统化相位、尊贵、宫位；Book III/IV 寿限与财富用福点 | **与 Valens 的根本分歧**：目录原文「首先是理论修正主义者」「拒斥了所继承传统的大量内容」「其教学**绝不代表希腊化主流**」「是否执业存疑」；二人同尚「自然」而非「神秘」、同批早期「组合式」写法、同取「综观式」 | 〔原文〕[S4]；〔二手·学术〕[S62] |
| 8 | Paulus Alexandrinus《Eisagogika / Introductory Matters》 + Olympiodorus 注 | c. **378 CE** / 注 c. **564 CE** | Paulus：lots、宫位判读、**twelfth-parts**、circumambulations 导论，支持「Ptolemaic ascensional times」；**七个 Hermetic Lots 的定式出处**。Olympiodorus：雅典占星学校讲稿，含**完整的希腊化 lots 清单** | 该注**原题 Heliodorus，今归 Olympiodorus**；目录评注文「质量不算高」但保存了清单 | 〔原文〕[S4]；〔注〕[S31][S30] |
| 9 | Porphyry《Introduction》、《Tetrabiblos》注；Firmicus Maternus《Mathesis》 | c. 275 CE / 4 世纪中叶 | Porphyry：解释 Ptolemy 术语、依赖 Antiochus、论寿限。Firmicus：八卷拉丁，**最大的单本 delineation 文本源**（行星在宫、相位、月之入/出相位、**decennials**）；自称直承 Hermetic，「似未受 Dorotheus/Ptolemy/Valens 影响」 | Firmicus 同时是**传承链的记载者**（Hermes→Nechepso/Petosiris→Abram/Orpheus/Critodemus），又是特殊类别编纂者——双重身份须分开引用 | 〔原文〕[S4] |
| 10 | Hephaistio of Thebes、Antiochus、**Rhetorius of Egypt** | 5 世纪 / 2 世纪 / **6 或 7 世纪** | Hephaistio《Apotelesmatics》三卷（卷三择时）；**Rhetorius「最后一位有分量的希腊化占星家」**，汇编 Antiochus、系统整理**时间主星程序**、讨论分宫制 | Rhetorius **原本不存，仅存若干晚期拜占庭版本**；目录自身年代「6th century」与条目「6th or 7th」不一致，并列保留 | 〔原文〕[S4] |
| 11 | 阿拉伯/波斯：Masha'allah、Sahl ibn Bishr、**Abū Maʿshar**、al-Kindī、al-Biruni、Ibn Ezra | 8–12 世纪；Abū Maʿshar **787–886**（Balkh→Baghdad，与 al-Kindī 论争后转治占星） | 保存并扩写希腊技法：**essential/accidental dignities、reception、光的传递与收集、Firdaria、年度 profection 与 solar revolution**；Abū Maʿshar《Ketāb al-madḵal al-kabīr / Great Introduction》以亚里士多德自然哲学+哈兰萨比教三重宇宙论为占星辩护，《On the Revolutions of Nativities》为 Firdaria 主要早期出处；al-Biruni《Book of Instruction》§443/§444 并列**阿拉伯与印度两套擢升度数** | 拉丁名 Albumasar、拜占庭名 Apomasar；《Great Introduction》经 Warburg Institute 校译；12–13 世纪 **Toledo 译经运动**入拉丁欧洲 | 〔二手·学术〕[S9][S10][S53][S54][S19] |
| 12 | 拜占庭 → 拉丁中世纪：**Guido Bonatti《Liber Astronomiae / Book of Astronomy》** | c. **1282**；Bonatti c. 1210–1296 | 中世纪 summa：本命、卜卦、择时、尊贵计分、**almuten / hyleg / alcocoden**；Abū Maʿshar 为其常引来源；Firdaria 由此成为欧洲标准 | Dykes 译者导言 [S5] 明言：原希腊化用 **whole-sign**，quadrant 分宫是「晚期古代至盛期中世纪之间」才把「动力区」转成「主题宫」 | 〔原文·据摘要待校〕[S5]；〔二手·学术〕[S53] |
| 13 | **William Lilly《Christian Astrology》** | **1647**，三卷 | 英语最重要卜卦教科书：卷一术语与尊贵度表（5/4/3/2/1 计分）、卷二卜卦逐宫范例、卷三本命；**Regiomontanus 宫位制**、antiscions 章（Bk I ch.21）、combust/USB/cazimi 阈值 | Lilly 自身前后不一：p.113 作 combust 8°30′、USB 17°；p.300 作 USB 12°、cazimi 16′〔原文，Skyscript 指出争议〕 | 〔原文〕[S6][S7][S53] |
| 14 | **20 世纪 Alan Leo 心理占星转向** | 1860–1917；《Modern Astrology》1890；Dane Rudhyar、早期荣格派 | **范式替换**：以「性格/自我实现」取代事件预测；简化为太阳星座；引入 Uranus(1781)/Neptune(1846)/Pluto(1930) 为「现代共主」；Placidus 成默认；**sect 被遗忘**、Lots 只剩福点且常不分昼夜算错 | 「预测变得不时兴，常被主动压制」；「至 1980 年希腊化材料在英语实践中实际已死」〔现代复原·待核〕；占星学界普遍视心理占星为伪科学、有确认偏误批评 | 〔注·交叉〕[S27][S55][S58] |
| 15 | **现代文献复原** | 1992/1993 → 至今 | **Project Hindsight**（1992 UAC 会议动议、1993 Schmidt 立项；Schmidt 希腊语、Hand 总编与拉丁语、Zoller 首年拉丁、Black 文献与资金；1997 Hand 退出另组 ARHAT；1998 并入 Phaser Foundation）[S3]；TARES 计划 **30 卷**，以 Valens《Anthology》、Firmicus《Mathesis》、Ptolemy《Tetrabiblos》、Hephaistio《Apotelesmatics》四部为核心，间插 Hermes/Nechepso-Petosiris/Critodemus/Dorotheus/Paulus/Rhetorius/Porphyry 等残篇 [S1]；**Chris Brennan**《Hellenistic Astrology: The Study of Fate and Fortune》(Amor Fati, 2017, ISBN 9780998588902, xxv+670/696p) 首部现代综合，第 14/16/17/18 章专论 bonification、Lots、Profection、ZR [S11]；The Astrology Podcast (2012–) [S11]；**Demetra George**《Ancient Astrology in Theory and Practice》卷一 2019/卷二 2022；**Benjamin Dykes** 译 Project Hindsight 未及的阿拉伯/波斯/拉丁续篇（Bonatti、Abū Maʿshar、al-Qabīsī、Sahl、Cazimi Press 2017 重译 Dorotheus ʿUmar al-Ṭabarī 本） | 属**选择性复原**〔推断〕：实际复用者约 7–12 个 Lots，而在线公式库列 500+；「Valens 的福点在 2 世纪亚历山大里亚、9 世纪巴格达、13 世纪博洛尼亚、今天都成立，变的是解释框架而非几何操作」[S28]。Brennan 师从 Schmidt、Kepler College、前 NCGR 研究主任 [S11][S56] | 〔现代复原〕[S1][S3][S11][S28][S57] |

**谱系主线**〔推断，据上表〕：巴比伦预兆占 → 亚历山大里亚综合出本命 horoscopy → 伪托根文本（Nechepso-Petosiris / Hermetica）→ Dorotheus 汇编 → **Valens 实操主流 / Ptolemy 自然哲学重构的双峰分歧** → Paulus/Olympiodorus/Firmicus/Rhetorius 编纂与注疏 → 波斯-阿拉伯保存扩张（Abū Maʿshar、al-Biruni）→ Toledo 拉丁译经 → Bonatti/Lilly 集大成 → 20 世纪心理派断层 → 1990s 起 Project Hindsight / Brennan / George / Dykes 复原。**本轨取「Valens 实操 + whole-sign + 回归黄道 + 七政」为基线**，Ptolemaic、象限宫、sidereal、外行星为可插拔参数层。

---

## 2. 宇宙观与时间观

### 2.1 回归黄道 vs 恒星黄道（含「宫位制与黄道基准对照表」）

- **tropical 回归黄道**：`0° Aries = 春分点`（太阳黄经 0°、由南向北过天赤道的瞬间），十二星座为自春分起每 30° 的数学弧，**与背后星座无关**；Ptolemy《Tetrabiblos》I.10 以季节性质（春 Aries 热湿、夏 Cancer 热等）论证必须以二分二至起算，遂成希腊化—中世纪阿拉伯—现代西方主流 [S62]。节气对应：0° Cancer 夏至、0° Libra 秋分、0° Capricorn 冬至〔二手·学术〕[S62]。
- **sidereal 恒星黄道**：锚定恒星背景（印占以 Spica/Citrā 恒在黄经 180° = 0° Libra），差值以 **ayanāṃśa** 表示；岁差约 `1°/72 年`，2026 年两框架差约 **24°07′**（近一整个星座）[S62]；ayanāṃśa 与 `SE_SIDM_*` 参数详见本框架 02-jyotish.md §2.1–2.2。
- **历史关键**：Hipparchus 约 130 BCE 比较 Spica 与 Timocharis/Aristyllus 记录发现岁差，才迫使「随季节 / 随恒星」二选一 [S62]。
- **希腊化并非单一**：Thrasyllus 主张「春分点置于白羊 8°」[S4]（〔原文〕），是回归框架内部一个偏恒星的异说。
- **波斯-阿拉伯是否部分用恒星**〔待核，本次信息不足〕：可确定的是 al-Biruni《Book of Instruction》**同时并列**阿拉伯/希腊度数（§443）与印度度数（§444）[S19]，且印度 sidereal 传统经阿拉伯文献西传；但本次**未取得「Perso-Arabic 判盘普遍采用 sidereal」的一手佐证**，此点标待核，框架只把 `zodiac_frame` 设为参数而不预设结论。

| 基准 / 宫位制 | 分割对象 | 起点 | 关键性质 | 主要使用者 | 对落宫的影响 |
|---|---|---|---|---|---|
| **Whole Sign（整宫）** | 不分割：一星座 = 一宫 | 上升**所在整个星座**为第 1 宫 | 无 quadrant 意义上的 cusp；四轴（ASC/MC/DSC/IC）是「力量集中点」而非宫界 | Valens、Dorotheus、Firmicus 及绝大多数希腊化源；1990s 复原后回潮 [S5][S36] | 对上升**度数不敏感**，仅对上升星座敏感 |
| **Equal / 等宫** | 黄道等分 | 自**上升精确度数**起每 30° | 保留 ASC 为 1 宫 cusp | 部分现代派 | 可切分星座 |
| **Porphyry** | 黄经弧等分 | 四轴间象限各**三等分** | 最简单象限制 | Porphyry of Tyre（3 世纪）[S37] | 中纬度尚可 |
| **Alchabitius / Alcabitius** | **上升度数周日弧的时间** | ASC 升至 MC 的时间三等分 | 时间-based；中世纪阿拉伯标准 | al-Qabīsī、Bonatti [S37] | 同一星可落相邻宫 |
| **Regiomontanus** | **天赤道** 12 等弧 → 大圆投影到黄道 | 赤道分点 | 中世纪拉丁标准、**卜卦默认** | Lilly《Christian Astrology》[S37][S53] | 与上者 cusp 不同 |
| **Campanus** | 主垂圈（prime vertical）等分 | — | 几何最工整、罕用 | 13 世纪 | — |
| **Placidus** | 每度数从地平到子午的**时间**六等分 | 时间-based | 18 世纪起因 Raphael《Tables of Houses》(c.1820) 成为英语世界默认；**高纬 >66° 失效** | 20 世纪心理派主流 [S37][S36] | **与 whole-sign 可差 1–2 宫** |
| **Koch / Topocentric / Morinus / Meridian** | 出生地纬度周日弧 / 本地锥 / 赤道投影 | — | 20 世纪或 17 世纪变体 | 德语区、Uranian 等 | — |

**落宫翻转的机制**〔推断，据 [S5][S36][S37]〕：Dykes 导言给出最清晰的一手区分——原希腊化的象限划分本为**「dynamical houses / 动力区」**，只标示行星强弱，**不标示人生领域**；后来「动力区」被误读成「主题宫」，MC 被要求恒等于 10 宫 cusp，才引发象限制。故 **Profection、ZR、宫主星链必须用 whole-sign**：象限制下拦截（interception）会使一星座跨两宫、另一宫被跳过，导致年主星被跳算或重算 [S41]。同一度数（如 28° Gemini）在 Placidus 可落 10 宫、whole-sign 落 9 宫 [S37]。框架**必须把 `house_system` 持久化**，否则盘不可复现。

### 2.2 地心、七政、时间起算
地心球宇宙（希腊几何 + 斯多亚 *sympatheia*）；**仅七颗可见星** Sun/Moon/Mercury/Venus/Mars/Jupiter/Saturn，不含三王星 [S27][S41]。理由不只是「尚未发现」：Profection 要求**每星座恰有一个 domicile ruler**，现代共主无法覆盖十二宫，故年主星必用传统七政 [S41]。回归年起算于春分（白羊 0°），年主星切换于**生日**而非 1 月 1 日，与 Solar Return 同刻 [S38][S41]。

### 2.3 Sect（昼夜阵营）
日生盘 = 太阳在地平上（ASC–DSC 轴经 MC 一侧），夜生盘 = 太阳在下〔原文/共识〕[S27][S67]。**日 sect：Sun / Jupiter / Saturn；夜 sect：Moon / Venus / Mars；Mercury 依相对太阳晨出/昏出（东出/西入）归属，属桥梁** [S27][S67]。表现：日盘 Jupiter（大吉）施吉更清晰、Saturn（大凶）被缓和；夜盘 Venus（小吉）更清晰、Mars（小凶）被缓和；**失 sect 的凶星更肆、失 sect 的吉星施吉打折** [S27][S47]。水星另涉偕日升/落（heliacal rising/setting）——从日光下重现或隐没，是其 sect 判定的天文基础〔待核〕。**Sect 是本轨被 20 世纪丢失、复原后影响最大的单层概念**：两张相位相同而 sect 相反的盘判读「substantially different」[S27]。

### 2.4 行星喜乐宫 Joys〔注·复原，[S22][S63]〕
`Mercury 1 / Moon 3 / Venus 5 / Mars 6 / Sun 9 / Jupiter 11 / Saturn 12`。对称性直接编码 sect：日间三星（9/11/12）在上半球、夜间三星（3/5/6）在下半球、Mercury 恰在地平线（1 宫）。Joys 还是**宫位含义的推导来源**：5 宫称「good fortune」因 Venus 喜乐、6 宫称「bad fortune」因 Mars、11 宫「good spirit」因 Jupiter、12 宫「bad spirit」因 Saturn [S22]。

---

## 3. 核心构件

### 3.1 Sign 分类
十二星座各 30°；**二分**（阳性/阴性，或日/夜）；**三分四正**：三分 = 四元素三组（Fire Ar/Leo/Sgr、Earth Ta/Vir/Cap、Air Gem/Lib/Aqu、Water Can/Sco/Pis），四正 = 启动/固定/变动（cardinal/fixed/mutable）；二分 + 三分 + 四正构成「sign 是时段性质而非恒星图案」的回归黄道语义 [S62]。另有「相望/相闻」「 commanding/obeying」「rising-time 长短」等希腊化细分类〔待核〕。

### 3.2 尊贵度与相位规则表

| 层级 | 名称 | 定义 | 计分 | 关键度数 / 分歧 |
|---|---|---|---|---|
| 1 | **Domicile 入庙** | 星主其星座 | +5 | Sun Leo；Moon Cancer；Mercury Gem/Vir；Venus Tau/Lib；Mars Ari/Sco；Jup Sgr/Pis；Sat Cap/Aqu [S47] |
| 2 | **Exaltation 擢升** | 在「他人之宫」受尊荣 | +4 | **精确度数**：Sun **Aries 19°**、Moon **Taurus 3°**、Mercury **Virgo 15°**、Venus **Pisces 27°**、Mars **Capricorn 28°**、Jupiter **Cancer 15°**、Saturn **Libra 21°**；Fall 为对宫同度 [S8][S33] |
| — | **Detriment / Fall** | 入庙对宫 / 擢升对宫 | −5 / −4 | [S47] |
| 3 | **Triplicity 三分主** | 元素组三主，随 sect 取用 | +3 | Dorothean 三主：Fire **Sun/Jupiter/Saturn**、Earth **Venus/Moon/Mars**、Air **Saturn/Mercury/Jupiter**、Water **Venus/Mars/Moon**（日/夜/参与）[S47]；**Ptolemy 用两主模型、去参与主、水象独归 Mars** [S34]；Dorotheus 「几乎每一论题都考察 trigon lords」[S4] |
| 4 | **Terms / Bounds 界** | 每星座 5 个不等段，归五颗非发光星 | +2 | **Egyptian**（Valens《Anthology》I.3、总和 Jup79/Ven82/Merc76/Mars66/Sat57=360，Ptolemy 批其「次序不透明」但承认古老且更受传统支持）vs **Ptolemaic**（《Tetrabiblos》I.21，自称得自「旧写本」，按擢升→三分→入庙排序，基础份额 J/V 7°、S/M 5°、Merc 6°）vs **Chaldean**（8/7/6/5/4，Ptolemy 拒绝）[S32][S34][S29]。**「term = bound = 拉丁 terminus」，Dykes 译 bound** [S32] |
| 5 | **Decan / Face** | 每 10° 一段、36 个 | +1 | Chaldean 序 `Sat→Jup→Mars→Sun→Ven→Merc→Moon`，**自 Aries 第一 face = Mars 起**循环 [S34]；埃及 decans 源头（约 2100 BCE 对角星表）、Neugebauer《The Egyptian "Decans"》(1955) [S70] |
| 附 | **Dodecatemoria 十二分度** | 每星座 12 等分 `2.5°` → 144 微宫，求某度的「隐藏主」 | — | 巴比伦源；Neugebauer & Sachs, AfO 16 (1952–53)；Manilius《Astronomica》II.693–748 [S70][S29] |
| 附 | **Almuten Figuris** | 对 5 个 hylegical 点（Sun/Moon/Asc/Fortune/**Prenatal Syzygy**）按上表累加，得分最高者为「盘之主」 | — | 中世纪 Bonatti/Lilly 核心 [S65][S53] |

**擢升度数的跨轨关键发现**〔二手·学术，[S19]〕：al-Biruni《Book of Instruction》**§443 记阿拉伯/希腊度数**（Sat 21° Lib、Jup 15° Can、Mars 28° Cap、Sun 19° Ari、Ven 27° Pis、Merc 15° Vir、Moon 3° Tau），**§444 记「印度占星家」度数**（Sat 20° Lib、Jup 5° Can、Mars 28° Cap、Sun 10° Ari、Ven 27° Pis、Merc 15° Vir、Moon 3° Tau）——**与 02 印占轨 §4.1 表完全吻合**。即西占/印占的擢升度数分歧在 11 世纪一手文献里已被并列记录，非现代讹误。另有 al-Qabīsī 作 Mars 18° Cap、《Treasure of Alexander》作 Mars 21° Cap / Venus 28° Pis、Firmicus 拉丁本 Sat 20° 而编者据 Valens/Dorotheus 改 21° [S19][S33]。**序数 vs 基数陷阱**：古人写「第 21 度」= `20°01′–20°59′`，今人写 `21°` 指量，易生 1° 错 [S19]。**《Tetrabiblos》只给星座不给度数，故精确度数属后起传统** [S33]。

### 3.3 相位体系〔原文/注，[S45][S68][S47]〕
- **希腊化 sign-based「相望 / 见证」**：两星的**星座**处于固定关系即成相位，与具体度数无关；希腊词 *marturia*（testimony）/ *epimarturia*（bearing witness）；不相望者称 **averse / 「看不见」** [S45]。五配置按相隔宫数：合相（同一宫 0°）、六合（2 宫 60°）、刑（3 宫 90°）、拱（4 宫 120°）、冲（6 宫 180°）。**30°（1 宫）与 150°（5 宫）恰是不成相位的两个余数** [S45]。
- **几何来源**：Ptolemy 由「和谐比例」（同音乐音程）推出——圆分 1/2=180、1/3=120、1/4=90、1/6=60，其间不能内接正多边形者不成相位 [S45]。
- **degree-based（Ptolemaic / 度数相位）**：后起（中世纪起细化）以精确角距 + orb 判定，近/现代西方主流；sign-based 重「主题关系」，degree-based 重「强度与触发时刻」[S68]。
- **150° inconjunct / quincunx 的地位争议**：在古典里**不是相位，而是 aversion（不相望）**，主「无法沟通/无关联」；现代（尤其心理派与次要相位研究）才当作 5/12 圆的次要相位 [S45][S68]。**本轨按古典处理：150° 不产生相位，只标「不相望」**〔推断〕。
- **Application / Separation（入/出相位）**：Ptolemy 已区分「正在形成 / 精确已成而离去」，中世纪卜卦与预测高度发展 [S2][S4]；Firmicus《Mathesis》专论「月之入相位与出相位」[S4]。
- **Reception 互容**：两星互落对方尊贵（domicile/exaltation 为主），使凶相位「有路径可走」、损害有边界；Abū Maʿshar、al-Qabīsī 大量论述；kerykeion 以 `MutualReceptionsFactory` 检测 [S46][S18]。
- **Antiscia / Contra-antiscia**：关于 **0° Cancer–0° Capricorn 至点轴**等距的镜像点（「相望相闻」），跨二分轴者为 contra-antiscia；Lilly《Christian Astrology》Bk I ch.21「Of Antiscions」为一手出处（文献定位见 [S70]）。

### 3.4 行星状态〔原文 [S6][S7] + 复原 [S46]〕
| 状态 | 阈值 / 定义 | 争议 |
|---|---|---|
| **Combustion 燃烧** | 与太阳合相被日光掩蔽，严重 debility；Lilly《Christian Astrology》p.113：**同星座且 8°30′ 内** | 更古作者 combustion 界限较模糊，「越近越烈」；Lilly 是否允许跨星座 combust，Skyscript 明言「有争议」[S6] |
| **Under the Beams (USB)** | 多数古文本 **15°**（一说 12°）；Lilly 扩到 **17°**；Lilly p.300 又作 12°——**Lilly 自身两处矛盾，并列保留** [S6][S7] | 入相位趋近 = 能量衰退、出相位 = 缓慢恢复 |
| **Cazimi 日心** | **16′–17′** 内「in the heart of the Sun」，反成**最强增强**（Lilly「fortified greatly」） | 严格阈；用 1° orb 者「已在古典传统之外」[S46]；日食时 Moon 亦可 cazimi |
| **Retrograde 逆行** | 会合周期附近视逆行 | 作为时间主星时「延迟本命承诺、或于该年后段才显」[S65] |
| **Heliacal rising/setting 偕日升/落** | 行星自日光下重现（晨星）/隐没（昏星） | 与 sect、Mercury 归属耦合；本次未取得古典逐条阈值，标待核 |
| **Bonification & Maltreatment** | Robert Schmidt 复原的核心条件体系：同 sect 吉星以相位扶助 = bonification；异 sect 凶星以相位侵害 = maltreatment；**reception 决定损害是否有上限**；cazimi 是 combustion 的唯一反转例外 [S46] | **属现代复原术语**，Brennan 2017 第 14 章专论 [S11]；权重不可查表穷尽 |
| **Joys** | 见 §2.4 | — |

### 3.5 Lots / Arabic Parts（关键）

**名称考**〔二手·学术 [S10][S28]〕：希腊文 *klēroi*（lots / allotments），经阿拉伯语入拉丁被称 *partes*，故「Arabic Parts」是**传播路径的标签、不是来源**；al-Biruni《Book of Instruction》已按宫位列出父母、兄弟、婚姻、子女、疾病、旅行、继承、敌人等大量 lots [S67]。Valens 以福点为「第二上升」：Lot 之宫主生命、**自 Lot 起第 10 宫主地位/名望** [S24]；Ptolemy《Tetrabiblos》IV.2 以「主宰 Lot 的行星」判财富 [S24]。

**福点公式分歧表（三式并列，不调和）**〔原文/二手·学术 [S24][S66][S67][S64]〕

| 式 | 日生 Fortune | 夜生 Fortune | 依据 |
|---|---|---|---|
| **A 任务给定式** | `Asc + Sun − Moon` | `Asc + Moon − Sun` | 本任务所定；恰等于下式 B 的**夜生式**／Spirit 的日生式 |
| **B Valens / Dorotheus / Paulus / Brennan 主流** | `Asc + Moon − Sun` | `Asc + Sun − Moon` | Valens《Anthology》Book II「日间自太阳数至月亮」、夜间反转（同书命例可证）；Robbins Loeb 译 Ptolemy 章句对照 [S24][S66]；Brennan 2017 述此史 [S66] |
| **C Ptolemy 固定式** | `Asc + Moon − Sun` | `Asc + Moon − Sun`（**不反转**） | 《Tetrabiblos》III.10，理由是「月之于 Lot 应如日之于 Asc」，Robbins 称 Lot 为 *"as it were a lunar horoscope"* [S24] |
| **Spirit / Daimon（孪生点）** | `Asc + Sun − Moon` | `Asc + Moon − Sun` | 与 Fortune 关于 Asc 镜像等距（非 180° 对冲）[S64][S30] |

- **数学后果**〔推断 + [S66]〕：`(Asc+Moon−Sun) − (Asc+Sun−Moon) = 2×(Moon−Sun)`，即两式之差是**月相角的两倍**；新月/满月两式几乎重合，弦月时相差 180°（对宫）。据 12 万份美国出生时刻样本，**夜盘两式有 91.8% 落在不同星座**、全样本 45.8% 不同、平均相差约 91° [S66]——这是「软件之间福点不一致」的根因，**也是规则互斥时必须并列、绝不可静默选一的实证理由**。
- **Sect 判定本身也有分歧**：简法看太阳在第 7–12 宫为日盘（第 1–6 宫夜盘），但在日出/日落附近失效；严谨实现改用**太阳几何高度**（含是否计入大气折射的差异，出生后数分钟内可翻转日/夜并把福点甩到对宫）[S65][S67]。

**七个 Hermetic Lots（Paulus《Introductory Matters》378 CE / 托 Hermes《Panaretus》）公式表**〔注·复原 [S30][S31][S29]；绝对黄经 0–360°，结果 mod 360〕

| Lot | 配星 | 日生 | 夜生 | 主题 |
|---|---|---|---|---|
| **Fortune (Tyche)** | Moon | `Asc+Moon−Sun` | `Asc+Sun−Moon` | 身体、物质境遇、「发生在你身上的」 |
| **Spirit (Daimon)** | Sun | `Asc+Sun−Moon` | `Asc+Moon−Sun` | 心智、意志、行动、事业 |
| **Eros** | Venus | `Asc+Venus−Spirit` | `Asc+Spirit−Venus` | 欲望、友谊、自愿之爱 |
| **Necessity (Ananke)** | Mercury | `Asc+Fortune−Mercury` | `Asc+Mercury−Fortune` | 约束、义务、敌对 |
| **Courage (Tolma)** | Mars | `Asc+Fortune−Mars` | `Asc+Mars−Fortune` | 胆识、冒进 |
| **Victory (Nike)** | Jupiter | `Asc+Jupiter−Spirit` | `Asc+Spirit−Jupiter` | 信念、竞赛、成功 |
| **Nemesis** | Saturn | `Asc+Fortune−Saturn` | `Asc+Saturn−Fortune` | 隐秘、不可避免者 |
| Part of Marriage | — | `Asc+DSC−Venus`（**不分昼夜**） | 同 | 婚姻/伴侣 |

〔分歧〕**Valens 对 Eros 与 Necessity 另给仅用 Fortune/Spirit、不用 Venus/Mercury 的公式** [S30]；Olympiodorus 注另存一份完整清单 [S4]；Abū Maʿshar / al-Qabīsī 还给南北交点擢升（Caput 3° Gemini、Cauda 3° Sag），Dykes 判为波斯/印度传说、非希腊 [S33]。

**Lot 判读**〔推断，据 [S24][S64][S30]〕：① 取 Lot 所在**整宫星座与宫位**；② 取该星座 **domicile ruler = Lord of Fortune**，给特别权重；③ 看哪些行星相位/宫内触碰它；④ Valens 以「自福点起第 11 宫 = *place of acquisition*（获取之地）」判财 [S64]；⑤ **Zodiacal Releasing 从 Fortune（物质叙事）与 Spirit（行动/事业叙事）起算**——故「ZR 依赖 Lots，Lots 依赖 sect 与出生时刻」，三者是同一条解释链，任一参数不一致则整条时间轴失效 [S28][S23]。

---

## 4. 时间主星法算法（本轨最关键）

### 4.0 Time Lord 层级思想
希腊 *chronokrator*「时间之主」是**通称，不专指某一技法**：不同时间法各自指派不同行星/星座主管不等长的时段 [S40]。波斯语 `sālkhudā`、阿拉伯语 `ṣāḥib al-sana / rabb al-sana`、拉丁 `profectio`（Bezza/Gansten 考证或为 `perfectio`「完成」的抄写讹变，对应阿拉伯 `intihāʾ/muntahā`）皆指「年主星」[S40]。**Ptolemy《Tetrabiblos》末章给出最早的层级**：primary directions 提供较一般的 chronocrators，profections 与 transits 对其**强化、修正、定时** [S40]。

> **核心方法论（四轨合参最该吸收的一条）**〔推断，据 [S49][S4][S40]〕：多套时间法是**分层叠加、各守其权威，而不是混算成一个分数**。层级链：`长章节（ZR L1 / Firdaria 主期 / Decennials 主期） → 短章节（ZR L2 / Firdaria 子期 / 月度小限） → 当年（Annual Profection 年主星） → 精确触发（Transits / Primary Directions / Solar Arc / Returns / Ingresses）`。判词强度来自「**多套独立证言反复指向同一颗星、同一宫、同一主题**」（repetition increases confidence [S48]），而非任何单一技法能凭空制造事件。

### 4.1 Annual Profection 年小限（可精确算）
1. **推进**：自上升星座起，每满一岁顺行一整星座；`age 0 = 第 1 宫`，生日（非元旦）切换，12 年一循环回到上升 [S38][S41]。
2. **公式**〔源码级原文 [S12][S13]〕：`house = (age mod 12) + 1`；`sign = 该宫（whole-sign）之星座`；`Lord of the Year = get_domicile_ruler(sign)`。**任务特别点明**：`age % 12 == 11` → 第 **12** 宫年（age 11/23/35/47/59…），`age % 12 == 6` → 第 7 宫年（6/18/30/42…）[S39][S41]。kerykeion `traditional.md` 的实例 `age 35 → house 12 → Leo → Sun` 直接验证 [S12]。
3. **必须用 whole-sign + 传统七政**：象限制拦截会跳算/重算年主星；现代共主无法给每宫唯一主 [S41]。
4. **史料 off-by-one**〔原文·据转录，[S39]〕：Valens《Anthology》**IV.11「The Operative Year and the Method of Fractions」**（Mark Riley 英译）令「以当前年数除以 12，余数列为星座」，其 35 岁命例余数 11 → 第 11 宫；因 Valens 以「出生之年为第 1 年」计名，与现代 completed-age 差 1。**框架一律用 `age mod 12`，并保留 `age_convention` 参数记录该史料差异，不静默调和**〔推断〕。
5. **月度小限 Profectional month**：从**当年 profected 宫**起（不是每年重置回第 1 宫），每月一宫；Paulus《Eisagogika》原文「以年所到之宫为起点，把 sought 之月数交给后续诸宫」[S38]。月长分歧：约 28 天（Ptolemy 朔望月近似）、30.4 天（年之 1/12）或 30 天，**并列保留** [S41][S23]。另有日级（每日一宫，第 13 日回到当月宫）[S38]。
6. **起点扩展**：Valens 还从 Sun（名望/父/上位者）、Moon（身体危厄）、MC（行动）、Fortune（获取）、Venus（婚姻）等**主题征象点**分别起 profection，Paulus 则只守 Asc 一处 [S38][S4]。Hermeias 有「以 profections 定 sign of the year」的程序被 Valens 直接引用 [S4]。
7. **与 Solar Return 配合**〔原文 [S40][S41]〕：波斯-阿拉伯传统在**太阳返照盘**中定 `sālkhudā`，兼查该星在本命盘与返照盘的状态；Abū Maʿshar《On the Revolutions of the Years of Nativities》系统化了年/月/日三层。

### 4.2 Firdaria 法达星限（可精确算）
词源阿拉伯 `fardārāt`（单 `fardār`），拉丁 `firdaria / alfridaria`；**75 年**一轮，之后重起 [S25][S44]。年数固定：`Sun10 / Venus8 / Mercury13 / Moon9 / Saturn11 / Jupiter12 / Mars7 / NN3 / SN2`。

| 序 | 日生（sect=日） | 夜生 A（交点在七曜之后，Abū Maʿshar / al-Dāmaghānī / Schoener） | 夜生 B（交点在火星之后，Bonatti / Dykes 推定） |
|---|---|---|---|
| 1 | Sun 10 (0–10) | Moon 9 (0–9) | Moon 9 (0–9) |
| 2 | Venus 8 (10–18) | Saturn 11 (9–20) | Saturn 11 (9–20) |
| 3 | Mercury 13 (18–31) | Jupiter 12 (20–32) | Jupiter 12 (20–32) |
| 4 | Moon 9 (31–40) | Mars 7 (32–39) | Mars 7 (32–39) |
| 5 | Saturn 11 (40–51) | Sun 10 (39–49) | **NN 3 (39–42)** |
| 6 | Jupiter 12 (51–63) | Venus 8 (49–57) | **SN 2 (42–44)** |
| 7 | Mars 7 (63–70) | Mercury 13 (57–70) | Sun 10 (44–54) |
| 8 | NN 3 (70–73) | NN 3 (70–73) | Venus 8 (54–62) |
| 9 | SN 2 (73–75) | SN 2 (73–75) | Mercury 13 (62–75) |

- **子期 7 等分**〔源码级原文 [S12][S44]〕：每个七曜主期切成 `Y/7` 七段，**第一段由主星自身领**，其余按「行星天球降序 / Chaldean order」`Sat→Jup→Mars→Sun→Ven→Merc→Moon` 循环（从主星接着往下）；Sun 期子序即 `Sun, Venus, Mercury, Moon, Saturn, Jupiter, Mars`，每段 `10/7` 年 [S25][S43][S44]。
- **三个并列分歧**（任务点名）：① **交点位置**：夜盘自 39 岁起分叉，A/B 两列给出完全不同的 40–70 岁主星；Steven Birchfield《Firdar》引 Abū Maʿshar《本命年运转论》**卷四第 7 章第 24 节**主张 A，另列「据 Bonatti 推定」的 B，且谨慎指出**不能据此断言 Bonatti 留下了毫无歧义的相反规定** [S42][S43][S25]。日盘不受影响。② **交点是否分主期**：kerykeion 与 astrology-api 明确「节点期**不**切 L2 子段」，称「是传统，不是 bug」[S12][S44]。③ **年长**：kerykeion 用 `JULIAN_YEAR_DAYS = 365.25`，tropicalastro/部分工具用回归年 365.2422 [S12][S25]；主期边界落在**生日的出生时刻**（非午夜），2 月 29 日生者平年 roll 到 2 月 28 或 3 月 1（两实现不同）[S12][S25]。
- **史料**：Abū Maʿshar《On the Revolutions of the Years of Nativities》(9 世纪) 引波斯占星家 **al-Andarzaghar** 故称「波斯」→ al-Qabīsī《Introduction》拉丁摘要 → Bonatti《Book of Astronomy》13 世纪定型 → Vivian Robson 20 世纪英文摘要 [S25][S44]；Ibn Ezra 亦列为「与 profections、solar returns 并列的主预测工具」[S44]。

### 4.3 Zodiacal Releasing（Valens《Anthology》Book IV；写透可算与争议）
希腊 *aphesis*「释放」，Robert Schmidt 1990s 定名，1996 年首译 [S15][S16]。**从 Lot（Fortune 管身体/境遇，Spirit 管行动/事业）所在星座起，按黄道顺序逐星座分配时段，每段长度 = 该星座主星的 lesser/minor years** [S23][S26]。

**可精确计算部分**〔现代复原，多源一致 [S23][S26][S15]〕：
```
LEAST_YEARS = {Moon:25, Sun:19, Mercury:20, Venus:8, Mars:15, Jupiter:12, Saturn:30}
SIGN_PERIOD = {Ari:15(Mars), Tau:8(Venus), Gem:20(Merc), Can:25(Moon),
               Leo:19(Sun), Vir:20(Merc), Lib:8(Venus), Sco:15(Mars),
               Sgr:12(Jup), Cap:27(★例外), Aqu:30(Sat), Pis:12(Jup)}
Σ = 211 年 = 一圈 L1 总长，亦等于 L2 一圈 211 个月 ≈ 17.6 年
L1: 自 Lot 星座起，每星座 SIGN_PERIOD[sign] 年（Brennan 标准用 360 日/年）
L2: 自当前 L1 星座起，同一组数字改以「月」计；L3 = L2/12（≈2.5 日单位），L4 = L3/12（≈5 小时）
任一层父期结束时，正在运行的子期被「截断」(truncation)，下一父期从自己的星座重启全部层
峰值(Peak): 一律从 **Fortune** 起算（即使从 Spirit 释放），落在其 1/4/7/10 宫者为峰值期；
            10th 最强，1st/7th 次之，4th 最弱 [S26][S23]
解绑(Loosing of the Bond, lysis desmou): 当 L2 在长 L1 期（Leo/Gem/Vir/Can/Cap/Aqu）
            内走满 12 星座一圈，下一子期不回到 L1 起始星座，而**跳到其对宫**续行；L3 同理 [S26]
```
- **源码佐证**〔原文 [S17]〕：`stellium.engines.releasing.ZodiacalReleasingEngine(chart, lot, max_level=4, lifespan=100, method="valens", year_length=360.0, capricorn_years=27, loosing_target="opposite")`；`method="fractal"` 为「无解绑的纯 1/12 递归」，文档明示「**非正典、无传统权威，仅供比较**」。
- **kerykeion 实现**〔原文 [S13][S18]〕：`ZodiacalReleasingFactory` 用 `GENERAL_YEARS` + `TROPICAL_YEAR_DAYS = 365.2422`，`lot="fortune"|"spirit"`，`levels` 1–4，L3/L4 只沿 target-date 路径展开。

**学术上仍有争议 / 史料残缺的部分**（任务点名，逐条并列）〔现代复原·待核 [S16][S15]〕：
1. **单一来源**：ZR **仅存 Valens Book IV 一份古典文本**，故「标准」本质是 20–21 世纪的重建；Schmidt 与 Brennan 本人都强调「部分仍未完全理解」。Riley 英译 Book IV 逐字措辞本次**未取得**（见 §0）。
2. **四种复原配置并存**：**Brennan / Modern Standard**（sect 反转 lots、Spirit 管事业/Fortune 管身体、峰值恒从 Fortune、360 日年、Capricorn 27、解绑对宫跳、父界截断、same-sign Spirit 规则、tropical whole-sign；Solar Fire / Delphic Oracle / 主流计算器采用，Brennan 书 + 播客 ep.192）／**Valens Purist**（仅 Fortune+Spirit、无 Eros、无现代 peak-rank 叠加，严格 Book IV）／**Schmidt / Project Hindsight**（同 Purist 但用「Reciprocal Handing Over」「chrematistikos = busy/speaking」等复原术语；Ellen Black「John Kerry 海啸效应」研究）／**Fractal**（非正典，见上）[S16]。
3. **Capricorn = 27 vs 30**：Valens **给出 27 却不解释**。Saturn 主 Cap 与 Aqu，Aqu 得满 30、Cap 独减 27。流传的「27 = 月亮大年 108/4」经 stellium 考证为**无据的民间词源**（算术巧合，传统中无文本连接）；有据的现代象征关联是 Curtis Manwaring《The Mystery of 27》系于 **27 月宿**，而非 108/4 [S15][S17]。`capricorn_years` 应做参数。
4. **年长 360 vs 365.25 / 365.2422**：**实践中真实未决**——Brennan/Valens 用 360 日「理想年」，kerykeion 用 365.2422，部分从业者偏好 365.25；长程日期会漂移，须作为一等用户选择而非隐藏常数 [S16][S13]。
5. **解绑触发位置**：主流作「L2 走满 12 星座一圈 → 跳 L1 起始星座的**对宫**」；另有表述作「行至 Cancer/Capricorn 时下一期跳对宫」[S69]；`loosing_target` 有 `"opposite"`（Valens 偏好）与 `"trine"`（其某些同时代人）两说 [S17]。解绑类型另有 Manwaring / Delphic Oracle help / Cosmoazul-Riley 三家整理 [S16]。**解绑是「重大转向/章节铰链」，不等于峰值** [S26]。
6. **福点昼夜式在 ZR 领域**：反转争论仍活跃（Wade Caves, 2025），但 ZR 实践中 sect-reversed 近乎通用 [S16]。
7. **峰值语义**：「峰值 = 显达」「解绑 = 重大转折」是**从业者的相关性观察，非确定性保证**；该法显示的是调性与强度，不产出具体事件 [S16]。

### 4.4 其余时间法的定位与相互优先级
| 法 | 机制 | 定位 / 优先级 | 出处 |
|---|---|---|---|
| **Decennials / 十年期** | 行星时段分配（**129 个月**体系），非星座释放 | 长章节；Firmicus《Mathesis》专论 decennials；与 ZR「共享行星周期算术但组织时间的方式不同」，**不可事后改设置强行调和** | [S4][S49] |
| **Circumambulation / distributions through the bounds** | 以约 `1°/年` 推动 hyleg/Asc 过 **bounds**，跨界即换 bound lord | 波斯（Abū Maʿshar、Masha'allah）发展为主/次 distributor 的分层时间法；Paulus 已有导论 | [S29][S4] |
| **Primary Directions 主限法** | 天球旋转的 directional arc；以**赤道上升经度（RA）**而非黄经度计；`1° ≈ 1 年` | Ptolemy 预测的**一般 chronocrators**，层级最高、最长期；**对出生时间极敏感**（须精确到 1 分钟级） | [S40][S49] |
| **Solar Arc Directions** | 把 progressed Sun 的弧等量加到**所有**因子 | 较晚起、与次限推运同类；在长章节内提供更精确激活，与 Decennial/ZR **分别计算后看收敛** | [S49] |
| **Secondary Progression** | `1 日 = 1 年` | 内在发展；现代派常用 | [S49] |
| **Transits 过运** | 实行星与本命盘成相位 | Ptolemy 层级中「强化/修正/定时」；Schmidt 排序：先查**涉及年主星的过运**，次及本命落入 profected 宫之星 | [S40][S38] |
| **Returns（Solar/Lunar/Saturn）** | 星体回到出生精确黄经时刻起盘 | Solar Return  subordinate 于本命盘；与 Profection 同年主星互证 | [S40][S48] |
| **Ingresses / 蚀 / 新月图** | 太阳入宫、日月蚀、朔望起盘 | mundane/年盘层级；kerykeion CLI `sky ingresses` | [S18] |

---

## 5. 本命承诺 + 时间激活 判断链（四轨合参最该吸收的方法论）

**第一层：定「主题」——三重征象，不可化成一个分数**〔推断，据 [S38][S4][S48][S65]〕
1. **宫主星（house ruler / domicile lord）**：问「钱」看 2 宫星座之主，问「婚姻」看 7 宫之主；该星把它所主宫之事**带进自己所落之宫** [S38][S47]。
2. **宫内星（planets in the house）**：落在该宫的行星当年/该主题被强调，但**不取得宫主的职衔** [S38]。
3. **自然征象星（natural significator / karaka 类）**：Venus 主婚姻与关系、Sun 主名望/父/上位者、Moon 主身体危厄、MC 主行动、Fortune 主获取——Valens 的**起点征象表**即此层 [S38][S4]。
→ 三层是**不同解释层**，框架须分列输出；空宫不等于无主题（仍有宫主）；一星常主两宫，须同时报两套职责〔推断，与 02 轨 §3.4/§6 同构〕。

**第二层：判吉凶（行星条件）**〔推断，据 [S27][S46][S47]〕
`sect`（是否在得力阵营）→ `尊贵度`（五级 + detriment/fall）→ `相位/相望`（sign-based 或 degree-based 按参数）→ `Bonification / Maltreatment`（同 sect 吉星扶助 / 异 sect 凶星侵害，reception 定损害上限，cazimi 例外）→ `燃烧/逆行/速度/喜乐宫`。**Brennan 2017 第 12–15 章依次处理时标宫主、宫主、bonification 条件、sect light 三分主** [S11]。判读输出应为「**证据链 + 置信度候选**」，非单一吉凶标量〔推断，沿用 01 轨 §4.1 工程范式〕。

**第三层：预测链（本命承诺 natal promise → 时间主星激活）**〔现代复原 [S48][S38][S65]〕
```
① 建立本命承诺：Asc / 发光体 / 宫主 / sect / 角宫行星；记下「盘里允诺了什么、没允诺什么」
② 定主题与其宫主星，判该宫主的能力（尊贵/宫位/相位/运动/reception）
③ 定当前激活的时间主星：ZR L1/L2、Firdaria 主/子期、Annual Profection 年主星（分层叠加，见 §4.0）
④ 用 Solar Return + Transits + Directions 描述该年如何展开
⑤ 只陈述「多重独立证言共同支持」的结论（repetition increases confidence）
⑥ 时间主星**不能凭空制造本命盘未允诺的事件**；它决定「何时、以何调性」兑现，不决定「有没有」
```
- 术语澄清〔待核〕：「natal promise report」是社交平台对 annual profections 的**流行误称**，古典文献中 promise 与 activation 是两层 [S50]。
- 判词边界：某年 9 宫被激活、宫主 Jupiter 在返照盘角宫且直行、又过运本命 MC → 教育/出版/旅行/法律议题「更可见」，但**不可仅据此断言必迁居外国**；「星盘指示一个被强调的场域，具体形式由生活供给」[S48]。

---

## 6. 与八字大运 / 印占 Vimshottari Dasha 的结构对照

| 维度 | 本轨（Hellenistic/Medieval Time Lords） | 八字大运（01 轨） | 印占 Vimśottarī Daśā（02 轨） |
|---|---|---|---|
| 驱动坐标 | **多套并行**：宫（Profection）、Lot（ZR）、固定行星序列（Firdaria）、天球弧（Directions） | **单一干支历**：月柱顺/逆推 60 甲子，节气交接定起运 | **单一月亮宿**：Janma Nakshatra 宿主起，九星 120 年循环 |
| 起算锚 | 上升星座 / 福点·精神点 / sect（日或夜） | 年干阴阳 × 性别定顺逆、生日↔节 | Moon sidereal 黄经 + ayanāṃśa |
| 主星数 | 7 行星（+ 2 交点、+ 12 星座主） | 10 干 × 12 支（大运干支） | 9 graha（含 Rāhu/Ketu） |
| 分段长度 | **不等长**（ZR 依 lesser years、Firdaria 依固定年数、Profection 恒 1 年/宫） | **等长** 10 年/步 | **不等长**（7/20/6/10/7/18/16/19/17=120） |
| 层次 | **多套不同轨的叠加**（不可相加），每套内部 2–4 层嵌套 | 大运→流年→流月（同一干支轴） | 统一 `Y/120` 比例递归（Mahā→Antar→Pratyantar…） |
| 与本命的关系 | 显式「**natal promise + 激活**」二分，时间主星不创造承诺 | 「命局为体、岁运为用」，太岁/大运触发原局 | 「Yoga 是否成立且有力 + Daśā 兑现」，同构 |
| 参数敏感度 | sect、house_system、lot_formula、year_length、zodiac_frame 全可翻转结论 | `sect(1/2)` 起运、平气/定气、真太阳时 | `sid_mode`、`YEAR_LEN`、`navamsa_rule` |
| 本质差异〔推断〕 | **多元异构时间主星层级**：不同技法回答不同尺度的问题，用「证言重复」而非「加权求和」整合 | **单一时间轴的干支生克**，喜用神裁决 | **单一自洽比例系统**，Σ=120 使各层自动闭合 |

**类比的限度**〔推断〕：三者都可抽象为「本命静态结构 → 时间主星动态激活」，但**本轨是唯一把「多套互不通约的时间法并列叠加」写进方法论的体系**；八字与 Vimśottarī 都倾向于单一时间轴内的递归细分。故四轨合参时，**不可把 ZR L1 当作「大运」、把 Firdaria 子期当作「流年」做一一映射**——那会把层级叠加误降为单层递归。正确做法是各轨输出自己的「时间主星栈 + 证据链」，再在跨轨层比较「是否指向同一主题域」。

---

## 7. 流派分歧表（规则互斥一律并列）

| 维度 | A 系 | B 系 | 对算法/结论的后果 |
|---|---|---|---|
| **方法论** | **Valens 实操派**：系统实证检验、大量命例、九卷《Anthology》、Book IV 多套 time-lord | **Ptolemy 自然哲学派**：斯多亚/亚里士多德重构、拒斥大量传统、是否执业存疑、四卷《Tetrabiblos》 | 目录 [S4] 明言 Ptolemy「绝不代表主流」；框架以 Valens 为基线、Ptolemaic 为参数 |
| **相位** | **sign-based 相望**（星座对星座，五配置，30°/150° 为 aversion） | **degree-based 度数相位 + orb**（中世纪起、现代主流） | 同一盘相位图不同；150° 在 A 不成相位、在 B 可为次要相位 |
| **宫位制** | **Whole Sign**（希腊化原制；Profection/ZR 必需） | **象限制** Porphyry/Alchabitius/Regiomontanus/Placidus（MC 恒为 10 宫 cusp） | 落宫可差 1–2 宫；拦截使年主星跳算；Dykes 指出象限原本只是「动力区」 |
| **福点昼夜公式** | **Valens/Dorotheus/Paulus/Brennan**：日 `Asc+Moon−Sun`、夜 `Asc+Sun−Moon` | **Ptolemy III.10**：一律 `Asc+Moon−Sun`（不反转）；另有**任务给定式**与二者互为昼夜反转 | 夜盘 91.8% 落不同星座 [S66]；ZR 起点、福点宫位、Lord of Fortune 全链翻转 |
| **Firdaria 序列** | 交点在七曜**之后**（Abū Maʿshar / al-Dāmaghānī / Schoener；节点不分 L2） | 交点在**火星之后**（Bonatti / Dykes 推定）；Birchfield 提醒「不能断言 Bonatti 有明确相反规定」 | 夜盘 39–70 岁主星完全不同；日盘不受影响 |
| **ZR 复原** | Brennan/Modern Standard（360 日年、Cap 27、解绑对宫、加 Eros、peak-rank） | Valens Purist（仅 Fortune/Spirit、无 Eros）/ Schmidt 术语系 / Fractal（非正典） | 见 §4.3；年长、Cap 27/30、解绑 target、峰值排序均须参数化 |
| **Terms** | **Egyptian**（Valens、Dorotheus、阿拉伯/拉丁通行） | **Ptolemaic**（《Tetrabiblos》I.21）/ Chaldean（8/7/6/5/4） | 同一度数 bound lord 不同 → 界主、distributions 换主 |
| **Triplicity** | Dorothean 三主（日/夜/参与） | Ptolemy 两主（水象独归 Mars） | 三分主判读与 sect light 取用不同 |
| **黄道** | tropical（春分 0° Aries，Ptolemy I.10） | sidereal / Thrasyllus 白羊 8° 异说 / 波斯-阿拉伯 sidereal 用法待核 | 全盘星座归属平移约 24° |
| **Lilly 传统 vs 现代心理派** | 七政、预测、Regiomontanus、尊贵计分、卜卦、horary 判前考量 | 外行星共主、性格/自我实现、Placidus、太阳星座、去预测化、sect 遗忘 | 20 世纪断层；两套不可混用同一参数集 |

---

## 8. 可计算性清单

**A. 可精确算法化（确定性、可回归测试）**〔源码依据 [S12][S13][S17][S18]〕
| 步骤 | 公式 / 伪代码 |
|---|---|
| 黄道换算 | `λ_sid = (λ_trop − ayanāṃśa(t, sid_mode)) mod 360`；tropical 起点 = 春分 |
| 宫位 / 宫主 | whole-sign：`house_k = sign(Asc + k − 1)`；`ruler = DOMICILE[sign]` |
| 尊贵度 | `dignity(p) = 5·domicile + 4·exaltation + 3·triplicity(sect) + 2·term(table) + 1·face`；exaltation 精确度数查表 [S8] |
| Terms / Decans / Dodecatemoria | 查表；decan = `⌊deg/10⌋` 映射 Chaldean 序；dodecatemorion = `⌊deg/2.5⌋` |
| 相位 | sign-based：`Δsign ∈ {0,2,3,4,6}` → 合/六/刑/拱/冲，`{1,5}` → aversion；degree-based：`|Δλ − θ| ≤ orb` |
| Lots | `Lot = (Asc + A − B) mod 360`，按 `lot_formula_profile` + `sect` 取式；七 Hermetic Lots 依 §3.5 表递归 |
| Combustion / USB / Cazimi | `|λ_p − λ_sun|`：`<16′–17′` cazimi；`<8°30′` combust；`<15°/17°` USB（阈值参数化） |
| **Annual Profection** | `house = (age mod 12) + 1`；`lord = DOMICILE[sign]`；月度自 profected sign 起每宫一月 |
| **Firdaria** | 按 `is_diurnal` 选 `DIURNAL_SEQUENCE / NOCTURNAL_SEQUENCE`，累加年数到 75 后循环；`sub = Y/7` 七等分，从主星起 Chaldean 序；节点期不切 L2 |
| **ZR** | 按 §4.3 伪代码；`GENERAL_YEARS`、`year_length`、`capricorn_years`、`loosing_target`、`levels` 全参数化；父界截断 |
| Primary Directions / Solar Arc / Returns | 儒略日 + 赤道弧 / 太阳弧 / 太阳回归精确黄经求解 |

**B. 参数可算、结论依赖参数**（须持久化，否则不可复现）
`(zodiac_frame, house_system, lot_formula_profile, sect_method, terms_table, triplicity_scheme, firdaria_node_position, year_length_policy, zr_configuration, age_convention)`。任何一项变动都可能翻转福点宫位、年主星、ZR 章节与边界。

**C. 纯判读（不可静默自动化）**
Bonification/Maltreatment 的成立与权重、sect 权重、时间主星之间的优先级裁决、宫主星「能力」、reception 是否足以化解凶相、Yoga/主题是否「成立且有力」、事件语义映射、返照盘与本命盘的证言强弱比较。**框架应输出「带证据与置信度的候选 + 所用参数/策略」，不给单一断语**〔推断，沿用 01/02 轨工程范式〕。

**建议接口**〔推断〕
```
Chart = { points[7], houses{profile, cusps[]}, dignities{table_profile}, lots{profile, values[]},
          aspects{mode, orb_profile}, sect, conditions{combust, retro, bonification…} }
TimeStack = { layers:[{method, lord, sign, house, start, end, level, evidence[], weight?}],
              conflicts:[{methods, divergence, resolution_policy}], profile{...§8B 十元组} }
Judgment  = { topic, house_ruler, occupants, natural_significator,
              promise{present, strength, evidence[]}, activation{layer, testimony_repeat},
              candidates[], confidence }   # 不输出单一吉凶标量
```

---

## 9. 盲区与学术检验

1. **史料残缺是本轨最大盲区**〔现代复原 [S4][S16]〕：Valens《Anthology》「或于 5 世纪被大幅编辑」；其 Book IV 众多 time-lord 系统「后世传统中几无存留」；Rhetorius 仅存晚期拜占庭版本；Dorotheus 仅存经波斯/阿拉伯增补的译本；Nechepso-Petosiris 原本全佚。**ZR 仅一份古典来源**，故「标准」是重建而非原典。Riley Book IV 逐字原文本次未取得（§0）。
2. **复原分歧不可调和**（§4.3、§7）：360/365.25/365.2422 年长、Cap 27/30、解绑 opposite/trine、Firdaria 交点位置、福点三式、四种 ZR 配置——**框架并列保留、参数化、输出所用配置**。
3. **出生时间精度放大**〔推断，据 [S24][S65]〕：上升约 `1°/4 分钟`；福点随 Asc 移动，半小时误差可移约 7°、常跨星座；日出/日落附近数分钟即可**翻转日/夜盘并把福点镜像到对宫**（Obama 例：27°14′ Aries ↔ 8°52′ Sagittarius [S24]）；Primary Directions 对出生时间要求最高（分钟级）；故须记录 `birth_time_precision` 与 `sect_method`（宫位简法 vs 太阳几何高度，含折射口径）。
4. **术语陷阱**〔推断〕：place/house/lot/bound 在不同译本中含义漂移（Dykes 译 `terminus` 为 bound）；「第 21 度」是序数量；「natal promise report」是现代社交平台误称；「Arabic Parts」是传播标签非来源。
5. **学术检验（须诚实写出）**〔二手·学术 [S51][S52][S58]〕：
   - **Shawn Carlson, "A double-blind test of astrology", Nature 318(6045), 419–425 (1985), doi:10.1038/318419a0**。协议由物理学家与占星师**事先共同商定**、占星师由 NCGR 提名并参与拟定待检命题（28 位，欧美）。两部分：① 83 名志愿者在 3 份性格解读中选自己的，仅 **28 人（33.7%）**首选命中；② 116 名被试完成 **CPI**，占星师从 1 真 + 2 假中挑对应本命盘，仅 **40 次（34.5%）**正确 —— 均≈1/3 随机期望。结论原文 *"clearly refutes the astrological hypothesis"*。
   - 后续：Dean & Kelly 逾百认知/行为/身体变量的大规模检验无支持；45 名有 10 年经验占星师对 160 名 EPQ 极端被试的表现**远差于**仅按年龄猜测、也远差于 45 名不用命盘的对照；40 项研究 / 700 占星师 / 1000+ 命盘的 meta-analysis 在去除线索后无显著结果；2011 对「5 分钟内出生时间双胞胎」无可见效应；David Voas 对英格兰威尔士 **2000 万+** 人口普查检验星座与婚姻安排无效应；占星师之间预测一致性约 **0.1**。Gauquelin「Mars effect」被归因于家长自报出生时间的偏差，且在新样本中未复现 [S50]。
   - **边界**〔推断〕：上述结论针对**占星整体（尤其本命占星的核心主张）**，并非专门检验本轨算法的内部自洽性；Ertel 等对实验设计有方法学复议，但针对本命占星核心主张的主结论未被推翻〔待核〕。本框架只沉淀其**可计算结构与文献史实**，**不宣称任何预测效力**。
6. **待核清单（原文未取得）**：Dykes《Book of Astronomy》译者导言 PDF（WebFetch 失败，仅 WebSearch 摘要）[S5]；Riley《Anthology》Book IV pp.~71–82 逐字措辞 [S16]；Ptolemy《Tetrabiblos》Robbins Loeb 与 Valens Mark Riley 英译全文（本次仅经二手引文）；Bonatti《Liber Astronomiae》拉丁/英译全本；al-Biruni《Book of Instruction》§443/§444 原文（经 [S19] 转录）；Birchfield《Firdar》与 Abū Maʿshar《本命年运转论》卷四第 7 章第 24 节原文 [S42][S43]；Encyclopædia Iranica 之外的一手阿拉伯写本；Journal for the History of Astronomy / Culture and Cosmos 相关论文正文（本次仅得书目与转述）；Perso-Arabic sidereal 用法；helical rising/setting 的古典阈值；Joys 的一手逐条出处；Thrasyllus「白羊 8°」的写本依据。**以上均未进入 §8 的硬算法。**

---

## 10. 来源清单（带 URL · 分级 · 可信度）

### A. 一手 / 准一手（译本计划、译者导言、权威词条、机构书目、源码）
| # | 来源 | URL | 可信度 / 取得状态 |
|---|---|---|---|
| [S1] | Project Hindsight, *The Astrological Record of the Early Sages (TARES)* 译本计划（四核心典籍、30 卷、Schmidt 注） | http://projecthindsight.com/products/translations.html | **一手**·WebFetch 全文取得 |
| [S2] | Project Hindsight, *Vettius Valens: The Anthology Book I / II* 目录（Dodekatemorion、Whole-Sign Houses、Predictive Periods、Planetary Periods、Ruler of the Year） | http://projecthindsight.com/archives/hellenistic%20contents/valens.html | **一手**·目录（WebFetch/检索摘要） |
| [S3] | Project Hindsight, *The Early History of Project Hindsight*（1992 UAC / 1993 立项、ARHAT 分合、Phaser Foundation） | http://www.projecthindsight.com/archives/history.html | **一手** |
| [S4] | Project Hindsight, *Catalogue of Hellenistic Astrologers and Their Writings*（谱系四期、Ptolemy/Valens 对照、Thrasyllus 白羊 8°、Hermeias、Olympiodorus、Rhetorius） | http://projecthindsight.net/catalogue-of-astrologers | **一手**·WebFetch 全文取得 |
| [S5] | B. Dykes, *Translator's Introduction to: The Book of Astronomy by Guido Bonatti*（whole-sign 原制 / dynamical houses / 宫位演变）PDF | https://ia601501.us.archive.org/22/items/liber-astronomiae-guido-bonatti/Translator%27s%20introduction%3A%20The%20Book%20of%20Astronomy%2C%20by%20Guido%20Bonatti.pdf | **一手·译者导言**；**WebFetch `fetch failed`，原文未取得，待核**（据 WebSearch 页面正文摘要） |
| [S6] | Skyscript（D. Houlding）, *Combust / Combustion*（Lilly CA p.113/p.300、8°30′、17°、16′、古 15°） | https://skyscript.co.uk/glossary/combust | **一手·权威词条**（用户点名） |
| [S7] | Skyscript, *Under the Beams* | https://skyscript.co.uk/glossary/under-the-beams/ | **一手·权威词条** |
| [S8] | Skyscript, *Exaltation (and Fall)*（七个精确度数、序数解释、fall 对宫同度） | https://www.skyscript.co.uk/glossary/exaltation/ | **一手·权威词条** |
| [S9] | *Encyclopædia Iranica*, "ABŪ MAʿŠAR"（787–886、Balkh→Baghdad、与 al-Kindī 论争、《Great Introduction》、哈兰萨比教） | https://www.iranicaonline.org/articles/abu-masar-jafar-b/ | **二手·学术权威** |
| [S10] | *Encyclopædia Britannica*, "astrology"（Enūma Anu Enlil、阿契美尼德西传、Nechepso-Petosiris 2 世纪 BCE 希腊文残篇、Hephaistio/John Lydus） | https://www.britannica.com/eb/article-35966/astrology | **二手·学术权威** |
| [S11] | Pratt Institute 馆藏目录：C. Brennan, *Hellenistic Astrology: The Study of Fate and Fortune*, Amor Fati, 2017（ISBN 9780998588902、OCLC 981255828、**完整 18 章目录**） | https://cat.pratt.edu/record=b1845638*eng | **一手·书目** |
| [S12] | `g-battaglia/kerykeion` `skills/kerykeion/references/traditional.md`（Profection/Firdaria/ZR 工厂签名、365.25、节点不切 L2、`age35→house12→Leo→Sun`） | https://github.com/g-battaglia/kerykeion/blob/b81527d6/skills/kerykeion/references/traditional.md?plain=1 | **一手·源码文档** |
| [S13] | DeepWiki, *Traditional and Hellenistic Techniques*（kerykeion 源码映射：`(age mod 12)+1`、`GENERAL_YEARS`、`TROPICAL_YEAR_DAYS=365.2422`） | https://deepwiki.com/g-battaglia/kerykeion/7.3-themes-and-customization | **准一手·源码索引** |
| [S14] | `kerykeion` v6.0.0 release notes（2026-09-14、profections/firdaria/ZR/primary directions/solar arc/receptions 清单） | https://github.com/g-battaglia/kerykeion/blob/main/release_notes/v6.0.0.md | **一手·源码** |
| [S15] | `katelouie/stellium`, *The Hellenistic/Classical "Planetary Years" Tables*（ZR 12 星座年数、Cap=27 无解释、Manwaring 27 宿、greater years 各家异值） | https://github.com/katelouie/stellium/blob/main/docs/methodology/research/planetary-years.md | **准一手·复原研究文档** |
| [S16] | `stellium` docs, *Zodiacal Releasing: Sources, Reconstruction, and Contested Points*（四种配置、360/365.25、Cap 27/30、Riley PDF 未取得声明） | https://stellium.readthedocs.io/en/latest/methodology/research/zodiacal-releasing.html | **现代复原·带自述局限**（本轨最关键争议来源） |
| [S17] | `stellium` 源码 `engines/releasing.py` docstring（`ZodiacalReleasingEngine` 全参数、`loosing_target="opposite"|"trine"`、`method="fractal"` 非正典） | https://stellium.readthedocs.io/en/latest/_modules/stellium/engines/releasing.html | **一手·源码** |
| [S18] | PyPI `kerykeion 6.0.0a92` 与各 CLI 文档（工厂 API、23 宫位制、48 ayanāṃśas、ingresses） | https://pypi.org/project/kerykeion/6.0.0a92 ；https://kerykeion.net/python-library/docs/v6/cli | **一手·包文档** |
| [S19] | Renaissance Astrology, *Exaltation Degrees of the Planets*（**al-Biruni §443 阿拉伯 / §444 印度**、al-Qabīsī、《Treasure of Alexander》、序数/基数陷阱） | https://www.renaissanceastrology.com/exaltationdegrees.html | **准一手·古籍转录** |
| [S20] | Astrodienst Astrowiki, "Exaltation"（希腊化度数表、Rhetorius、转录自 Chris Brennan's Astrology Dictionary） | https://www.astro.com/wiki/astrowiki-en/index.php?diff=cur&oldid=6418 | 准一手·词典转录 |
| [S21] | Astrodienst Astrowiki, "Dorotheus of Sidon"（Pingree 25–75 CE、五卷内容、波斯/阿拉伯/梵语增补、Pingree 1976 Teubner） | https://lizgreene.com/wiki/astrowiki-en/index.php?oldid=15605&title=Dorotheus_of_Sidon | 准一手·书目 |
| [S22] | Kerykeion 官方文档, *Planetary Joys*（七喜乐宫、sect 上下半球对称、宫义推导） | https://kerykeion.net/content/learn-astrology/traditional-planetary-joys | **准一手·复原文档** |
| [S23] | TropicalAstro, *Zodiacal Releasing Calculator*（Fortune/Spirit 昼夜公式表、lesser years、L1–L4、360 日年、解绑、峰值从 Fortune） | https://tropicalastro.com/zodiacal-releasing-calculator | 现代复原·技术文档（待核） |
| [S24] | TropicalAstro, *Part of Fortune Calculator*（Ptolemy III.10 不反转 / Valens 反转、Robbins "lunar horoscope"、Obama 例、精度放大） | https://tropicalastro.com/part-of-fortune-calculator | 现代复原·技术文档（待核） |
| [S25] | TropicalAstro, *Firdaria Calculator*（日/夜序列、节点两传统、Abū Maʿshar 引 al-Andarzaghar、al-Qabīsī→Bonatti、365.2422） | https://tropicalastro.com/firdaria-calculator | 现代复原·技术文档（待核） |

### B. 二手·学术 / 同行评议
| # | 来源 | URL / 出处 | 可信度 |
|---|---|---|---|
| [S51] | S. Carlson, "A double-blind test of astrology", *Nature* **318**, 419–425 (1985) | https://doi.org/10.1038/318419a0 | **二手·学术（同行评议）**·DOI/书目确定，结论为学界共识 |
| [S52] | 龙源期刊网学术频道《星座人格与背后的心理机制》（Carlson 两部分 83 人/116 人、33.7%/34.5%、Nature 318 419–425 中译） | http://xueshu.qikan.com.cn/preview/1/99/4076993 | 二手·学术（中文期刊平台） |
| [S53] | iHorary, *The 2,000-Year History of Horary Astrology*（Masha'allah/Sahl/Abū Maʿshar/al-Kindī → Toledo → Bonatti → Lilly 1647 三卷） | https://ihorary.com/blog/history-of-horary-astrology | 二手·综述（待核） |
| [S54] | *The Astrology Book: The Encyclopedia of Heavenly Influences* PDF（Abū Maʿshar 787–886 著作表、《Great Introduction》命定论、Bonatti《Liber Astronomia》c.1282、Wedel/Thorndike） | http://ndl.ethernet.edu.et/bitstream/123456789/38614/1/16.pdf.pdf | 二手·学术百科 |
| [S55] | Le Grand Grimoire, *Astrology & Zodiac: The Complete Guide*（Pico 1494、Ficino、Lilly 1666 大火、Alan Leo 1860–1917 / Modern Astrology 1890） | https://legrandgrimoire.com/guides/astrology-zodiac/astrology-zodiac-the-complete-guide | 二手·综述（待核） |
| [S56] | Ripon Bookstore 书目 / Astrology News Service 书评（Brennan 2017 页数、Kepler College、前 NCGR 研究主任、1990s 前译本稀缺） | https://riponbookstore.com/products/hellenistic-astrology-the-study-of-fate-and-fortune-9780998588902 ；http://astrologynewsservice.com/book-reviews/book-review-hellenistic-astrology-the-study-of-fate-and-fortune-3/ | 二手·书目/书评 |
| [S57] | Fate Script, *Chris Brennan: The Voice of the Hellenistic Revival*（2012 播客、师从 Schmidt、sect/profection/ZR/joys 复原清单） | https://fatescript.com/chris-brennan-the-voice-of-the-hellenistic-revival | 二手·传记（待核） |
| [S58] | Wikipedia / 镜像 "Psychological astrology"、"Astrology and science"（Carlson、Dean & Kelly、meta-analysis、time twins、Voas 2000 万+、确认偏误） | https://fr.wikiredia.com/wiki/Psychological_astrology ；https://www.wikiwand.com/en/articles/Astrology_and_science | **交叉校验（不作唯一权威）** |
| [S59] | *Sidereal vs Tropical* / *Tropical vs Sidereal* 技术综述（Ptolemy I.10 季节论证、Hipparchus 约 130 BCE 岁差、2026 差 24°07′、MUL.APIN） | https://www.siderealchart.com/guide/sidereal-vs-tropical-astrology ；https://satyori.com/astrology/articles/tropical-vs-sidereal-zodiac | 二手·技术综述（待核） |
| [S60] | Tarot Academy, *Hellenistic astrology*（三大遗产、Rochberg 410 BCE 命盘无 Asc 无 houses、Hadriani genitura / Stephan Heilen、octotopos） | https://tarot.ac/astrology/hellenistic | 二手·综述（待核） |
| [S61] | Astro-Obser, *A Brief History of Hellenistic Astrology*（时间线：Enuma、410 BCE、Balbillus 43/72 BCE、149–150 Yavaneśvara、222–267 萨珊译 Dorotheus/Valens） | https://astro-obser.com/en/astrology-history/ | 二手·时间线（待核） |

### C. 现代复原 / 技术文档（统一降级为〔注·待核〕，不作唯一权威）
| # | 来源 | URL |
|---|---|---|
| [S26] | AstroCodex, *Zodiacal Releasing (Valens)*（lesser years、211 月、峰值 1/4/7/10、解绑机制、Cap 27/Aqu 30） | https://astrocodex.ai/technique/eso-w-zodiacal-releasing |
| [S27] | Astrolium, *What is Hellenistic astrology*（sect 分组与 Mercury、Alan Leo 转向、外行星、1993 复原、Brennan/George/Dykes） | https://astrolium.com/guides/hellenistic-astrology |
| [S28] | Augurine, *From seven to five hundred: the 2,000 year transmission of the Arabic Lots*（选择性复原、Paulus、七 Hermetic Lots、ZR 依赖 Lots） | https://www.augurine.com/blog/insights/transmission-history-arabic-lots |
| [S29] | Augurine, *Arabic Parts in Astrology* / *Egyptian Bounds*（七 Lots 公式表、五级计分、bounds 与 distributions、Valens I.3） | https://www.augurine.com/learn/arabic-parts ；https://www.augurine.com/glossary/bounds |
| [S30] | Hoshidou 文档, *Arabic Parts*（**七 Hermetic Lots 完整昼夜公式 + Part of Marriage**、Valens 对 Eros/Necessity 异式） | https://hoshidou.com/en/docs/features/arabic-parts |
| [S31] | The Great Almanac, *Hermetic Lots* / *Term* / *Exaltation*（Paulus 378 七 Lots 定义、Egyptian/Ptolemaic/Chaldean terms、计分源流） | https://www.thegreatalmanac.com/dictionary/hermetic-lots ；https://www.thegreatalmanac.com/dictionary/term ；https://www.thegreatalmanac.com/dictionary/exaltation |
| [S32] | Planetary Center, *Planetary Dignities*（Egyptian/Ptolemaic/Chaldean terms 数值、36 decan 全表、face 计分） | https://planetary.center/la/learn/dignities-degrees |
| [S33] | Satyori, *House System*（Porphyry/Alcabitius/Regiomontanus/Placidus/Koch 史、whole-sign 回潮） | https://satyori.com/glossary/house-system |
| [S34] | Astrolium, *23 astrology house systems*；Stellium docs, *03 · Houses*（四家族分类、Placidus 因 Raphael 表而默认、高纬失效） | https://astrolium.com/features/house-systems ；https://stellium.readthedocs.io/en/latest/astrology/guide/03_houses.html |
| [S35] | Astrology Emporium, *Annual Profections*（**Paulus 月度小限原文**、Firmicus 异法、Schmidt PNA/topical analysis、Valens 主题起点征象表、transits 排序） | https://astrologyemporium.com/courses/hellenistic-astrology/lessons/annual-profections/ |
| [S36] | MyNitya, *Profection Year*（`(age mod 12)+1`、**Valens IV.11「Operative Year and Method of Fractions」/ Riley 译、35 岁余数 11 的 off-by-one**） | https://mynitya.com/blog/profection-year-annual-profections-guide |
| [S37] | AstroAk, *Annual Profections and the Lord of the Year*（whole-sign 必需、七政理由、月长约 28/30.4 天分歧、年主星本命条件优先） | https://www.astroak.com/en/blog/annual-profections-lord-of-the-year |
| [S38] | WikiZero/Wikipedia "Profection"（`intihāʾ/muntahā`、`sālkhudā`、`chronokrator`、Bezza/Gansten 词源、**Ptolemy 末章预测层级**、Omar Tiberiades、Valens *paradosis*） | https://www.wikizero.org/wiki/en/Profection |
| [S39] | AstroStarCheck, *Firdaria*（日/夜全序列、**Bonatti/Dykes 交点在火星后**、Chaldean 七等分子期、 Birchfield） | https://astrostarcheck.com/en/firdaria |
| [S40] | Astrology API, *Persian Time-Lord API*（75 年、节点不分 L2、365.2422、Abū Maʿshar/Bonatti/Robson 书目） | https://astrology-api.io/p/firdaria |
| [S41] | Classically Classical Astronomy, *The classical aspects*（sign-based 五配置、*marturia*、aversion、Ptolemy 和谐比例、Tetrabiblos I.16） | https://get.classicalastronomyastrology.com/doctrine/classical-aspects |
| [S42] | Pontopia, *Whole Sign Aspects vs Degree*；Traditional Astrology, *Bonification and Maltreatment*、*Planetary Dignities Explained*（150° aversion、reception、cazimi、domicile/detriment/triplicity 全表） | https://pontopia.com/?p=1622/ ；https://traditional-astrology.com/bonification-maltreatment-astrology.html ；https://traditional-astrology.com/blog/planetary-dignities-explained.html |
| [S43] | MysticBirthChart, *Abu Ma'shar: Astrology, History, and the Great Cycles*（**natal promise → 时间主星 → 返照/过运判断链、重复证言增信、尺度层级**） | https://mysticbirthchart.com/blog/abu-mashar-great-cycles-astrology |
| [S44] | YourHearth, *Decennials in Astrology*（129 个月、**Decennial→子期→Profection→Transits/Directions 层级**、与 ZR/Primary/Solar Arc 分别计算看收敛） | https://yourhearth.org/?p=2104 |
| [S45] | Toolz / Astrovision / DailyDestiny, *Part of Fortune* 算法说明（`2×(Moon−Sun)`、sect 太阳高度判定、折射、12 万样本 91.8%）、AstroAPI `Zodiacal Releasing` 参数 schema | https://toolz.dev/blog/part-of-fortune-calculator-guide ；https://astrovision.ai/astrovision/the-part-of-fortune-a-guide-to-meaning-in-your-chart/ ；https://docs.astroapi.cloud/api/operations/postApiCalcZodiacalReleasing.html |
| [S46] | aizhanxing wiki《法达》/《希腊化占星》（Steven Birchfield《Firdar》引 Abū Maʿshar 卷四第 7 章第 24 节、Joys 表）；**中文工具站，仅作线索，待核** | http://www.aizhanxing.com/wiki/western/firdaria.html ；http://www.aizhanxing.com/wiki/western/hellenistic.html |

### C2. 编号对照补充表（正文引用编号 → 文献）

> 说明：下表补齐正文用到、但未列入 A/B/C 主表的编号；凡标「同 [Sxx]」者为**同一文献的重复引用**，不重复计入独立来源数。编号不连续系沿用 01/03 轨既有体例。

| # | 来源 | URL | 可信度 / 备注 |
|---|---|---|---|
| [S47] | Traditional Astrology, *Planetary Dignities Explained*（domicile / detriment / triplicity 全表、sect 吉凶表现、五级计分） | https://traditional-astrology.com/blog/planetary-dignities-explained.html | 现代复原·注·待核（与 [S42] 同站） |
| [S48] | MysticBirthChart, *Abu Ma'shar: Astrology, History, and the Great Cycles*（判断链、重复证言增信、尺度层级） | https://mysticbirthchart.com/blog/abu-mashar-great-cycles-astrology | 现代复原·注·待核（**同 [S43]**） |
| [S49] | YourHearth, *Decennials in Astrology*（129 个月、Decennial→子期→Profection→Transits 层级） | https://yourhearth.org/?p=2104 | 现代复原·注·待核（**同 [S44]**） |
| [S50] | Dreams Astrology, *Natal Promise Reports & Annual Profections*（「natal promise report」术语流变，仅作交叉） | https://www.dreamsastrology.com/Article/astrology/horoscopes/5509.html | 交叉·待核（**不作算法依据**） |
| [S62] | SiderealChart / Satyori「Tropical vs Sidereal」（Ptolemy I.10 季节论证、Hipparchus 岁差、24°07′、节气起算） | https://www.siderealchart.com/guide/sidereal-vs-tropical-astrology ；https://satyori.com/astrology/articles/tropical-vs-sidereal-zodiac | 二手·技术综述·待核（**同 [S59]**） |
| [S63] | Kerykeion, *Planetary Joys: Planets in Their Preferred Houses*（七喜乐宫、宫义由喜乐推导） | https://kerykeion.net/content/learn-astrology/traditional-joys-introduction | 准一手·复原文档（**同 [S22] 同站**） |
| [S64] | AstroCodex, *Part of Fortune*（Fortune/Spirit 关于 Asc 镜像等距、自福点第 11 宫 = place of acquisition、Ptolemy III.10 / Lilly 古典源） | https://astrocodex.ai/technique/money-w-part-fortune | 现代复原·注·待核 |
| [S65] | Toolz.dev, *Part of Fortune Calculator Guide*（太阳几何高度定 sect、折射口径、`2×(Moon−Sun)`）；AstroClock, *The Sovereign Soul*（Almuten Figuris 5 点计分）；PlutonicDesire, *Profections*（逆行年主星延迟兑现） | https://toolz.dev/blog/part-of-fortune-calculator-guide ；https://astroclock.ch/calculating-the-master.html | 现代复原·注·待核（部分与 [S45] 重叠） |
| [S66] | Astrovision, *The Part of Fortune*（12 万份样本：夜盘两式 91.8% 落不同星座、全样本 45.8%、平均差约 91°） | https://astrovision.ai/astrovision/the-part-of-fortune-a-guide-to-meaning-in-your-chart/ | 现代复原·注·待核（**同 [S45] 内 URL**） |
| [S67] | DailyDestiny, *Part of Fortune*（sect 判定、al-Biruni lots 目录、Hermetic lots 派生） | https://dailydestiny.app/blog/part-of-fortune-astrology | 现代复原·注·待核（**同 [S45] 内 URL**） |
| [S68] | Pontopia, *What Are Whole Sign Aspects Versus Degree?*（sign-based / degree-based 演变、150° quincunx 现代次要相位） | https://pontopia.com/?p=1622/ | 现代复原·注·待核（**同 [S42] 内 URL**） |
| [S69] | AstroAPI, `POST /api/calc/zodiacal-releasing` 参数 schema（解绑「行至 Cancer/Capricorn」、peakFrom / peakSigns / levels / detailWindow） | https://docs.astroapi.cloud/api/operations/postApiCalcZodiacalReleasing.html | 现代复原·API 文档（**同 [S45] 内 URL**） |
| [S70] | AstroMonix, *Credits, Sources & Historical Lineage*（Neugebauer & Sachs「The 'Dodekatemoria' in Babylonian Astrology」AfO 16, 1952–53；Manilius《Astronomica》II.693–748；Jones & Steele, ISAW Papers 1「The Terms」；Neugebauer《The Egyptian "Decans"》1955；Lilly《Christian Astrology》Bk I ch.21「Of Antiscions」；Gundel《Dekane und Dekansterbilder》1936；Pingree 编《Picatrix》1986） | https://astromonix.xyz/components/credits.html | 现代复原·文献目录（准二手·学术书目，待核） |

### D. 交叉校验（不作唯一权威）
Wikipedia 及镜像（[S38][S58]）、Wikiwand/Wikiredia、astro.com Astrowiki [S20][S21]、Britannica [S10]。

### E. 已排除（记录以备审计，不作引用）
知乎、微信公众号、百度百科/百度知道、Grokipedia 及 `grokipedia.opelly.me` 等 **AI 生成百科**、SEO 星座/算命站（xinglai.com、yi958.com、sectastrology.com、pontopia 营销页、horoscopelogic、plutonicdesire、dreamsastrology、各类 matching/compatibility 页）、商业占星博客中的量化权重表与断语。这些站点出现的信息一律降级为 §9「待核」，**未进入 §8 硬算法**。

---

*本文只做文献、义理与可计算性调研，不含任何命运断言。占星属传统文化与思想史对象，非经现代科学验证的预测模型；Carlson (1985) 及后续大规模检验对其本命预测主张给出否定结论（§9）。本框架仅沉淀其可计算结构，并显式区分「古典原文 / 现代复原 / 本调研推断」三层。*
