# 11 · 可选排盘后端与本地星历说明

> 本框架不依赖任何闭源或私有排盘服务。核心运算只需要 Python 3 标准库；如果你希望使用更高精度星历或真实农历，可选装 Node 本地小桥。

## 一、引擎内置后端

`fourfold_engine.py --backend` 支持：

| 值 | 说明 | 依赖 | 备注 |
|---|---|---|---|
| `auto` | 优先尝试 `taibu`（Node 小桥）；失败时回退 `meeus_high` | 可选 Node | 默认值；`ephemeris_notes` 会写明回退原因 |
| `taibu` | 调用同目录 `taibu_ephem.cjs` 批量取七政黄经/速度与农历 | Node + 两个 npm 包 | 纯本地 stdio，不联网、不上传出生资料 |
| `meeus_high` | 纯 Python 近似星历（月亮 Meeus 高阶 + 行星近似） | 无 | 适用于 1800–2050 |
| `standish` | 纯 Python Standish 近似根数 | 无 | 适用于 1800–2050 |
| `swisseph` | 调用本机安装的 `pyswisseph` | 可选 C 扩展 | 未安装时不要指定；精度与授权以该库为准 |

> 近似后端在 2050 年之后不保证精度，引擎会禁止/警告超出适用范围的行星位置输出。不同后端结果不一致时，应在输出中并列标注，不要私下选一个。

## 二、启用可选 Node 小桥（taibu）

在 `scripts/` 目录执行：

```bash
cd scripts
npm install
node taibu_ephem.cjs --jd 2451545.0 --y 2000 --m 1 --d 1 --hour 12 --minute 0
```

- `package.json` 已声明依赖：`astronomy-engine`（VSOP87/ELP2000，MIT）与 `lunar-javascript`。
- 小桥默认查找顺序：`--node-modules` 参数 → `FOURFOLD_NODE_MODULES` / `TAIBU_NODE_MODULES` 环境变量 → `scripts/node_modules` → 仓库根 `node_modules`。
- 输出为单行 JSON；失败时 `{"ok":false,"error":"..."}` 并返回退出码 2。
- 成功后引擎的 `backend_used` 会显示 `taibu`（或 `auto→taibu`），并用其农历月日计算六曜与 27 宿查表；未安装时六曜返回 `null`、27 宿返回 `computable=false`，并显式标注不可算，不再回退为占位月日或 `mod6`。
- 该小桥只做星历与农历读取，不做吉凶判断；也不上传任何出生数据。

## 三、如果你要接入自己的排盘后端

1. 新后端应只输出**可复算量**（黄经、宫位、干支、Dasha 日期等），不要把吉凶判语混入原始数据层。
2. 输出格式可模仿 `--format json` 的 `astronomy` / `track_*` 字段；若与现有字段不同，请写适配层，不要修改输出规范去迁就后端。
3. 与内置引擎结果不一致时，按 `05-合参协议.md` 的分歧并列处理：列出差异与各自口径，禁止悄悄采用其中一个。
4. 任何后端都不得上传用户出生资料到远端；需要联网的服务请自行评估隐私与合规风险。

## 四、扩展边界

- 本仓库不捆绑六爻、奇门、梅花、紫微等扩展排盘代码；如有需要请自行接入并明确标注来源与口径。
- 扩展后端不能改变本框架的三条底线：不承诺准确率、不答具体事件/金额/人名/医疗、不把不同体系强行互译。