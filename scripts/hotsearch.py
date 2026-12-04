#!/usr/bin/env python3
"""hotsearch: fetch Chinese hot-search lists for agent skills.

Providers:
  douyin   Douyin hot board (no cookie)
  baidu    Baidu realtime hot board (no cookie)
  toutiao  Toutiao hot board (no cookie)
  weibo    Weibo hot search (optional, requires WEIBO_COOKIE)

Only stdlib + requests. Stdout is JSON or Markdown; diagnostics go to stderr.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from html import unescape
from typing import Any
from urllib.parse import urljoin

import requests

CST = timezone(timedelta(hours=8))
REQUIRED_PLATFORMS = ["douyin", "baidu", "toutiao"]
OPTIONAL_PLATFORMS = ["zhihu", "weibo"]
ALL_PLATFORMS = REQUIRED_PLATFORMS + OPTIONAL_PLATFORMS

PLATFORM_LABELS = {
    "douyin": "抖音",
    "baidu": "百度",
    "toutiao": "今日头条",
    "zhihu": "知乎",
    "weibo": "微博",
}

DOUYIN_URL = (
    "https://www.douyin.com/aweme/v1/web/hot/search/list/"
    "?device_platform=webapp&aid=6383&channel=channel_pc_web&detail_list=1&source=6"
    "&pc_client_type=1&version_code=170400&version_name=17.4.0&cookie_enabled=true"
    "&screen_width=1440&screen_height=900&browser_language=en-US&browser_platform=MacIntel"
    "&browser_name=Chrome&browser_version=114.0.0.0&browser_online=true&engine_name=Blink"
    "&engine_version=114.0.0.0&os_name=Mac+OS&os_version=10.15.7&cpu_core_num=4"
    "&device_memory=8&platform=PC&downlink=1.5&effective_type=3g&round_trip_time=600"
)

BAIDU_URL = "https://top.baidu.com/api/board?platform=wise&tab=realtime"
TOUTIAO_URL = "https://www.toutiao.com/hot-event/hot-board/?origin=toutiao_pc"
ZHIHU_URL = "https://www.zhihu.com/api/v3/feed/topstory/hot-lists/total?limit=50&desktop=true"
WEIBO_URL = "https://s.weibo.com/top/summary?cate=realtimehot"

DOUYIN_HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "Accept-Encoding": "gzip, deflate",
    "Host": "www.douyin.com",
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.4 Safari/605.1.15"
    ),
    "Accept-Language": "zh-CN,zh-Hans;q=0.9",
    "Referer": "https://www.douyin.com/hot",
    "Connection": "keep-alive",
}

BAIDU_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/99.0.4844.51 Mobile Safari/537.36"
    ),
    "Host": "top.baidu.com",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "zh-CN,zh;q=0.9,en-US;q=0.8,en;q=0.7",
    "Referer": "https://top.baidu.com/board?tab=realtime",
}

TOUTIAO_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.4 Safari/605.1.15"
    ),
}

ZHIHU_HEADERS = {
    "Accept": "*/*",
    "Accept-Language": "zh-CN,zh-Hans;q=0.9",
    "Accept-Encoding": "gzip, deflate",
    "Host": "www.zhihu.com",
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.4 Safari/605.1.15"
    ),
    "Referer": "https://www.zhihu.com/hot",
    "Connection": "keep-alive",
    "x-ab-pb": "CgQnB/gMEgIAAA==",
    "x-requested-with": "fetch",
    "x-zst-81": "3_2.0aR_sn77yn6O92wOB8hPZn490EXtucRFqwHNMUrL8YunpELY0w6SmDggMgBgPD4S1hCS974e1DrNPAQLYlUefii_qr6kxELt0M4PGDwN8gGcYAupMWufIoLVqr4gxrRPOI0cY7HL8qun9g93mFukyigcmebS_FwOYPRP0E4rZUrN9DDom3hnynAUMnAVPF_PhaueTF8Lme9gKSq3_BBOG1UVmggHYFJefYqeYfhO_rTgBSMSMpGYLwqcGYDVfXUSTVHefr_xmBq399qX0jCgKNcr_cCSmi9xYvhoLeXx18qCYEw3Of0NLwuc8TUOpS8tMdCcGuCo8kCp_pbLf6hgO_JVKXwFY2JOLG7VCSXxYqrSBICL_5GxmOg_z6XVxqBLfMvxqYDuf3DOf6GLGhDHCbRxO0qLpTDXfbvxCSAH0BhCmJ4NmRBY8rJwB6MS124SqKuo_ywS8ACtBfqwC8XC9QA3KxCepuuCYXhLyWgNCuwYs",
    "x-zse-93": "101_3_3.0",
    "x-api-version": "3.0.76",
}

WEIBO_HEADERS = {
    "Accept": (
        "text/html,application/xhtml+xml,application/xml;q=0.9,"
        "image/avif,image/webp,image/apng,*/*;q=0.8"
    ),
    "Accept-Language": "zh-CN,zh;q=0.9",
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Referer": "https://s.weibo.com/",
}


class ProviderError(RuntimeError):
    """A provider-specific failure that should be reported, not crash the skill."""


def _to_int(value: Any) -> int | None:
    if value is None or value == "":
        return None
    try:
        return int(str(value).replace(",", "").strip())
    except (TypeError, ValueError):
        return None


def _iso_from_timestamp(value: Any) -> str | None:
    ts = _to_int(value)
    if ts is None:
        return None
    try:
        return datetime.fromtimestamp(ts, CST).isoformat(timespec="seconds")
    except (OverflowError, OSError, ValueError):
        return None


def _http_get(
    url: str,
    headers: dict[str, str],
    timeout: float,
    retries: int,
) -> requests.Response:
    last_error: Exception | None = None
    for attempt in range(retries + 1):
        try:
            response = requests.get(url, headers=headers, timeout=timeout)
            if response.status_code >= 500 and attempt < retries:
                time.sleep(1.0)
                continue
            if response.status_code != 200:
                raise ProviderError(f"HTTP {response.status_code}")
            return response
        except requests.RequestException as exc:
            last_error = exc
            if attempt < retries:
                time.sleep(1.0)
                continue
            raise ProviderError(f"网络请求失败：{exc.__class__.__name__}") from exc
    raise ProviderError(f"网络请求失败：{last_error.__class__.__name__ if last_error else 'unknown'}")


def _http_get_json(
    url: str,
    headers: dict[str, str],
    timeout: float,
    retries: int,
) -> dict[str, Any]:
    response = _http_get(url, headers, timeout, retries)
    try:
        data = response.json()
    except ValueError as exc:
        raise ProviderError("接口返回的不是有效 JSON") from exc
    if not isinstance(data, dict):
        raise ProviderError("接口返回结构不是对象")
    return data


def parse_douyin(data: dict[str, Any], limit: int = 20) -> list[dict[str, Any]]:
    word_list = (data.get("data") or {}).get("word_list")
    if not isinstance(word_list, list):
        raise ProviderError("抖音返回缺少 data.word_list")
    labels = {0: "", 1: "新", 3: "热", 5: "首发", 8: "独家"}
    items: list[dict[str, Any]] = []
    for row in word_list:
        if not isinstance(row, dict):
            continue
        title = str(row.get("word") or "").strip()
        if not title:
            continue
        position = row.get("position")
        rank = _to_int(position)
        label_value = row.get("label")
        if isinstance(label_value, str) and label_value.strip().isdigit():
            label_value = int(label_value.strip())
        if label_value is None:
            tags: list[str] = []
        else:
            label = labels.get(label_value, "未知")
            tags = [label] if label else []
        sentence_id = row.get("sentence_id")
        items.append(
            {
                "rank": rank,
                "title": title,
                "hot": _to_int(row.get("hot_value")),
                "url": f"https://www.douyin.com/hot/{sentence_id}" if sentence_id else "",
                "tags": tags,
                "published_at": _iso_from_timestamp(row.get("event_time")),
                "is_top": position is None,
            }
        )
        if len(items) >= limit:
            break
    return items


def _baidu_rows(data: dict[str, Any]) -> list[dict[str, Any]]:
    cards = (data.get("data") or {}).get("cards") or []
    if not cards or not isinstance(cards[0], dict):
        return []
    card = cards[0]
    top_rows = card.get("topContent") or []
    content = card.get("content") or []
    if not isinstance(content, list):
        content = []
    if content and isinstance(content[0], dict) and isinstance(content[0].get("content"), list):
        content = content[0]["content"]
    rows = list(top_rows) + list(content)
    return [row for row in rows if isinstance(row, dict)]


def parse_baidu(data: dict[str, Any], limit: int = 20) -> list[dict[str, Any]]:
    rows = _baidu_rows(data)
    items: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()
    for row in rows:
        title = str(row.get("query") or row.get("word") or "").strip()
        if not title:
            continue
        url = str(row.get("url") or "")
        key = (title, url)
        if key in seen:
            continue
        seen.add(key)
        tags: list[str] = []
        for key_name in ("newHotName", "labelTagName"):
            value = row.get(key_name)
            if value:
                tags.append(str(value))
        if not tags:
            hot_tag = str(row.get("hotTag") or "").strip()
            if hot_tag and hot_tag != "0":
                tags.append(hot_tag)
        rank = _to_int(row.get("index"))
        items.append(
            {
                "rank": rank,
                "title": title,
                "hot": _to_int(row.get("hotScore") or row.get("hotValue") or row.get("heat")),
                "url": url,
                "tags": tags,
                "published_at": None,
                "is_top": bool(row.get("isTop")),
            }
        )
        if len(items) >= limit:
            break
    return items


def parse_toutiao(data: dict[str, Any], limit: int = 20) -> list[dict[str, Any]]:
    rows = data.get("data")
    if not isinstance(rows, list):
        raise ProviderError("头条返回缺少 data 列表")
    items: list[dict[str, Any]] = []
    for index, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            continue
        title = str(row.get("Title") or "").strip()
        if not title:
            continue
        url = str(row.get("Url") or "")
        match = re.search(r"/trending/(\d+)", url)
        if match:
            url = f"https://www.toutiao.com/trending/{match.group(1)}/"
        tags: list[str] = []
        label = row.get("Label")
        if label:
            tags.append(str(label))
        categories = row.get("InterestCategory") or []
        if isinstance(categories, str):
            categories = [categories]
        if isinstance(categories, list):
            for category in categories:
                if category and str(category) not in tags:
                    tags.append(str(category))
        items.append(
            {
                "rank": index,
                "title": title,
                "hot": _to_int(row.get("HotValue")),
                "url": url,
                "tags": tags,
                "published_at": None,
                "is_top": False,
            }
        )
        if len(items) >= limit:
            break
    return items


def _zhihu_hot_value(text: Any) -> int | None:
    match = re.search(r"([\d.]+)\s*(万|亿)?", str(text or ""))
    if not match:
        return None
    try:
        value = float(match.group(1))
    except ValueError:
        return None
    unit = match.group(2)
    if unit == "万":
        value *= 10_000
    elif unit == "亿":
        value *= 100_000_000
    return int(value)


def parse_zhihu(data: dict[str, Any], limit: int = 20) -> list[dict[str, Any]]:
    rows = data.get("data")
    if not isinstance(rows, list):
        raise ProviderError("知乎返回缺少 data 列表")
    items: list[dict[str, Any]] = []
    for index, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            continue
        target = row.get("target") or {}
        if not isinstance(target, dict):
            continue
        title = str((target.get("title_area") or {}).get("text") or "").strip()
        if not title:
            continue
        excerpt = str((target.get("excerpt_area") or {}).get("text") or "").strip()
        link = str((target.get("link") or {}).get("url") or "").strip()
        if link.startswith("/"):
            link = "https://www.zhihu.com" + link
        metrics = str((target.get("metrics_area") or {}).get("text") or "").strip()
        feed_specific = row.get("feed_specific")
        answer_count = _to_int(feed_specific.get("answer_count")) if isinstance(feed_specific, dict) else None
        items.append(
            {
                "rank": index,
                "title": title,
                "hot": _zhihu_hot_value(metrics),
                "hot_text": metrics or None,
                "url": link,
                "tags": [],
                "published_at": None,
                "is_top": False,
                "answer_count": answer_count,
                "summary": excerpt or None,
            }
        )
        if len(items) >= limit:
            break
    return items


def _strip_tags(value: str) -> str:
    text = re.sub(r"<[^>]+>", "", value)
    return re.sub(r"\s+", " ", unescape(text)).strip()


def parse_weibo(html: str, limit: int = 20) -> list[dict[str, Any]]:
    rows = re.findall(r"<tr\b[^>]*>(.*?)</tr>", html, flags=re.S | re.I)
    items: list[dict[str, Any]] = []
    for row in rows:
        if "td-02" not in row:
            continue
        rank_match = re.search(
            r'<td[^>]*class="[^"]*\btd-01\b[^"]*"[^>]*>(.*?)</td>',
            row,
            flags=re.S | re.I,
        )
        rank_text = _strip_tags(rank_match.group(1)) if rank_match else ""
        rank = _to_int(rank_text)

        link_match = re.search(
            r'<td[^>]*class="[^"]*\btd-02\b[^"]*"[^>]*>(.*?)</td>',
            row,
            flags=re.S | re.I,
        )
        if not link_match:
            continue
        cell = link_match.group(1)
        anchor = re.search(r'<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>', cell, flags=re.S | re.I)
        if not anchor:
            continue
        href = unescape(anchor.group(1))
        title = _strip_tags(anchor.group(2))
        if not title:
            continue
        hot_match = re.search(r"<span[^>]*>(.*?)</span>", cell, flags=re.S | re.I)
        hot = _to_int(_strip_tags(hot_match.group(1))) if hot_match else None

        tag_match = re.search(
            r'<td[^>]*class="[^"]*\btd-03\b[^"]*"[^>]*>.*?<i[^>]*>(.*?)</i>',
            row,
            flags=re.S | re.I,
        )
        tag = _strip_tags(tag_match.group(1)) if tag_match else ""
        items.append(
            {
                "rank": rank,
                "title": title,
                "hot": hot,
                "url": urljoin("https://s.weibo.com", href),
                "tags": [tag] if tag else [],
                "published_at": None,
                "is_top": rank is None,
            }
        )
        if len(items) >= limit:
            break
    if not items:
        raise ProviderError("未解析到热搜条目，Cookie 可能失效或页面结构已变化")
    return items


def fetch_douyin(limit: int = 20, timeout: float = 15.0, retries: int = 1) -> list[dict[str, Any]]:
    return parse_douyin(_http_get_json(DOUYIN_URL, DOUYIN_HEADERS, timeout, retries), limit)


def fetch_baidu(limit: int = 20, timeout: float = 15.0, retries: int = 1) -> list[dict[str, Any]]:
    return parse_baidu(_http_get_json(BAIDU_URL, BAIDU_HEADERS, timeout, retries), limit)


def fetch_toutiao(limit: int = 20, timeout: float = 15.0, retries: int = 1) -> list[dict[str, Any]]:
    return parse_toutiao(_http_get_json(TOUTIAO_URL, TOUTIAO_HEADERS, timeout, retries), limit)


def fetch_zhihu(limit: int = 20, timeout: float = 15.0, retries: int = 1) -> list[dict[str, Any]]:
    cookie = os.environ.get("ZHIHU_COOKIE", "").strip()
    zse96 = os.environ.get("ZHIHU_X_ZSE_96", "").strip()
    missing = [name for name, value in (("ZHIHU_COOKIE", cookie), ("ZHIHU_X_ZSE_96", zse96)) if not value]
    if missing:
        raise ProviderError("未设置 " + " / ".join(missing) + " 环境变量")
    headers = dict(ZHIHU_HEADERS)
    headers["Cookie"] = cookie
    headers["x-zse-96"] = zse96
    try:
        response = _http_get(ZHIHU_URL, headers, timeout, retries)
    except ProviderError as exc:
        if str(exc) == "HTTP 401":
            raise ProviderError("知乎返回 401，请更新 ZHIHU_COOKIE / ZHIHU_X_ZSE_96") from exc
        raise
    try:
        data = response.json()
    except ValueError as exc:
        raise ProviderError("知乎返回的不是有效 JSON") from exc
    if not isinstance(data, dict):
        raise ProviderError("知乎返回结构不是对象")
    return parse_zhihu(data, limit)


def fetch_weibo(limit: int = 20, timeout: float = 15.0, retries: int = 1) -> list[dict[str, Any]]:
    cookie = os.environ.get("WEIBO_COOKIE", "").strip()
    if not cookie:
        raise ProviderError("未设置 WEIBO_COOKIE 环境变量")
    headers = dict(WEIBO_HEADERS)
    headers["Cookie"] = cookie
    response = _http_get(WEIBO_URL, headers, timeout, retries)
    return parse_weibo(response.text, limit)


FETCHERS = {
    "douyin": fetch_douyin,
    "baidu": fetch_baidu,
    "toutiao": fetch_toutiao,
    "zhihu": fetch_zhihu,
    "weibo": fetch_weibo,
}


def parse_platforms(value: str) -> list[str]:
    tokens = [token.strip().lower() for token in value.split(",") if token.strip()]
    if not tokens:
        raise argparse.ArgumentTypeError("至少选择一个平台")
    selected: list[str] = []
    for token in tokens:
        if token == "all":
            candidates = REQUIRED_PLATFORMS
        elif token in ALL_PLATFORMS:
            candidates = [token]
        else:
            raise argparse.ArgumentTypeError(f"未知平台：{token}")
        for candidate in candidates:
            if candidate not in selected:
                selected.append(candidate)
    return selected


def _positive_int(value: str) -> int:
    number = int(value)
    if number < 1 or number > 50:
        raise argparse.ArgumentTypeError("--limit 必须在 1 到 50 之间")
    return number


def _non_negative_int(value: str) -> int:
    number = int(value)
    if number < 0 or number > 3:
        raise argparse.ArgumentTypeError("--retries 必须在 0 到 3 之间")
    return number


def _positive_float(value: str) -> float:
    number = float(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("--timeout 必须大于 0")
    return number


def render_markdown(payload: dict[str, Any]) -> str:
    lines = [
        "# 热搜简报",
        "",
        f"抓取时间：{payload['fetched_at']}",
        "",
    ]
    for result in payload["results"]:
        label = PLATFORM_LABELS.get(result["platform"], result["platform"])
        if not result["ok"]:
            lines.extend([f"## {label}（失败）", "", f"- {result['error']}", ""])
            continue
        lines.extend([f"## {label}", ""])
        for item in result["items"]:
            rank = item.get("rank")
            prefix = f"{rank}. " if rank is not None else "置顶 "
            title = item.get("title") or ""
            url = item.get("url") or ""
            extra: list[str] = []
            if item.get("hot") is not None:
                extra.append(f"热度 {item['hot']}")
            if item.get("published_at"):
                extra.append(item["published_at"])
            if item.get("tags"):
                extra.append(" / ".join(item["tags"]))
            suffix = f"（{'；'.join(extra)}）" if extra else ""
            lines.append(f"- {prefix}[{title}]({url}){suffix}" if url else f"- {prefix}{title}{suffix}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="hotsearch",
        description="抓取抖音、百度、头条热榜；知乎 / 微博为可选鉴权源。",
    )
    parser.add_argument(
        "--platform",
        type=parse_platforms,
        default=REQUIRED_PLATFORMS,
        help="平台：douyin,baidu,toutiao,zhihu,weibo,all（all=三个免鉴权源；知乎/微博需显式指定）",
    )
    parser.add_argument("--limit", type=_positive_int, default=20, help="每个平台条数，1-50，默认 20")
    parser.add_argument("--format", choices=["json", "markdown"], default="json", help="输出格式")
    parser.add_argument("--timeout", type=_positive_float, default=15.0, help="单次请求超时秒数")
    parser.add_argument("--retries", type=_non_negative_int, default=1, help="失败重试次数，0-3")
    parser.add_argument("--output", help="写入文件；不传则输出到 stdout")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8")
            except Exception:
                pass

    fetched_at = datetime.now(CST).isoformat(timespec="seconds")
    results: list[dict[str, Any]] = []
    for platform in args.platform:
        fetcher = FETCHERS[platform]
        try:
            items = fetcher(limit=args.limit, timeout=args.timeout, retries=args.retries)
            if not items:
                raise ProviderError("未获取到条目")
            results.append(
                {"platform": platform, "ok": True, "count": len(items), "items": items}
            )
        except ProviderError as exc:
            message = str(exc)
            results.append({"platform": platform, "ok": False, "error": message})
            print(f"[warn] {platform}: {message}", file=sys.stderr)
        except Exception as exc:  # keep one provider from crashing the skill
            message = f"{exc.__class__.__name__}: {exc}"
            results.append({"platform": platform, "ok": False, "error": message})
            print(f"[warn] {platform}: {message}", file=sys.stderr)

    payload = {
        "fetched_at": fetched_at,
        "requested": args.platform,
        "results": results,
    }
    text = (
        json.dumps(payload, ensure_ascii=False, indent=2)
        if args.format == "json"
        else render_markdown(payload)
    )
    if args.output:
        try:
            with open(args.output, "w", encoding="utf-8") as handle:
                handle.write(text)
                if not text.endswith("\n"):
                    handle.write("\n")
        except OSError as exc:
            print(f"[error] 写入失败：{exc}", file=sys.stderr)
            return 1
        print(f"已写入 {args.output}", file=sys.stderr)
    else:
        print(text)

    return 0 if any(result["ok"] for result in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
