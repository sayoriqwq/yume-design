# Sayoriqwq Obsidian

一套面向长时间编程与 Markdown 写作的暗色终端主题。它以 `#121212` 炭黑为背景、`#E0E0E0` 柔和浅灰为正文，用去饱和的薄荷绿、晴空蓝、薰衣草紫和沙金表达状态，避免纯黑背景、纯白正文和霓虹高亮带来的疲劳。

`theme.json` 是唯一机器可读设计源；`schema.json` 定义它在主题与 adapter 之间的 interface。

## 视觉语言

- 简约、专注、禅意。
- 颜色用于表达文本层级、意图或界面层次，不作无语义装饰。
- 冷色承担信息与结构，蔷薇红承担危险，薄荷绿承担成功，沙金承担警告。
- 光标使用易定位的浅蓝；选区使用深石板蓝，在保持辨识度的同时不打断阅读。
- 当前只裁决暗色外观；`appearance` 保留未来亮色主题的 interface，不代表已有亮色版本。

## Consumer contract

消费者通过一次 `builtins.fromJSON` 或等价 JSON 解析读取整个主题：

- 终端 adapter 读取 `terminal`，将 `ansi` 映射到 ANSI 0–7，将 `brights` 映射到 ANSI 8–15。
- Shell、prompt 与其他语义消费者优先读取 `tokens`，不要从 ANSI 槽位反推业务语义。
- 不得在 adapter 中复制 HEX 值；终端不支持某字段时，由 adapter 明确记录降级策略。
- 消费者可以增加字体、透明度、窗口与交互行为，但这些配置不得回写到主题源。
- 字段名和数组顺序属于稳定 interface。新增字段需要先更新 schema、本文档与校验脚本。
- `schemaVersion` 是消费者的兼容性关卡；不兼容 interface 变更必须递增它。

Nix 读取示例：

```nix
builtins.fromJSON (builtins.readFile ./theme.json)
```

## Invariants

校验脚本固定以下语义关系：

- `terminal.foreground == tokens.text.primary`
- `terminal.background == terminal.cursorText == terminal.ansi[0]`
- `terminal.selectionForeground == tokens.text.primary`
- `terminal.selectionBackground == tokens.bg.selection`
- ANSI 1–7 依次映射 `danger`、`success`、`warning`、`info`、`accent`、`structure`、`text.muted`
- bright black 映射 `text.faint`；bright white 固定为 `#FFFFFF`
- ANSI yellow 是 `#D4A373`，bright yellow 是 `#E6C280`，二者保持警告语义与槽位辨识度

## Token 语义

| Token | 用途 |
|---|---|
| `text.primary` | 正文与最高可读性文本 |
| `text.muted` | 次要路径与中性信息 |
| `text.subtle` | 说明性文本 |
| `text.faint` | 自动建议、注释等退后信息 |
| `intent.success` | 成功、有效、可执行 |
| `intent.danger` | 错误、非法、高风险状态 |
| `intent.warning` | 警告、变更中间态、耗时状态 |
| `intent.info` | 当前上下文与功能性强调 |
| `intent.structure` | 操作符、连接与结构 |
| `intent.accent` | 分支等辅助强调 |
| `bg.surface` | 浮层与补全菜单 |
| `bg.highlight` | 弱高亮与匹配行 |
| `bg.selection` | 强选区背景 |

运行校验：

```fish
../../scripts/validate-theme.py
```
