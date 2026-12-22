# 四轨命理运算与合参框架（Fourfold Mingli Framework）

一套把**中国子平八字、印度吠陀占星（Jyotish）、日本占术、西方古典占星**四条传统命理线索分别计算、再按固定协议并置讨论的开源方法库与可复算引擎。

**Fourfold Mingli Framework** — a reproducible, privacy-friendly Python engine and protocol for Chinese BaZi, Indian Jyotish, Japanese divination (Kyusei / Sukuyo / Rokuyo), and Western classical astrology.

> **一句话**：把四套互不兼容的传统体系拆成四条独立、可复算、可审计的轨道，而不是混成一个“玄学黑箱”。

> **重要声明**：本项目是文化与解释框架，不是科学预测工具。四套体系在学理上互不兼容，本框架只做独立运算、并列呈现与分歧标注，不承诺预测准确率，不构成医疗、法律、财务或重大人生决策建议。现有学术对照研究未支持占星具备超随机预测力。

## 项目特点

- **四轨独立运算**：八字、印占、日本占术、西方古典占星各自按自己的规则计算，不融合成一套「万能体系」。
- **可复算引擎**：`scripts/fourfold_engine.py`（v2.2.0）输出结构化 JSON / 文本，只含可复算量，不含吉凶判语；支持四柱、节气、十神、大运、Dasha、D9/D10、九星、Profection、Firdaria、行运相位等。
- **零强制依赖**：Python 部分只用标准库（不需 `pip install`）；可选 Node 小桥用于更高精度星历与真实农历。
- **隐私友好**：不联网调用排盘服务，不上传出生资料；仓库只含合成示例 `profiles/example-profile.yaml`。
- **可审计、可自检**：脚本均为明文 UTF-8；内置 `scripts/selftest.py` 63 项断言。
- **跨平台**：不写死盘符、用户名或 Node 版本；Windows / macOS / Linux 均可运行。

## 四轨与合参说明

| 轨道 | 核心内容 | 主要文档 |
|---|---|---|
| 一、八字 | 四柱干支、节气（定气）、真太阳时、十神、藏干加权、大运/流年/流月/流日 | `references/core/01-八字轨.md` |
| 二、印占（Jyotish） | 恒星黄道（Lahiri 参考锚点）、整宫制、27 宿与 pada、Vimshottari Dasha 三层、D9/D10、Kāraka、Ashtakoot | `references/core/02-印占轨.md` |
| 三、日本占术 | 九星気学（年盘/流月）、宿曜道 27 宿（历日表）/六曜、六星占术（仅结构说明，不计算） | `references/core/03-日本轨.md` |
| 四、西方古典占星 | Tropical、Whole Sign、七政、sect、Essential Dignity、Profection、Firdaria、行运相位 | `references/core/04-西占轨.md` |
| 合参协议 | Step 0–7：锁参、独立运算、交汇判定、伪交汇排除、分歧并列、置信度、可验清单、改口 | `references/core/05-合参协议.md` |

默认输出风格采用 `references/core/10-Gemini风格档.md`（四轨对照表 + 四轨分节 + 印占加厚 + 一句钉死 + 反问核对）；短答可用 `09-表达档位.md`，完整档 B 用 `06-输出规范.md`。合参的「交汇」只是结构并列，不是投票，也不是概率相乘。

## v2.2.0 修复摘要（2026-12-22）

- **统一时区**：四柱、真太阳时经度基准、节气参考、大运/大限日期、目标日 `--date` 与 `target_local_date` 全链按 profile 的 `tz_offset_hours` 计算；已用纽约 UTC−5 合成盘回归。
- **日本轨**：九星暦年按立春（太阳视黄经 315°）时刻分界；流月九星按节气月计算（B 级周期基准）；27 宿改为旧历月日查表，支持 `modern_27`（默认，现代表正月室、无牛）与 `wangsu_27`（原典十二望宿法、无牛）；缺真实农历时明确标 `computable=false`，不再用月亮黄经/占位日期冒充。
- **西占轨**：福点三式互斥（默认 `task_given`，另有 `valens`、`ptolemy`），未知公式直接报错；Firdaria 补夜生 A/B 序列与节点期不切 L2；示例 profile 的锁名与实现一致。
- **印占轨**：J2000 统一为 `23.85320°`；纯 Python 输出显式标 `LAHIRI_LINEAR_APPROX`（B 级，非 true Lahiri）；Manglik 28 岁豁免生效。
- **工程与文档**：清理被新版覆盖的旧 `compute`/`main`/`synergy_report`/`moon_lon`/`transit`/`bazi_flowing` 等重复定义；补齐 `locks_hash`；自检从 22 项扩到 63 项；同步 README/FIDELITY/core 02–04。

