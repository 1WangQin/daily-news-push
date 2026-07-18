# 每日新闻推送

每天早上 8:03 自动抓取国内外新闻，翻译成中文后推送到微信。

## 架构

```
GitHub Actions (每天 8:03 UTC+8)
    ↓
daily_news_push.py (纯 Python，零 Token)
    ↓
新浪/腾讯/IT之家/东方财富 免费 API
    ↓
PushPlus → 个人微信
```

## 文件说明

- `daily_news_push.py` - 核心推送脚本
- `.github/workflows/daily-news-push.yml` - GitHub Actions 定时触发
- `.claude/skills/daily-news-push.md` - Claude Code Skill 定义（手动触发用）
- `.claude/news-push-config.json` - PushPlus token 配置

## 设置方法

1. Fork 此仓库
2. 在 Settings → Secrets and variables → Actions 中添加 secret：
   - 名称：`PUSHPLUS_TOKEN`
   - 值：你的 PushPlus token
3. GitHub Actions 会每天自动运行

## 手动触发

在 Actions 页面点击 "Daily News Push" → "Run workflow"

## 新闻类别

- 🇨🇳 国内要闻（新浪/腾讯）
- 🌍 国际要闻（新浪国际/环球网）
- 💻 科技动态（IT之家/新浪科技）
- 💰 财经资讯（新浪财经/东方财富）
