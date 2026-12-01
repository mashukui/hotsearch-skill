<p align="center">
  <a href="README.md">简体中文</a> | <a href="README.en.md">English</a>
</p>

# hotsearch

[![tests](https://github.com/mashukui/hotsearch-skill/actions/workflows/test.yml/badge.svg)](https://github.com/mashukui/hotsearch-skill/actions/workflows/test.yml)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)

Agent skill for fetching live Chinese hot-search lists from Douyin, Baidu, and Toutiao, with optional Weibo support.

## Install

~~~bash
python -m pip install -r requirements.txt
~~~

Copy this directory into your agent's skills directory, or point the agent at SKILL.md.

## Usage

~~~bash
# Required sources: douyin, baidu, toutiao
python scripts/hotsearch.py --platform all --limit 20 --format json

# Specific sources
python scripts/hotsearch.py --platform douyin,baidu,toutiao --limit 10

# Markdown brief
python scripts/hotsearch.py --platform all --limit 20 --format markdown

# Optional Weibo source
export WEIBO_COOKIE="..."
python scripts/hotsearch.py --platform all,weibo --limit 20
~~~

## Output

JSON by default; each provider has its own result object, so partial failures do not break the whole run.

~~~json
{
  "fetched_at": "2026-12-01T16:10:00+08:00",
  "requested": ["douyin", "baidu", "toutiao"],
  "results": [
    {"platform": "douyin", "ok": true, "count": 20, "items": []}
  ]
}
~~~

See references/output-schema.md.

## Development

~~~bash
python -m unittest discover -s tests -v
python scripts/hotsearch.py --platform douyin --limit 3
~~~

Tests use fixtures and do not access the network. The CLI smoke test does access the live endpoints.

## Layout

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

## Attribution

Parsing behavior is adapted from the author's MIT-licensed repositories:

- https://github.com/mashukui/douyin_hot
- https://github.com/mashukui/baidu_hot
- https://github.com/mashukui/toutiao_hot
- https://github.com/mashukui/weibo_hot

## Limitations

These are public web endpoints, not official APIs. Structures can change without notice; the skill reports provider-level failures instead of hiding them. Respect platform terms and keep request rates reasonable.

## License

MIT. See LICENSE.
