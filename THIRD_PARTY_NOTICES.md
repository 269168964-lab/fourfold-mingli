# 第三方依赖与致谢

本仓库的核心 Python 文件不依赖任何第三方 Python 包。以下为可选 Node 星历小桥的依赖，仅在你执行 `cd scripts && npm install` 时安装，本仓库未直接再分发其源码：

| 组件 | 版本（package.json 锁定） | 用途 | 许可 |
|---|---|---|---|
| [astronomy-engine](https://github.com/cosinekitty/astronomy) | 2.1.19 | 七政黄经与速度（VSOP87 / ELP2000） | MIT |
| [lunar-javascript](https://github.com/6tail/lunar-javascript) | 1.7.7 | 农历月日与干支（六曜用） | MIT |

可选：`pyswisseph`（Swiss Ephemeris Python 绑定）由用户自行安装，不随本仓库分发；其使用受 Swiss Ephemeris 自身许可证约束，请在使用前阅读其许可条款。

本仓库中的文献考据与来源链接保留在 `references/research/` 各文档内；引用内容仅用于研究与说明，版权归原作者/出版方所有。如你是权利人并认为某处引用不当，请提交 Issue 联系调整。仓库不包含上述第三方项目的源码副本，也不包含任何真实个人排盘数据。