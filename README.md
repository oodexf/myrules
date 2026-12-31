# myrules

自用分流规则集。每个分类一个源文件，同时生成 Mihomo、Surge、sing-box 三种格式。

## 规则列表

| 分类 | Mihomo / Clash | Surge / Shadowrocket / Loon | sing-box |
| --- | --- | --- | --- |
| AI 服务 | [ai.yaml](https://raw.githubusercontent.com/oodexf/myrules/main/rules/ai/ai.yaml) | [ai.list](https://raw.githubusercontent.com/oodexf/myrules/main/rules/ai/ai.list) | [ai.json](https://raw.githubusercontent.com/oodexf/myrules/main/rules/ai/ai.json) |

## 加新分类、改规则

1. 改或新建 `source/<分类>.txt`（格式见文件开头的说明）。
2. 运行 `python3 scripts/build.py`，生成 `rules/<分类>/` 下的三个文件。
3. 在上面的表格里加一行链接。

`rules/` 下的文件都是脚本生成的，不要手改。

## 用法示例

Mihomo：

```yaml
rule-providers:
  ai:
    type: http
    behavior: classical
    format: yaml
    url: https://raw.githubusercontent.com/oodexf/myrules/main/rules/ai/ai.yaml
    path: ./ruleset/ai.yaml
    interval: 86400
rules:
  - RULE-SET,ai,AI
```

Surge：

```
RULE-SET,https://raw.githubusercontent.com/oodexf/myrules/main/rules/ai/ai.list,AI
```

sing-box：

```json
{
  "route": {
    "rule_set": [
      {
        "tag": "ai",
        "type": "remote",
        "format": "source",
        "url": "https://raw.githubusercontent.com/oodexf/myrules/main/rules/ai/ai.json"
      }
    ],
    "rules": [{ "rule_set": "ai", "outbound": "AI" }]
  }
}
```
