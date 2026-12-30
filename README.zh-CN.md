<div align="center">

<img src="assets/banner.zh-CN.svg" alt="AxisPactForge · 命名维度、符号大小、数据类型和输出集合契约" width="100%">

**命名维度、符号大小、数据类型和输出集合契约**

<img src="assets/badges.zh-CN.svg" alt="Python 3.11+，零运行依赖，版本 0.1.0，Ruff 0.17.8，0BSD" height="22">

[English](README.md) · **简体中文** · [持续集成](https://github.com/llwwx/AxisPactForge/actions/workflows/ci.yml)

[快速开始](#快速开始) · [集成示例](#集成示例) · [输入与输出](#输入与输出) · [命令行参考](#命令行参考) · [开发验证](#开发验证)

</div>

## 一分钟上手 · 多个输出形状一致，设备仍可能无法运行

预测张量和掩码都给出 `B = 3`，设备只接受 2 至 8 的偶数批量。设置 `"symbol_rules":{"B":{"min":2,"max":8,"multiple_of":2}}` 即可发现不兼容。

在仓库根目录使用 Python 3.11+，无需安装。

```bash
python axispactforge.py examples/batch_alignment.json --json
```

[完整输入](examples/batch_alignment.json) · [完整报告](examples/batch_alignment.report.json) · 退出码 `1` · `details.samples[0].errors`

```json
[{"symbol": "B", "actual": 3, "min": 2, "max": 8, "multiple_of": 2, "reason": "symbol_rule"}]
```

规则名须对应 `contract` 里的符号。`min`、`max`、`multiple_of` 至少提供一个，默认分别为 1、10¹²、1，两端都包含。无解规则按输入错误处理。每个样本对同一符号的首次绑定只检查一次，后续尺寸不一致仍单列错误。这里只验证声明的元数据。

## 为什么用 AxisPactForge

- 方形张量掩盖轴交换。
- 掩膜的批次大小不同。
- 导出后数据类型改变。

<img src="assets/concept.zh-CN.svg" alt="通过与复核样例的字段对照 · violations" width="100%">

## 快速开始

在仓库根目录使用 **Python 3.11 或更高版本** 即可运行，只需标准库。

```bash
python axispactforge.py examples/clean.json
python -m pip install .
axispactforge examples/clean.json --json
```

下一条命令预期返回退出码 1。查看报告即可定位触发复核的原因。

```bash
axispactforge examples/flagged.json
```

<img src="assets/demo.zh-CN.svg" alt="AxisPactForge 两组示例的终端输出及退出码 0 和 1" width="100%">

## 工作原理

contract 为各输出声明 axes、sizes 和 dtype。samples 逐项提供 id 与 outputs。正整数表示固定大小，同一条样本中的同名符号必须绑定到同一大小。

## 集成示例

### 只改一处，验证判定边界

在内存中修改通过检查的样例，观察判定如何改变。原文件保持不变。

```python
import json
from pathlib import Path
from axispactforge import analyze

path = Path("examples/clean.json")
payload = json.loads(path.read_text(encoding="utf-8"))
assert analyze(payload, path.parent)["ok"]
payload["samples"][0]["outputs"]["mask"]["sizes"][0] = 2
report = analyze(payload, path.parent)
assert not report["ok"]
print(report["summary"])
```

预期摘要

```json
{
  "samples": 1,
  "violations": 1
}
```

### 持续集成检查

安装后可在流水线中运行通过样例并保存 JSON 报告。将输入路径换成自己的文件即可执行相同检查。

```bash
axispactforge examples/clean.json --json > report.json
```

## 输入与输出

输入为 UTF-8 JSON 对象。各字段的约束见上方工作原理。

下表列出 [clean.json](examples/clean.json) 和 [flagged.json](examples/flagged.json) 的字段。括号内为集合大小，横线表示该样例未提供此字段。

| 输入字段 | clean | flagged |
| --- | --- | --- |
| `contract` | 对象 (2) | 对象 (1) |
| `samples` | 数组 (1) | 数组 (1) |

报告包含版本 `schema_version`、布尔判定 `ok`、摘要 `summary` 和明细 `details`。以下为两份样例的实测摘要。

| 摘要字段 | clean | flagged |
| --- | --- | --- |
| `samples` | `1` | `1` |
| `violations` | `0` | `1` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## 命令行参考

```text
axispactforge [-h] [--version] [--json] input
```

使用 `--json` 输出结构化报告，`--version` 查看版本，`-h` 显示帮助。

| 退出码 | 含义 |
| ---: | --- |
| 0 | 输入通过了所配置的检查。 |
| 1 | 输入有效，检查结果需要复核。请查看 `details`。 |
| 2 | 命令或输入有误。请查看标准错误流后再试。 |

## 适用范围与限制

轴名由适配器提供，单看形状无法推断语义。

## 开发验证

仓库的[工作流](.github/workflows/ci.yml)覆盖 Linux、Windows、macOS 和 Python 3.11、3.12。可在干净的环境中从仓库根目录用 Bash 复核。

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[测试](tests/) · [贡献指南](CONTRIBUTING.md) · [更新记录](CHANGELOG.md)

## 许可证

[Zero-Clause BSD (0BSD)](LICENSE)
