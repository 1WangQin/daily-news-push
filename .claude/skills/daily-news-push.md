# Daily News Push Skill

每日自动抓取国内外重要新闻，翻译成中文后通过 PushPlus 推送到个人微信。

## 触发条件
- 用户说「推送新闻」「每日新闻」「新闻推送」「今天有什么新闻」
- 定时任务自动触发（每天定时执行）

## 操作步骤

### 1. 检查配置
- 从配置文件 `.claude/news-push-config.json` 中读取 PushPlus token
- 若未配置（token 为占位符），引导用户：
  1. 微信扫描二维码或搜索公众号 **「PushPlus」** 并关注
  2. 进入公众号 → 底部菜单「个人中心」→ 复制你的 **token**
  3. 将 token 填入 `.claude/news-push-config.json`
- PushPlus 免费额度：每日 200 条消息，完全够用

### 2. 获取新闻
使用 WebSearch 工具**并行搜索**以下类别的新闻：

- **国内要闻**（3-4条）：搜索 "今日国内重要新闻"
- **国际要闻**（3-4条）：搜索 "today important world news"（**需翻译成中文**）
- **科技动态**（2-3条）：搜索 "今日科技热点新闻"
- **财经资讯**（2-3条）：搜索 "今日财经重要新闻"

### 3. 处理和翻译
- **所有国际新闻必须翻译成中文**（标题 + 摘要）
- 国内新闻保持原样
- 每则新闻提取：**标题**、**摘要**（50-100字）、**来源**
- 去重：相同主题的新闻只保留一条；移除纯广告/软文

### 4. 格式化推送内容
使用 HTML 格式（PushPlus 支持 `html` 模板渲染效果最佳）：

```html
<h2>📰 每日新闻速递</h2>
<p><b>2026年7月18日 周五</b></p>

<h3>🇨🇳 国内要闻</h3>
<ol>
  <li><b>新闻标题</b><br/>摘要内容（50-100字）<br/>📎 来源</li>
  ...
</ol>

<h3>🌍 国际要闻</h3>
<ol>
  <li><b>翻译后的中文标题</b><br/>翻译后的中文摘要<br/>📎 来源</li>
  ...
</ol>

<h3>💻 科技动态</h3>
<ol>
  <li><b>新闻标题</b><br/>摘要内容<br/>📎 来源</li>
  ...
</ol>

<h3>💰 财经资讯</h3>
<ol>
  <li><b>新闻标题</b><br/>摘要内容<br/>📎 来源</li>
  ...
</ol>

<hr/>
<p style="color:gray;font-size:12px">🤖 由 Claude AI 自动整理 · 每天推送</p>
```

### 5. 发送到微信
**重要：必须通过 Python 脚本发送，不能用 curl！** Windows 下 curl 会导致中文乱码（控制台编码问题）。

正确做法：将 payload 写入 Python 脚本并用 UTF-8 编码发送：

```python
# -*- coding: utf-8 -*-
import json, urllib.request

TOKEN = "6b94e3a683824935bf804949ba41c821"
title = "📰 每日新闻速递 - 日期"
content = """<完整HTML内容>"""

payload = {"token": TOKEN, "title": title, "content": content, "template": "html"}
data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
req = urllib.request.Request(
    "http://www.pushplus.plus/send",
    data=data,
    headers={"Content-Type": "application/json; charset=utf-8"}
)
resp = urllib.request.urlopen(req)
result = resp.read().decode("utf-8")
print(result[:200])  # 显示前200字符验证成功
```

- 文件保存为 `.claude/push_news.py`
- 执行：`python .claude/push_news.py`
- API 返回 `{"code":200,...}` 即成功
- 不要检查 print 输出是否为乱码——只要 `"code":200` 就表示推送成功

### 6. 确认结果
- 检查 API 返回的 code 是否为 200
- 告知用户是否推送成功
- 如果失败，检查 token 是否有效

## PushPlus Token 获取指南

1. 微信搜索公众号 **「PushPlus」** 或访问 [pushplus.plus](http://www.pushplus.plus)
2. 关注公众号后，点击底部 **「个人中心」**
3. 页面中会显示你的专属 **token**（一串字母数字组合）
4. 将 token 复制填入本项目 `.claude/news-push-config.json` 的 `pushplus_token` 字段

> 🔐 **token 安全提醒**：token 等同于你的推送权限，不要分享给他人，不要上传到公开仓库。

## 定时任务设置

使用 CronCreate 设置每天定时推送：

- Cron 表达式：`3 8 * * *`（每天早上 8:03，避开准点拥堵）
- 任务 prompt: "推送每日新闻到微信"
- 设置 `durable: true` 使任务持久化到磁盘，重启后依然生效