## 目录结构

```text
fourfold-mingli/
├── README.md
├── LICENSE                       # MIT（可自行更换）
├── THIRD_PARTY_NOTICES.md        # 可选第三方依赖与引用说明
├── SKILL.md                      # 作为 Agent Skill 使用的入口说明
├── FIDELITY.md                   # 质量、自检与边界说明
├── PROJECT_MEMORY.md             # AI 助手交接记忆：状态、验证、边界与更新流程
├── .gitignore
├── .gitattributes
├── references/
│   ├── core/
│   │   ├── 00-框架总览.md
│   │   ├── 01-八字轨.md
│   │   ├── 02-印占轨.md
│   │   ├── 03-日本轨.md
│   │   ├── 04-西占轨.md
│   │   ├── 05-合参协议.md
│   │   ├── 06-输出规范.md
│   │   ├── 07-纠错台账.md        # 空白模板
│   │   ├── 08-历史结论档案.md    # 空白模板
│   │   ├── 09-表达档位.md
│   │   ├── 10-Gemini风格档.md
│   │   └── 11-taibu排盘后端.md
│   └── research/
│       ├── 01-bazi.md
│       ├── 02-jyotish.md
│       ├── 03-japanese.md
│       ├── 04-hellenistic.md
│       ├── 05-synthesis.md
│       └── 06-computation.md
├── profiles/
│   ├── README.md
│   └── example-profile.yaml      # 合成示例，不对应真实个人
└── scripts/
    ├── fourfold_engine.py
    ├── selftest.py
    ├── taibu_ephem.cjs           # 可选 Node 星历小桥
    ├── package.json
    └── requirements.txt
```

## 安装

### 1. Python（必需）

需要 Python 3.9+（开发与测试环境为 Python 3.13）。**不需要安装任何第三方 Python 包**。

```bash
python --version
python scripts/fourfold_engine.py --selftest
```

预期最后一行输出 `ALL PASS`（63 项断言全部通过）。

### 2. Node（可选，推荐）

安装后 `auto` 后端会优先使用 `astronomy-engine` 与 `lunar-javascript` 获取更高精度七政黄经与真实农历（用于六曜与 27 宿查表）。

```bash
cd scripts
npm install
cd ..
```

未安装 Node 或依赖时，引擎会自动回退到纯 Python 近似星历（`meeus_high` / `standish`）；**六曜与 27 宿因缺真实农历，输出 `rokuyo=null` / `nakshatra_27.computable=false` 并说明原因**，不再用占位月日或 `mod6` 冒充。

## 快速开始

### 1. 准备自己的档案

```bash
cp profiles/example-profile.yaml profiles/my-profile.local.yaml
```

编辑 `profiles/my-profile.local.yaml`，填写出生时间、时区、经纬度等。`profiles/*.local.yaml` 已被 `.gitignore` 忽略，请勿提交真实个人资料。字段说明见 `profiles/README.md`。

### 2. 运行引擎

```bash
# 用合成示例直接体验
python scripts/fourfold_engine.py --date 2026-12-22 --format text

# 指定自己的档案
python scripts/fourfold_engine.py --profile profiles/my-profile.local.yaml --date 2026-12-22 --format text

# 输出 JSON
python scripts/fourfold_engine.py --profile profiles/my-profile.local.yaml --date 2026-12-22 --format json

# 双人合盘（附加 synergy 字段）
python scripts/fourfold_engine.py --profile profiles/my-profile.local.yaml --partner-profile profiles/other.local.yaml --date 2026-12-22 --format json

# 另存结果为 JSON（目标已存在时拒绝覆盖）
python scripts/fourfold_engine.py --profile profiles/my-profile.local.yaml --date 2026-12-22 --format json --out result.json
```

常用参数：

| 参数 | 说明 |
|---|---|
| `--profile PATH` | JSON/YAML 档案；缺省读取 `profiles/example-profile.yaml` |
| `--date YYYY-MM-DD` | 目标日期（按 profile 时区的当地正午解析）；缺省为出生日 |
| `--question TEXT` | 本次问题备注（写入输出便于回溯） |
| `--format text\|json` | 输出格式，默认 `text` |
| `--out PATH` | 将 JSON 另存到新文件；若文件已存在会拒绝覆盖 |
| `--backend auto\|taibu\|meeus_high\|standish\|swisseph` | 覆盖档案中的星历后端；默认 `auto` |
| `--partner-profile PATH` | 对方 profile；输出 `synergy` 双人合盘字段 |
| `--selftest` | 运行内置自检 |

