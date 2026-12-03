<p align="center">
  <a href="README.md">简体中文</a> | <a href="README.en.md">English</a>
</p>

# hotsearch

[![tests](https://github.com/mashukui/hotsearch-skill/actions/workflows/test.yml/badge.svg)](https://github.com/mashukui/hotsearch-skill/actions/workflows/test.yml)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Node](https://img.shields.io/badge/Node-20%2B-339933)
![DSH plugin](https://img.shields.io/badge/DSH-plugin-5B4CF0)

Agent skill for fetching live Chinese hot-search lists from Douyin, Baidu, and Toutiao, with optional Weibo support.

## How to use

You do not need to memorize commands. Just ask the agent:

- "What's trending today?"
- "Compare Douyin and Baidu hot searches."
- "Give me a hot-topic brief for today."
- "Suggest some content ideas from Toutiao's current hot list."

The agent will invoke this skill automatically. You can also run it yourself:

~~~bash
python scripts/hotsearch.py --platform all --limit 20 --format markdown
~~~

## DeepSeek Harness plugin install

If you use DeepSeek Harness, install this repository as a plugin:

~~~bash
dsh plugin --profile web add github:mashukui/hotsearch-skill
~~~

Restart DSH Web and refresh the page; hotsearch will appear in the skill catalog. The plugin only registers the skill. Fetching still runs through the Python script, so Python 3.10+ and requests are required.

> If hotsearch is already installed under a skills directory, do not install the plugin too; avoid duplicate skill names.

## Which agents can use it

Native Agent Skills support (reads SKILL.md and runs commands):

- Claude Code
- DeepSeek Harness (skills directory or this repository as a plugin)
- WorkBuddy (skills-enabled versions)
- Codex (skills-enabled versions)

Generic coding agents (put this directory in the project and follow SKILL.md):

- Cursor, Windsurf, Cline, OpenHands, Aider, Continue, etc.

Requirements: Python 3.10+, shell access, and network access to Douyin/Baidu/Toutiao. Weibo also requires WEIBO_COOKIE.

Not suitable for: chat-only web assistants that cannot run commands, or MCP-only agents that cannot run scripts (wrap the CLI in an MCP server first).

## Skill install (generic)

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
node --check lib/index.js
npm test
python scripts/hotsearch.py --platform douyin --limit 3
~~~

Tests use fixtures and do not access the network. The CLI smoke test does access the live endpoints.

## Layout

~~~text
hotsearch/
├── SKILL.md
├── README.md
├── README.en.md
├── package.json
├── cordis.patch.yml
├── lib/index.js
├── test/plugin.test.mjs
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
