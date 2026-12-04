---
name: hotsearch
description: Fetch current Chinese hot-search lists from Douyin, Baidu, Toutiao, and Zhihu, with optional Weibo support via WEIBO_COOKIE. Use when the user asks for today's trending topics, cross-platform hot lists, trend briefs, or content ideas based on live rankings.
license: MIT
---

# Hot Search

Fetch live hot-search rankings from three Chinese platforms without cookies, and optionally from Zhihu or Weibo with user-provided credentials.

## When to use

Use this skill when the user asks for:

- 今天/现在的抖音、百度、头条、知乎热搜
- 跨平台热点对比或热搜简报
- 基于实时热榜的选题、内容灵感、舆情初步观察
- “知乎热搜”且用户能提供 ZHIHU_COOKIE / ZHIHU_X_ZSE_96
- “微博热搜”且用户能提供 WEIBO_COOKIE

Do not use it for historical trends, full-text search, comment collection, or bulk data extraction.

## Requirements

- Python 3.10+
- requests (python -m pip install -r requirements.txt)

No API key is required for Douyin, Baidu, or Toutiao. Zhihu requires ZHIHU_COOKIE and ZHIHU_X_ZSE_96; Weibo requires WEIBO_COOKIE.

## Quick start

Run from this skill directory:

~~~bash
# 三个必选源，JSON 输出
python scripts/hotsearch.py --platform all --limit 20 --format json

# 指定平台
python scripts/hotsearch.py --platform douyin,toutiao --limit 10

# 人类可读简报
python scripts/hotsearch.py --platform all --limit 20 --format markdown

# 写入文件
python scripts/hotsearch.py --platform all --limit 20 --output hotsearch.json

# 可选知乎源（需要 ZHIHU_COOKIE + ZHIHU_X_ZSE_96）
python scripts/hotsearch.py --platform all,zhihu --limit 20
~~~

## Platforms

| Platform | Cookie | Notes |
|---|---|---|
| douyin | No | Douyin PC hot board; includes rank, hot value, publish time, label |
| baidu | No | Baidu realtime hot board; hot value is often absent |
| toutiao | No | Toutiao hot board; 50 items |
| zhihu | Yes | Requires ZHIHU_COOKIE + ZHIHU_X_ZSE_96; optional, not part of all |
| weibo | Yes | Requires WEIBO_COOKIE; optional, not part of all |

--platform all means **douyin, baidu, toutiao**. To include Zhihu or Weibo, pass it explicitly:

~~~bash
export ZHIHU_COOKIE="..."
export ZHIHU_X_ZSE_96="..."
python scripts/hotsearch.py --platform all,zhihu --limit 20

export WEIBO_COOKIE="..."
python scripts/hotsearch.py --platform all,weibo --limit 20
~~~

Never print, commit, or ask the user to paste the cookie into chat. Set it locally as an environment variable.

## Output

Default is JSON:

~~~json
{
  "fetched_at": "2026-12-01T16:10:00+08:00",
  "requested": ["douyin", "baidu", "toutiao"],
  "results": [
    {
      "platform": "douyin",
      "ok": true,
      "count": 20,
      "items": [
        {
          "rank": 1,
          "title": "金正恩抵达北京",
          "hot": 12165898,
          "url": "https://www.douyin.com/hot/2774189",
          "tags": ["新"],
          "published_at": "2026-12-01T14:13:37+08:00",
          "is_top": false
        }
      ]
    }
  ]
}
~~~

- rank can be null for a pinned/top item; check is_top.
- hot and published_at can be null when the platform does not provide them.
- A failed provider appears in results with ok: false and an error; other providers still return.

See references/output-schema.md for field semantics.

## Errors and exit codes

- 0：至少一个平台成功（允许部分失败）。
- 1：所有请求的平台都失败。
- Diagnostics go to stderr; stdout stays valid JSON/Markdown.

Common errors:

- 未设置 WEIBO_COOKIE 环境变量 — Weibo requested without a cookie.
- 未设置 ZHIHU_COOKIE / ZHIHU_X_ZSE_96 环境变量 — Zhihu requested without credentials.
- 知乎返回 401 — Zhihu cookie or x-zse-96 expired.
- HTTP 4xx/5xx — endpoint blocked or changed.
- 接口返回的不是有效 JSON / 未解析到热搜条目 — page or API structure changed.
- 网络请求失败：Timeout — retry with --retries or later.

## Limitations

- These are public web endpoints, not official APIs; structure and access rules can change.
- Rankings are real-time snapshots; do not present them as historical data.
- Respect each platform's terms, robots rules, and local law; keep request rates reasonable.
- Do not use for personal data collection, harassment, or commercial resale.

## Files

- scripts/hotsearch.py — CLI and all providers
- references/output-schema.md — output contract
- tests/ — offline parser tests
- NOTICE.md — upstream attribution
