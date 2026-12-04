import json
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import hotsearch  # noqa: E402


def fixture(name: str) -> Path:
    return Path(__file__).resolve().parent / "fixtures" / name


class DouyinTests(unittest.TestCase):
    def test_parse_top_and_ranked_items(self):
        data = json.loads(fixture("douyin.json").read_text(encoding="utf-8"))
        items = hotsearch.parse_douyin(data, limit=10)
        self.assertEqual(len(items), 3)
        self.assertIsNone(items[0]["rank"])
        self.assertTrue(items[0]["is_top"])
        self.assertEqual(items[0]["tags"], [])
        self.assertEqual(items[1]["rank"], 1)
        self.assertEqual(items[1]["hot"], 12345)
        self.assertEqual(items[1]["tags"], ["热"])
        self.assertTrue(items[1]["published_at"].endswith("+08:00"))
        self.assertEqual(items[2]["hot"], 6789)
        self.assertEqual(items[2]["tags"], ["独家"])

    def test_limit(self):
        data = json.loads(fixture("douyin.json").read_text(encoding="utf-8"))
        self.assertEqual(len(hotsearch.parse_douyin(data, limit=2)), 2)

    def test_string_label(self):
        data = {"data": {"word_list": [{"position": 1, "word": "话题", "label": "3"}]}}
        items = hotsearch.parse_douyin(data, limit=1)
        self.assertEqual(items[0]["tags"], ["热"])

    def test_missing_word_list(self):
        with self.assertRaises(hotsearch.ProviderError):
            hotsearch.parse_douyin({"data": {}})


class BaiduTests(unittest.TestCase):
    def test_nested_content(self):
        data = json.loads(fixture("baidu.json").read_text(encoding="utf-8"))
        items = hotsearch.parse_baidu(data, limit=10)
        self.assertEqual(len(items), 3)
        self.assertIsNone(items[0]["rank"])
        self.assertTrue(items[0]["is_top"])
        self.assertEqual(items[1]["rank"], 1)
        self.assertEqual(items[1]["tags"], ["热", "国内"])
        self.assertIsNone(items[1]["hot"])
        self.assertEqual(items[2]["tags"], ["3"])

    def test_old_top_content_shape(self):
        data = {
            "data": {
                "cards": [
                    {
                        "topContent": [{"isTop": True, "word": "置顶", "url": "https://x/1"}],
                        "content": [{"isTop": False, "index": 1, "word": "新闻", "url": "https://x/2"}],
                    }
                ]
            }
        }
        items = hotsearch.parse_baidu(data, limit=10)
        self.assertEqual([item["title"] for item in items], ["置顶", "新闻"])
        self.assertTrue(items[0]["is_top"])
        self.assertEqual(items[1]["rank"], 1)

    def test_empty_payload(self):
        self.assertEqual(hotsearch.parse_baidu({"data": {}}), [])


class ToutiaoTests(unittest.TestCase):
    def test_normalize_urls_and_tags(self):
        data = json.loads(fixture("toutiao.json").read_text(encoding="utf-8"))
        items = hotsearch.parse_toutiao(data, limit=10)
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0]["rank"], 1)
        self.assertEqual(items[0]["hot"], 123456)
        self.assertEqual(items[0]["url"], "https://www.toutiao.com/trending/123/")
        self.assertEqual(items[0]["tags"], ["新", "society", "news"])
        self.assertEqual(items[1]["hot"], 7890)
        self.assertEqual(items[1]["url"], "https://www.toutiao.com/article/999")

    def test_missing_data(self):
        with self.assertRaises(hotsearch.ProviderError):
            hotsearch.parse_toutiao({"data": None})


class WeiboTests(unittest.TestCase):
    def test_parse_rows(self):
        html = fixture("weibo.html").read_text(encoding="utf-8")
        items = hotsearch.parse_weibo(html, limit=10)
        self.assertEqual(len(items), 2)
        self.assertIsNone(items[0]["rank"])
        self.assertTrue(items[0]["is_top"])
        self.assertEqual(items[0]["tags"], ["沸"])
        self.assertEqual(items[1]["rank"], 1)
        self.assertEqual(items[1]["hot"], 123456)
        self.assertEqual(items[1]["url"], "https://s.weibo.com/weibo?q=%23%E8%AF%9D%E9%A2%98%23")

    def test_login_page_raises(self):
        with self.assertRaises(hotsearch.ProviderError):
            hotsearch.parse_weibo("<html>请登录</html>")

    def test_cookie_required(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(hotsearch.ProviderError) as ctx:
                hotsearch.fetch_weibo(limit=1)
        self.assertIn("WEIBO_COOKIE", str(ctx.exception))


class ZhihuTests(unittest.TestCase):
    def test_parse_items(self):
        data = json.loads(fixture("zhihu.json").read_text(encoding="utf-8"))
        items = hotsearch.parse_zhihu(data, limit=10)
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0]["rank"], 1)
        self.assertEqual(items[0]["hot"], 21070000)
        self.assertEqual(items[0]["hot_text"], "2107 万热度")
        self.assertEqual(items[0]["answer_count"], 600)
        self.assertEqual(items[0]["summary"], "摘要一")
        self.assertEqual(items[1]["hot"], 120000000)
        self.assertEqual(items[1]["answer_count"], 188)
        self.assertEqual(items[1]["url"], "https://www.zhihu.com/question/2")

    def test_limit(self):
        data = json.loads(fixture("zhihu.json").read_text(encoding="utf-8"))
        self.assertEqual(len(hotsearch.parse_zhihu(data, limit=1)), 1)

    def test_missing_data(self):
        with self.assertRaises(hotsearch.ProviderError):
            hotsearch.parse_zhihu({"data": None})

    def test_credentials_required(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(hotsearch.ProviderError) as ctx:
                hotsearch.fetch_zhihu(limit=1)
        message = str(ctx.exception)
        self.assertIn("ZHIHU_COOKIE", message)
        self.assertIn("ZHIHU_X_ZSE_96", message)

class CliTests(unittest.TestCase):
    def test_parse_platforms_all(self):
        self.assertEqual(hotsearch.parse_platforms("all"), ["douyin", "baidu", "toutiao"])



    def test_parse_platforms_explicit_weibo(self):
        self.assertEqual(
            hotsearch.parse_platforms("all,weibo"),
            ["douyin", "baidu", "toutiao", "weibo"],
        )

    def test_parse_platforms_explicit_zhihu(self):
        self.assertEqual(
            hotsearch.parse_platforms("all,zhihu"),
            ["douyin", "baidu", "toutiao", "zhihu"],
        )

    def test_parse_platforms_rejects_unknown(self):
        with self.assertRaises(Exception):
            hotsearch.parse_platforms("douyin,nope")

    def test_markdown_contains_failure(self):
        payload = {
            "fetched_at": "2026-12-01T16:00:00+08:00",
            "requested": ["douyin", "weibo"],
            "results": [
                {
                    "platform": "douyin",
                    "ok": True,
                    "count": 1,
                    "items": [
                        {
                            "rank": 1,
                            "title": "话题",
                            "hot": 123,
                            "url": "https://example.com/1",
                            "tags": ["热"],
                            "published_at": None,
                            "is_top": False,
                        }
                    ],
                },
                {"platform": "weibo", "ok": False, "error": "未设置 WEIBO_COOKIE 环境变量"},
            ],
        }
        text = hotsearch.render_markdown(payload)
        self.assertIn("## 抖音", text)
        self.assertIn("## 微博（失败）", text)
        self.assertIn("未设置 WEIBO_COOKIE", text)


if __name__ == "__main__":
    unittest.main()
