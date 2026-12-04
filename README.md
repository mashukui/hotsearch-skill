<p align="center">
  <a href="README.md">简体中文</a> | <a href="README.en.md">English</a>
</p>

# hotsearch

[![tests](https://github.com/mashukui/hotsearch-skill/actions/workflows/test.yml/badge.svg)](https://github.com/mashukui/hotsearch-skill/actions/workflows/test.yml)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)

面向 Agent 的中文热搜榜 skill：抓取抖音、百度、头条实时热榜，可选知乎 / 微博（需要登录凭据）。

## 怎么用

不需要记命令，直接对 Agent 说：

- “今天有什么热搜？”
- “抖音和百度的热搜对比一下”
- “给我一份今天的热点简报”
- “根据现在头条的热榜想几个选题”

Agent 会自动调用这个 skill。也可以自己跑：

~~~bash
python scripts/hotsearch.py --platform all --limit 20 --format markdown
~~~

## 哪些 Agent 可以用

原生支持 Agent Skills（能读取 SKILL.md、执行命令）：

- Claude Code
- DeepSeek Harness
- WorkBuddy（支持 skills 的版本）
- Codex（支持 skills 的版本）

通用 coding agent（把本目录放进项目，按 SKILL.md 调用）：

- Cursor、Windsurf、Cline、OpenHands、Aider、Continue 等

使用前提：Python 3.10+、能执行 shell、能访问抖音/百度/头条；知乎另需 ZHIHU_COOKIE + ZHIHU_X_ZSE_96，微博另需 WEIBO_COOKIE。

不适合：只能聊天、不能执行命令的网页助手；只支持 MCP、不能跑脚本的 Agent（需要另包一层 MCP）。

## 安装

~~~bash
python -m pip install -r requirements.txt
~~~

把整个目录放进 Agent 的 skills 目录，或让 Agent 直接读取 SKILL.md。

## 使用

~~~bash
# 三个必选源：抖音、百度、头条
python scripts/hotsearch.py --platform all --limit 20 --format json

# 指定平台
python scripts/hotsearch.py --platform douyin,baidu,toutiao --limit 10

# Markdown 简报
python scripts/hotsearch.py --platform all --limit 20 --format markdown

# 可选知乎源（需要 ZHIHU_COOKIE + ZHIHU_X_ZSE_96）
export ZHIHU_COOKIE="..."
export ZHIHU_X_ZSE_96="..."
python scripts/hotsearch.py --platform all,zhihu --limit 20

# 可选微博源
export WEIBO_COOKIE="..."
python scripts/hotsearch.py --platform all,weibo --limit 20
~~~

## 输出

默认输出 JSON；每个平台独立返回结果，单个平台失败不会影响其他平台。

~~~json
{
  "fetched_at": "2026-12-01T16:10:00+08:00",
  "requested": ["douyin", "baidu", "toutiao"],
  "results": [
    {"platform": "douyin", "ok": true, "count": 20, "items": []}
  ]
}
~~~

字段说明见 references/output-schema.md。

## 开发

~~~bash
python -m unittest discover -s tests -v
python scripts/hotsearch.py --platform douyin --limit 3
~~~

单元测试使用 fixture，不访问网络；CLI smoke test 会访问线上接口。

## 目录结构

~~~text
hotsearch/
├── SKILL.md
├── README.md
├── README.en.md
├── LICENSE
├── NOTICE.md
├── requirements.txt
├── scripts/hotsearch.py
├── references/output-schema.md
└── tests/
    ├── test_hotsearch.py
    └── fixtures/
~~~

## 上游归属

解析逻辑参考了作者以下 MIT 开源仓库：

- https://github.com/mashukui/douyin_hot
- https://github.com/mashukui/baidu_hot
- https://github.com/mashukui/toutiao_hot
- https://github.com/mashukui/weibo_hot
- https://github.com/mashukui/zhihu_hot

## 限制

这些是公开网页接口，不是官方 API；结构可能变化。skill 会把单平台失败作为结果返回，不会隐藏。请遵守平台条款并控制请求频率。

## License

本项目采用 [MIT License](LICENSE) 开源。
