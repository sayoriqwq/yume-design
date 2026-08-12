# Terminal themes

此目录保存终端视觉设计源。每个主题目录应包含：

- `theme.json`：供 Nix、终端及 shell adapter 消费的唯一机器可读颜色源。
- `schema.json`：主题 interface 的 JSON Schema。
- `README.md`：人类可读的设计意图、invariants 与 consumer contract。

主题只拥有颜色语义。字体、字号、透明度、模糊、窗口边距、标题栏、快捷键、默认 shell、pane 与 tab 行为不属于这里。

## 主题

- [`obsidian-theme/`](obsidian-theme/)：面向长时间编程与写作的低饱和暗色主题。
