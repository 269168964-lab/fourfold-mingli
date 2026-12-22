---
project: fourfold-mingli
title: Fourfold Mingli Framework
version: 2.2.0
updated: 2026-12-22
license: MIT
language: zh-CN
status: public-release-ready
---

# PROJECT_MEMORY · 四轨命理框架（AI 助手交接记忆）

> 给新接手的 AI 助手与贡献者：先读本页，再读 `SKILL.md` 与 `FIDELITY.md`。本页只记录可公开的项目状态、验证入口与维护边界，不含任何真实个人资料或本机环境路径。

## 1. 项目一句话

把**中国子平八字、印度吠陀占星（Jyotish）、日本占术（九星気学 / 宿曜道 / 六曜）、西方古典占星**四条传统线索分别计算、按锁参固定口径、再按协议并列合参的可复算方法库与引擎。定位是文化研究与解释框架，不是预测工具。

## 2. 当前已验证状态（2026-12-22）

- 版本：`v2.2.0`
- 最小验证：`python scripts/selftest.py`（或 `python scripts/fourfold_engine.py --selftest`）
- 最近实测：**63/63 PASS，末行 `ALL PASS`，退出码 0**（仅依赖 Python 标准库）
- 默认档案：`profiles/example-profile.yaml`，合成示例（1990-01-01 12:00 CST 北京），不对应真实个人
- 可选增强：`scripts/` 下 Node 星历小桥（`astronomy-engine`、`lunar-javascript`）与用户自装 `pyswisseph`；未安装时自动回退纯 Python 近似
- 许可：MIT（版权行 `Fourfold Mingli Framework Contributors`）
- 第三方声明：见 `THIRD_PARTY_NOTICES.md`；文献来源与引用见 `references/research/`

## 3. 文件地图

| 路径 | 作用 |
|---|---|
| `SKILL.md` | 作为 Agent Skill 使用时的入口与规则 |
| `README.md` | 面向用户的总览、安装、快速开始与限制 |
| `FIDELITY.md` | 自检结果、精度等级与已知边界 |
| `PROJECT_MEMORY.md` | 本文件：AI 交接记忆与维护 SOP |
| `references/core/` | 四轨细则、合参协议、输出规范、风格档、排盘后端说明 |
| `references/research/` | 四轨文献与计算方法参考（保留来源链接） |
| `scripts/fourfold_engine.py` | 主引擎：四轨计算与合参信号输出 |
| `scripts/selftest.py` | 63 项回归自检（合成数据） |
| `scripts/taibu_ephem.cjs`、`package.json` | 可选 Node 星历/农历小桥 |
| `profiles/example-profile.yaml` | 合成示例档案；真实档案用 `*.local.yaml` 且不入库 |

## 4. 30 秒跑通

```bash
python --version
python scripts/selftest.py
python scripts/fourfold_engine.py --date 2026-12-22 --format text
python scripts/fourfold_engine.py --date 2026-12-22 --format json
```

自检预期末行：`ALL PASS`。若出现 FAIL，先修回归再改文档或发版。

## 5. 稳定口径（不要悄悄改）

- 所有时间链按 profile 的 `tz_offset_hours` 计算；`--date` 与 `target_local_date` 用当地正午解析；真太阳时经度基准为 `tz_offset_hours × 15°`（未处理 DST，需调用方核对时区偏移）。
- 默认输出锁参，JSON 含 `locks_hash` 与 `backend_used`；未知福点公式直接报错，不静默回退。
- 纯 Python 后端 ayanamsa 固定锚点 `23.85320°`，显式标 `LAHIRI_LINEAR_APPROX`（B 级近似，不等于 true Lahiri）。
- 日本九星年盘按立春（太阳视黄经 315°）时刻分界；27 宿按旧历月日查表，默认 `modern_27`，可选 `wangsu_27`；缺农历就 `computable=false`，不猜。
- `synthesis_signals` 只是结构标签，不是投票、概率或准确率。

## 6. 已知边界（v2.2.0，公开发布不改写）

- **印占**：Rahu/Ketu 尚未作为独立行星输出；Graha Maitri 只算天然友谊，未计临时友谊；`precision_grade` 目前为粗粒度分级（`taibu`/`swisseph` 给 A，其余 A-），不可当真实误差证明；`synthesis_signals` 内 `source_independence` 属结构标记，不应解读为统计独立。
- **日本轨**：九星流月为固定周期基准（B 级，流派分歧大）；原典 28 宿「大唐月建図」表未内置，锁到该表返回不可算；Node 农历桥未装时 27 宿/六曜不可算。
- **西占**：sect 折射/视半径、本命 sign-based 相望等细节仍标〔待核〕；Firdaria 夜生支持 A/B，节点期不切 L2。
- **可选后端**：`pyswisseph`、Node 小桥与 `swisseph`/`taibu` 路径在默认纯 Python 自检之外未被 CI 覆盖，使用前请在本机复跑并核对 `backend_used`。
- **六星占术**：仅结构说明，不做数值计算。
- 历史审计遗留 P1 项若未实现，只能如实写入 `FIDELITY.md`，不可在 README/提案中宣称已支持。

## 7. 更新与公开前 SOP

1. **改代码先跑自检**：`python scripts/selftest.py` 全通过；涉及口径改动补 `scripts/selftest.py` 断言。
2. **同步四处版本**：`README.md`、`SKILL.md`、`FIDELITY.md`、本文件（及 `selftest.py` 头部版本）；涉及第三方依赖改 `THIRD_PARTY_NOTICES.md`。
3. **隐私红线**：只提交合成档案；不要提交真实生辰、姓名、联系方式、历史结论、绝对路径、Cookie/Token/密钥、个人邮箱或脱敏前日志；不要提交 `profiles/*.local.yaml`、`profiles/private/`、`out/`、`.env`、`__pycache__/`、`node_modules/`。
4. **明文检查**：发版前确认工作树与 Git blob 均为可读 UTF-8，尤其 `scripts/fourfold_engine.py` 无异常加密文件头；若从受企业加密的目录复制，必须重新导出纯明文后再提交。
5. **公开门面**：GitHub Description 与 Topics 保持与 README 一致；提交历史使用匿名 noreply 作者邮箱，不夹带私人邮箱或本机账号。
6. **发布验证**：自检 `ALL PASS`、CSV/JSON 输出可读、`git status` 干净、无敏感模式命中；公开后未登录访问仓库与 raw 文件均可读。

## 8. 新会话最短上下文

- 用户/贡献者要改某条轨道 → 先读 `references/core/0X-*.md` 与 `FIDELITY.md`，再动 `scripts/fourfold_engine.py`，补自检。
- 要加真实案例 → 复制 `profiles/example-profile.yaml` 为 `profiles/my-profile.local.yaml` 自用，不提交。
- 要发版/上传 GitHub → 按第 7 节逐项走；先验证再改公开可见性。