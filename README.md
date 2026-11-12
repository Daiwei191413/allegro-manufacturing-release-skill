# Allegro 制造候选审查 Skill

用于 **Allegro PCB Editor 制造候选包** 的整理、完整性检查、CAM 回读记录和人工放行前交接。目标不是“一键投产”，而是证明某个明确 BRD 版本导出了哪些文件、检查了哪些内容、还剩哪些例外。

本仓库由 `Daiwei191413` 从零编写。订单提交、付款、工厂 EQ 确认及正式投产必须由人工完成。

## 覆盖范围

- 固定源 `.brd`、约束和导出设置版本。
- 核对 artwork、钻孔/槽、板框/内切口及装配资料的明确清单。
- 为实际交付文件生成大小和 SHA-256 证据清单。
- 记录独立 CAM 回读、BOM/坐标/DNP 对照、工厂限制与人工签核。

## 工具

复制 `assets/release-plan.example.json` 并填入真实相对路径：

```powershell
python scripts/release_gate.py D:/项目/release release-plan.json --output evidence/release-manifest.json
python -m unittest discover -s tests -v
```

工具拒绝覆盖已有输出。返回码：`0` 文件计划与完整性检查通过，`1` 文件缺失、为空或重复，`2` 参数/JSON/路径错误。它不解析 Gerber/Artwork 几何，也不替代 CAM 回读。

## 安装提示

> 请安装这个 Skill：`https://github.com/Daiwei191413/allegro-manufacturing-release-skill`。先阅读 README.md 与 SKILL.md，运行测试，再基于指定 BRD 候选检查制造输出；不得自动下单或付款。

## 调用示例

> 使用 `$allegro-manufacturing-release-skill` 审查这个 Allegro 制造候选。绑定指定 BRD 和导出设置，对实际 artwork、钻孔、BOM、坐标和装配图做清单、哈希及 CAM 回读记录；把软件检查、工程批准和投产批准分开。

