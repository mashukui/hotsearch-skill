# Output schema

Default output is a JSON object. Markdown output is a human-readable rendering of the same data.

## Top level

| Field | Type | Meaning |
|---|---|---|
| fetched_at | string | ISO 8601 timestamp in Asia/Shanghai, when the run started |
| requested | string[] | Platforms requested, in order |
| results | object[] | One result per requested platform, in order |

## results[]

| Field | Type | Meaning |
|---|---|---|
| platform | string | douyin, baidu, toutiao, zhihu, or weibo |
| ok | boolean | Whether this provider returned at least one item |
| count | integer | Present when ok is true; number of items |
| items | object[] | Present when ok is true |
| error | string | Present when ok is false; short safe message |

## items[]

| Field | Type | Meaning |
|---|---|---|
| rank | integer or null | Platform rank; null for a pinned/top item |
| title | string | Hot-search title |
| hot | integer or null | Heat value if the platform provides one |
| url | string | Detail link; empty string if unavailable |
| tags | string[] | Labels such as 新, 热, 首发, 独家, or platform category codes |
| published_at | string or null | ISO 8601 time in Asia/Shanghai when available |
| is_top | boolean | True for pinned/top items with no rank |
| hot_text | string or null | Raw heat text when provided (Zhihu, e.g. 2107 万热度) |
| answer_count | integer or null | Answer count (Zhihu only) |
| summary | string or null | Topic summary/excerpt (Zhihu only) |

## Ordering

Items keep the platform's own order. Do not re-rank or sort unless the user asks.

## Limits

--limit applies per platform, 1 to 50.

- Douyin: about 51 entries.
- Baidu: about 51 entries.
- Toutiao: 50 entries.
- Zhihu: 50 entries.
- Weibo: about 50 entries.

## Platform selection

`--platform all` means douyin, baidu, and toutiao only. Zhihu and Weibo are optional and must be requested explicitly, because both require credentials.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | At least one requested provider succeeded; check results for partial failures |
| 1 | Every requested provider failed |

## Error examples

~~~json
{
  "platform": "weibo",
  "ok": false,
  "error": "未设置 WEIBO_COOKIE 环境变量"
}
~~~

~~~json
{
  "platform": "zhihu",
  "ok": false,
  "error": "未设置 ZHIHU_COOKIE / ZHIHU_X_ZSE_96 环境变量"
}
~~~

~~~json
{
  "platform": "toutiao",
  "ok": false,
  "error": "网络请求失败：ReadTimeout"
}
~~~

Errors are intentionally short and never include cookies or request headers.

## Markdown output

Markdown output includes one section per platform. Failed platforms are rendered as “平台（失败）” with the error. Ranked items use “1.”, pinned items use “置顶”.
