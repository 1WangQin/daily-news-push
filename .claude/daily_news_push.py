# -*- coding: utf-8 -*-
"""
每日新闻推送 - 独立 Python 脚本 v3
使用多个国内可稳定访问的免费 API 获取新闻
PushPlus 推送到个人微信 - 完全零 Token 消耗
"""

import json
import sys
import urllib.request
import re
import html as html_mod
import ssl
import random
from datetime import datetime

# Windows 终端 UTF-8 修复
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except:
        pass

# ====================== 配置 ======================
# 优先使用环境变量（GitHub Actions），否则用本地配置
import os
PUSHPLUS_TOKEN = os.environ.get("PUSHPLUS_TOKEN") or "6b94e3a683824935bf804949ba41c821"
NEWS_PER_CAT = 3

ssl_ctx = ssl.create_default_context()
ssl_ctx.check_hostname = False
ssl_ctx.verify_mode = ssl.CERT_NONE

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"


def fetch(url, timeout=15, json_decode=True):
    """HTTP GET, 返回解析后的 JSON 或原始文本"""
    try:
        req = urllib.request.Request(url, headers={
            "User-Agent": UA,
            "Accept": "application/json",
        })
        resp = urllib.request.urlopen(req, timeout=timeout, context=ssl_ctx)
        raw = resp.read().decode("utf-8", errors="ignore")
        return json.loads(raw) if json_decode else raw
    except Exception as e:
        print(f"  ⚠ {url[:50]}... → {e}")
        return None


def strip_html(text):
    if not text:
        return ""
    text = re.sub(r"<[^>]+>", "", text)
    text = html_mod.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def dedupe(items):
    seen = set()
    out = []
    for item in items:
        key = item["title"][:40]
        if key not in seen:
            seen.add(key)
            out.append(item)
    return out


# ==================== 新闻源 ====================

def tencent_headlines():
    """腾讯新闻 - 要闻"""
    items = []
    # 腾讯新闻 API (国内稳定)
    urls = [
        "https://i.news.qq.com/trpc.qqnews_web.kv_srv.kv_srv_http_proxy/list?sub_srv_id=top&srv_id=pc&offset=0&limit=20&strategy=1&ext={%22pool%22:[%22top%22],%22is_filter%22:10,%22check_type%22:true}",
    ]
    for url in urls:
        data = fetch(url)
        if not data:
            continue
        try:
            news_list = data.get("data", {}).get("list", [])
            for n in news_list:
                title = strip_html(n.get("title", ""))
                digest = strip_html(n.get("abstract", "") or n.get("intro", ""))
                source = n.get("source", "") or n.get("media_name", "") or "腾讯新闻"
                if title and len(title) >= 6:
                    items.append({"title": title, "desc": digest[:100] if digest else "", "source": source})
        except Exception as e:
            print(f"  腾讯解析失败: {e}")
        if items:
            break
    return items


def sina_news():
    """新浪新闻"""
    items = []
    url = "https://feed.mix.sina.com.cn/api/roll/get?pageid=153&lid=2509&k=&num=20&page=1"
    data = fetch(url)
    if data:
        try:
            for n in data.get("result", {}).get("data", []):
                title = strip_html(n.get("title", ""))
                intro = strip_html(n.get("intro", ""))
                source = n.get("source", "") or "新浪新闻"
                if title and len(title) >= 6:
                    items.append({"title": title, "desc": intro[:100] if intro else "", "source": source})
        except:
            pass
    return items


def world_news():
    """国际新闻 - 新浪"""
    items = []
    url = "https://feed.mix.sina.com.cn/api/roll/get?pageid=153&lid=2513&k=&num=20&page=1"
    data = fetch(url)
    if data:
        try:
            for n in data.get("result", {}).get("data", []):
                title = strip_html(n.get("title", ""))
                intro = strip_html(n.get("intro", ""))
                source = n.get("source", "") or "新浪国际"
                if title and len(title) >= 6:
                    items.append({"title": title, "desc": intro[:100] if intro else "", "source": source})
        except:
            pass

    # 备用：环球网
    if len(items) < 5:
        url2 = "https://feed.mix.sina.com.cn/api/roll/get?pageid=153&lid=2515&k=&num=20&page=1"
        data2 = fetch(url2)
        if data2:
            try:
                for n in data2.get("result", {}).get("data", []):
                    title = strip_html(n.get("title", ""))
                    if title and len(title) >= 6:
                        items.append({"title": title, "desc": strip_html(n.get("intro", ""))[:100], "source": n.get("source", "") or "环球网"})
            except:
                pass
    return items


def tech_news():
    """科技新闻 - 新浪 + IT之家"""
    items = []
    # 新浪科技
    url = "https://feed.mix.sina.com.cn/api/roll/get?pageid=153&lid=2510&k=&num=20&page=1"
    data = fetch(url)
    if data:
        try:
            for n in data.get("result", {}).get("data", []):
                title = strip_html(n.get("title", ""))
                intro = strip_html(n.get("intro", ""))
                source = n.get("source", "") or "新浪科技"
                if title and len(title) >= 6:
                    items.append({"title": title, "desc": intro[:100] if intro else "", "source": source})
        except:
            pass

    # IT之家
    if len(items) < 8:
        ithome = fetch("https://m.ithome.com/api/news/newslistpageget?type=0&page=1")
        if ithome:
            try:
                for n in ithome.get("data", []):
                    title = strip_html(n.get("title", ""))
                    desc = strip_html(n.get("description", "") or n.get("summary", ""))
                    if title and len(title) >= 6:
                        items.append({"title": title, "desc": desc[:100] if desc else "", "source": "IT之家"})
            except:
                pass
    return items


