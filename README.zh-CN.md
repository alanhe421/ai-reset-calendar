# AI 额度重置日历

[English](README.md) · **简体中文**

可订阅的 AI 用量额度重置日历，事件标题会标明是哪一家。目前只有 GPT（Codex），以后可以加入 Claude 和 Gemini。

## 订阅

| 语言 | 订阅地址 |
|---|---|
| 简体中文 | `webcal://raw.githubusercontent.com/alanhe421/ai-reset-calendar/main/zh-CN.ics` |
| English | `webcal://raw.githubusercontent.com/alanhe421/ai-reset-calendar/main/en.ics` |

在 Google 日历中，选择「通过网址添加」，并将地址开头的 `webcal://` 换成 `https://`。

事件按你日历的时区显示，不设置通知。新的重置多久能看到，还取决于日历应用刷新订阅的频率。

## 收录内容

- **额度重置**：额度自动恢复。
- **发放重置券**：可存放的重置次数，需要自己手动使用。
- **预告**：已公布确切时间、尚未确认执行，标记为暂定。

事件时间是公布或首次观测到重置的时间，与你的账号实际生效的时间可能略有出入。不收录预测。

## 数据与维护

GPT 数据来自非官方追踪站 [Codex Resets](https://codex-resets.com)。本项目与 OpenAI、Anthropic、Google 无关。

运行 `python3 sync.py` 会更新 `resets.csv` 并重新生成两份日历。新增一家时，在 `sync.py` 的 `SOURCES` 中注册抓取函数。测试用 `python3 -m unittest`。
