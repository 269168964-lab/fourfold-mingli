# 质量与边界自检卡（公开版 v2.2.0）

> 本仓库是主题型文化/解释框架，不是人物 Skill，不涉及角色扮演或人格模拟。本卡用于说明公开版的可验证范围与已知限制，不构成任何形式的准确率承诺。

## 1. 公开版自检结果（2026-12-22 实测）

| 项目 | 状态 | 说明 |
|---|---|---|
| 引擎源码可审计 | 通过 | `scripts/fourfold_engine.py` 为明文 UTF-8 Python；无加密/混淆 |
| 零强制依赖可运行 | 通过 | 仅用 Python 标准库；实测 Python 3.13 |
| 本地自检 | 通过 | `python scripts/selftest.py` 输出 `ALL PASS`（63 项断言） |
| 示例档案 | 通过 | `profiles/example-profile.yaml` 为合成示例，不包含真实出生资料 |
| 隐私脱敏 | 通过 | 无真实姓名、真实生辰、本机用户名/绝对路径、密钥或 Cookie |
| 核心口径修复 | 通过 | 日本 27 宿历日表、九星立春年界/流月、西占福点三式/Firdaria 夜生 A/B、印占 ayanamsa 标注、全链时区 |
| 死代码清理 | 通过 | 已移除被新版覆盖的旧 `compute`/`main`/`synergy_report`/`moon_lon`/`transit`/`bazi_flowing` 等定义 |
| 可选 Node 星历 | 可选 | `scripts/taibu_ephem.cjs` 需在 `scripts/` 执行 `npm install`；未安装时自动回退纯 Python 后端 |
| 跨平台 | 通过 | 不写死盘符、用户名与 Node 版本；支持 `FOURFOLD_NODE` / `FOURFOLD_NODE_MODULES` |

## 2. 精度分级与后端

- **A 级**：可精确复算的量，如干支四柱、节气交接 JD、整宫宫头、九星年盘（立春界，给定锁参）、Vimshottari 起止年月。
- **A− / B 级**：近似星历、线性 ayanamsa、日本流月/27 宿查表（需农历）与西占 Firdaria 节点流派变体；实际以引擎输出的 `backend_used`、`precision_grade` 与各轨 `precision` 为准。
- **C 级**：旺衰、用神、尊贵强弱、主题倾向等判读层内容；不得进入跨轨计数。
- 纯 Python 近似星历在 1800–2050 之外不保证精度；2050 年后的近似行星位置禁止作为结论依据。
- 可选 Node 小桥使用 `astronomy-engine` 与 `lunar-javascript`，纯本地 stdio，不上传出生资料。

## 3. 已知限制

1. 四套命理体系（八字、Jyotish、日本占术、西方古典占星）在学理上互不兼容；本框架的「合参」只是并列呈现与分歧标注，不是科学整合，也不提高预测准确率。
2. **印占 ayanamsa**：纯 Python 实现在 J2000=23.85320° 锚点上做线性近似，输出 `LAHIRI_LINEAR_APPROX`，**不等同于 Swiss Ephemeris true Lahiri**；需要严格 A 级请使用 `swisseph` 并复核输出。Rahu/Ketu 未作为独立行星输出，Graha Maitri 暂仅计算自然友谊（临时友谊未接线）。
3. **时区**：全链按 profile 的 `tz_offset_hours` 计算（不再写死 UTC+8）；已用纽约 UTC−5 合成盘验证日/时柱与 `--date`。带夏令时历史切换的日期仍需用户准确填写 `tz_offset_hours`。
4. **日本轨**：九星暦年按立春（太阳视黄经 315°）分界；`kyusei_month` 为 2026 寅月=五黄的可复算周期基准（B 级，流派分歧）；27 宿按旧历月日查表（默认 `modern_27`，可选 `wangsu_27`）；缺真实农历（Node 未安装）时返回 `computable=false`，不猜。原典「大唐月建図含牛宿」30 日原表未内置，锁到该表会标不可算。
5. **西占**：福点默认 `task_given`（日 Asc+Sun−Moon，夜 Asc+Moon−Sun），可选 `valens`/`ptolemy`，未知公式报错；Firdaria 夜生 A/B 与节点期不切 L2 已接线。sect 尚未纳入大气折射与视半径；本命相望仍以 sign-based 为主〔待核〕。
6. 日本占术中的六星占术（運命数/運命図）属于专有/未公开体系，本框架只作结构说明，不提供可计算数值。
7. `pyswisseph` 为可选 C 扩展，公开仓库不捆绑；未安装时使用近似星历。
8. 所有示例（包括 `10-Gemini风格档.md`、`09-表达档位.md` 中的锚定示例）均为合成数据演示，不是真实个人解读。

## 4. 边界与免责声明

- 本框架输出的是文化解释结构、时间窗与可验证清单，**不是事件预言，不承诺准确率**。
- 现有学术对照研究未支持占星具备超随机预测力；本框架不主张科学有效性。
- 不提供医疗、法律、财务投资或重大人生决策建议；涉及健康、债务、法律纠纷等问题请咨询持牌专业人士。
- 请勿把真实个人出生资料提交到公开仓库；本地档案请使用 `.local.yaml` 等被 `.gitignore` 忽略的文件名。