### 3. 作为 Agent Skill 使用

把整个目录复制到你的 Agent Skill 目录（或直接让 Agent 读取本目录），入口文件为 `SKILL.md`。框架默认使用 `references/core/10-Gemini风格档.md` 的输出结构；所有结论都应保留「结构 + 时间窗 + 分歧 + 边界」四要素。

### 4. 给 AI 助手的交接记忆

仓库根目录的 `PROJECT_MEMORY.md` 记录了当前版本状态、最小验证命令、已知边界与公开更新流程；新会话或新 Agent 接手时建议先读它，再读 `SKILL.md`。

## 输出说明

- `text` 模式输出四轨可复算摘要、行运相位数与跨轨信号标签。
- `json` 模式包含：`profile_id`、`target_local_date`、`tz_offset_hours`、`locks_hash`、`backend`、`backend_used`、`precision_grade`、`astronomy`、`track_1_bazi`、`track_2_jyotish`、`track_3_japanese`、`track_4_western`、`transits_at_target`、`synthesis_signals` 等。
- `synthesis_signals` 只作内部结构标签（交汇/分歧/伪交汇），不是概率或投票；**不可把计数当准确率**。

## 精度、限制与免责声明

- **近似星历范围**：纯 Python 后端适用 1800–2050 年，2050 年后的近似行星位置不输出；需要更长期或更高精度时请安装 `pyswisseph` 或接入现代 DE 星历。
- **印占 ayanamsa 为线性近似**：默认 `23.85320°` 是本框架锁定的参考值，引擎用线性岁差近似计算，输出显式标 `LAHIRI_LINEAR_APPROX`（B 级），**不等同于 Swiss Ephemeris 的 true Lahiri**；需要更高精度请使用 `swisseph` 后端并核对输出中的精度字段。
- **时区**：四柱、真太阳时、节气参考、目标日与 `--date` 均按 profile 的 `tz_offset_hours` 计算；真太阳时经度基准为 `tz_offset_hours × 15°`。已覆盖东八区与 UTC−5 合成回归，其他时区/夏令时请核对 `tz_offset_hours` 是否含 DST。
- **日本轨**：九星暦年按立春时刻分界；流月九星为固定周期基准（B 级，流派分歧大，只作旁注）；27 宿按旧历月日查表（默认 `modern_27`；可选 `wangsu_27`）；缺真实农历时标记为不可算，不用月亮黄经或占位月日替代。原典「大唐月建図（正月虚、含牛宿）」30 日原表尚未内置，锁到该表会返回 `computable=false`。
- **西占**：福点三式必须锁一种（默认 `task_given`；可选 `valens`、`ptolemy`；未知公式报错）；Firdaria 支持日生与夜生 A/B 序列，节点期不切 L2。sect 折射/视半径、本命 sign-based 相望等细节仍标〔待核〕。
- **流派分歧**：不同流派在真太阳时、换日、用神、ayanāṃśa 变体、D9 起点、九星岁首、福点公式等问题上并不统一。本框架用「参数锁」固定一种口径并在输出中保留〔待核〕标注，不把流派选择伪装成唯一真理。
- **六星占术**：属于专有/未公开体系，仅作结构说明，不提供数值计算。
- **不是预测工具**：输出的是文化解释结构与时间窗，不是事件剧本；不承诺准确率，也不替代医疗、法律、财务等专业意见。
- 示例数据均为合成（`example-profile.yaml` 对应 1990-01-01 12:00 CST 北京），所有锚定示例仅用于演示格式。

## 隐私提醒

- 仓库不包含真实姓名、真实生辰、联系方式、历史结论或本机绝对路径。
- 请勿把真实的 `my-profile.local.yaml`、个人纠错台账、历史结论档案提交到公开仓库；`.gitignore` 已忽略 `profiles/*.local.yaml`、`profiles/private/`、`out/`、`.env` 等路径。
- 引擎默认纯本地运行，不联网；可选 Node 小桥也只读取本地星历与农历库。

## 许可证

本项目采用 **MIT License**，详见 `LICENSE`。你可以根据自己的需要更换许可证（例如改为 CC BY-NC-SA 或 Apache-2.0），更换时请同步更新本 README 与 `LICENSE` 中的声明。

## 参与贡献

欢迎提交 Issue 或 PR：修正计算错误、补充文献考据、改进跨平台兼容性或完善文档。涉及算法与口径的改动，请附可复核的计算过程或来源，并优先补充 `scripts/selftest.py` 回归断言。若改动影响版本状态、验证结果或已知边界，请同步更新 `PROJECT_MEMORY.md` 与 `FIDELITY.md`。