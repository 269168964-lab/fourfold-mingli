# profiles 目录说明

- `example-profile.yaml`：**合成示例档案**（1990-01-01 12:00 CST，北京），仅用于演示和自测，不对应任何真实个人。
- 使用时请复制为 `profiles/my-profile.yaml`（或 `profiles/me.local.yaml`），填写自己的出生时间、时区和经纬度即可。
- `.gitignore` 已忽略 `profiles/*.local.yaml`、`profiles/private/` 等私密文件名；如你使用其他文件名，请自行避免提交真实出生资料。
- 仓库与示例文件不包含任何真实姓名、真实生辰、联系方式或本机绝对路径。请不要把个人档案提交到公开仓库。

## 最小字段示例

```yaml
profile:
  id: my-profile
  label: 我的档案
  birth:
    local: "2000-01-01T12:00:00"   # 出生地墙上时钟，ISO 格式
    tz: Asia/Shanghai
    tz_offset_hours: 8.0
    lon_east: 116.40               # 出生地东经（小数度）
    lat_north: 39.90               # 出生地北纬（小数度）
    clock_uncertainty_min: 0       # 出生时间不确定度（分钟）
    true_solar_time: true          # 八字是否用真太阳时
```

`locks` 字段可参考 `example-profile.yaml` 的完整写法；修改任一 `locks` 字段意味着换了一套口径，建议在新档案里注明版本与原因。v2.2.0 起新增 `japanese.sukuyo_table`（默认 `modern_27`；可选 `wangsu_27`）与 `western.firdaria_node_position`（夜生默认 `A`，可选 `B`）；福点公式名改用 `task_given` / `valens` / `ptolemy`，旧的 `ptolemy_diurnal` 会直接报错，请迁移为 `task_given`。