def finance_news():
    """财经新闻"""
    items = []
    # 新浪财经
    url = "https://feed.mix.sina.com.cn/api/roll/get?pageid=153&lid=2516&k=&num=20&page=1"
    data = fetch(url)
    if data:
        try:
            for n in data.get("result", {}).get("data", []):
                title = strip_html(n.get("title", ""))
                intro = strip_html(n.get("intro", ""))
                source = n.get("source", "") or "新浪财经"
                if title and len(title) >= 6:
                    items.append({"title": title, "desc": intro[:100] if intro else "", "source": source})
        except:
            pass

    # 东方财富热点
    if len(items) < 8:
        dfcfw = fetch("https://push2.eastmoney.com/api/qt/clist/get?fid=f3&po=1&pz=20&pn=1&np=1&fltt=2&invt=2&fs=m:0+t:6+f:!2,m:0+t:13+f:!2,m:0+t:80+f:!2,m:1+t:2+f:!2,m:1+t:23+f:!2,m:0+t:7+f:!2,m:1+t:3+f:!2&fields=f12,f14,f3,f2,f4,f15,f16,f17,f18")
        if dfcfw:
            try:
                for n in dfcfw.get("data", {}).get("diff", []):
                    title = n.get("f14", "")
                    pct = n.get("f3", 0)
                    if title and isinstance(pct, (int, float)) and abs(pct) > 2:
                        updown = "涨" if pct > 0 else "跌"
                        items.append({
                            "title": f"{title} {updown}{abs(pct):.1f}%",
                            "desc": "",
                            "source": "东方财富"
                        })
            except:
                pass
    return items


def fetch_all():
    """按类别获取新闻"""
    fetchers = [
        ("国内要闻", [tencent_headlines, sina_news]),
        ("国际要闻", [world_news]),
        ("科技动态", [tech_news]),
        ("财经资讯", [finance_news]),
    ]

    all_news = {}
    for cat, funcs in fetchers:
        print(f"📡 获取 {cat}...")
        items = []
        for fn in funcs:
            result = fn()
            if result is None or not result:
                continue
            items.extend(result)
        all_news[cat] = dedupe(items)
        print(f"  ✅ {cat}: {len(all_news[cat])} 条")
    return all_news


def build_html(all_news, date_str):
    emoji = {"国内要闻": "🇨🇳", "国际要闻": "🌍", "科技动态": "💻", "财经资讯": "💰"}

    parts = [
        "<h2>📰 每日新闻速递</h2>",
        f"<p><b>{date_str}</b></p>",
        "<hr/>"
    ]

    for cat in ["国内要闻", "国际要闻", "科技动态", "财经资讯"]:
        e = emoji.get(cat, "")
        items = all_news.get(cat, [])[:NEWS_PER_CAT]
        parts.append(f"<h3>{e} {cat}</h3>")
        if not items:
            parts.append("<p style='color:gray;'>暂无数据</p>")
            continue
        parts.append("<ol>")
        for item in items:
            parts.append(f"<li><b>{item['title']}</b>")
            if item.get("desc"):
                parts.append(f"<br/>{item['desc']}")
            if item.get("source"):
                parts.append(f"<br/>📎 {item['source']}")
            parts.append("</li>")
        parts.append("</ol>")

    parts.append("<hr/>")
    parts.append("<p style='color:gray;font-size:12px;'>🤖 自动推送 · 零Token · 来源：腾讯/新浪/IT之家/东方财富</p>")
    return "\n".join(parts)


def push(title, content):
    payload = {"token": PUSHPLUS_TOKEN, "title": title, "content": content, "template": "html"}
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        "http://www.pushplus.plus/send", data=data,
        headers={"Content-Type": "application/json; charset=utf-8"}
    )
    try:
        resp = urllib.request.urlopen(req, timeout=15)
        result = json.loads(resp.read().decode("utf-8"))
        return result.get("code") == 200, result
    except Exception as e:
        return False, str(e)


def main():
    print("=" * 50)
    print("  每日新闻推送脚本 v3")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 50)

    all_news = fetch_all()
    total = sum(len(v) for v in all_news.values())
    print(f"\n📊 共 {total} 条")

    if total == 0:
        print("❌ 无新闻")
        return

    today = datetime.now()
    wd = ["周一","周二","周三","周四","周五","周六","周日"]
    date_str = f"{today.strftime('%Y年%m月%d日')} {wd[today.weekday()]}"
    title = f"📰 每日新闻速递 - {date_str}"

    print("📝 构建推送...")
    content = build_html(all_news, date_str)

    print("📤 推送...")
    ok, res = push(title, content)
    print("✅ 成功！" if ok else f"❌ 失败: {res}")


if __name__ == "__main__":
    main()
