<p align="center">
  <a href="README.md">简体中文</a> | <a href="README.en.md">English</a>
</p>

# hotsearch

[![tests](https://github.com/mashukui/hotsearch-skill/actions/workflows/test.yml/badge.svg)](https://github.com/mashukui/hotsearch-skill/actions/workflows/test.yml)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)

面向 Agent 的中文热搜榜 skill：抓取抖音、百度、头条实时热榜，可选微博（需要 WEIBO_COOKIE）。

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

## 限制

这些是公开网页接口，不是官方 API；结构可能变化。skill 会把单平台失败作为结果返回，不会隐藏。请遵守平台条款并控制请求频率。

## License

MIT，见 LICENSE。
