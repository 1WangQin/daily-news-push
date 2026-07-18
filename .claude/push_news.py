# -*- coding: utf-8 -*-
import json
import urllib.request

TOKEN = "6b94e3a683824935bf804949ba41c821"

title = "📰 每日新闻速递 - 2026年7月18日 周六"

content = """<h2>📰 每日新闻速递</h2>
<p><b>2026年7月18日 周六</b></p>
<hr/>

<h3>🇨🇳 国内要闻</h3>
<ol>
<li><b>习近平出席2026世界人工智能大会开幕式</b><br/>
2026世界人工智能大会暨人工智能全球治理高级别会议在上海开幕，习近平出席并发表讲话，强调人工智能发展应当以人为本、智能向善，推动全球AI治理迈向新阶段。<br/>
📎 央视新闻 / 新华社</li>

<li><b>重庆发生山体垮塌，应急管理部部长赶赴现场</b><br/>
重庆市某地发生山体垮塌灾害，应急管理部已派出工作组，部长赶赴现场指导救援处置工作，目前救援力量已集结展开搜救。<br/>
📎 界面新闻</li>

<li><b>发改委宣布成品油价格上调</b><br/>
国家发改委宣布自7月18日起上调国内成品油价格，汽油、柴油价格每吨分别提高，系近期国际油价持续走高的传导。<br/>
📎 新华财经</li>
</ol>

<h3>🌍 国际要闻</h3>
<ol>
<li><b>联合国秘书长呼吁全球禁止"杀人机器人"</b><br/>
联合国秘书长在日内瓦举行的首届联合国全球AI治理对话会上，呼吁国际社会制定具有法律约束力的条约，禁止开发和使用致命性自主武器系统。<br/>
📎 UN News</li>

<li><b>俄乌互相发动空袭，造成至少10人死亡</b><br/>
俄罗斯和乌克兰在过去24小时内互相发动空袭，分别打击对方城市和能源设施，共造成至少10名平民死亡、多人受伤。<br/>
📎 Vietnam.vn</li>

<li><b>墨西哥发生7.4级强烈地震</b><br/>
墨西哥南部太平洋沿岸发生7.4级地震，震源深度约30公里，首都墨西哥城有强烈震感，目前暂无大规模伤亡报告，海啸预警已发布。<br/>
📎 Vietnam.vn</li>

<li><b>首届联合国全球AI治理对话会在日内瓦开幕</b><br/>
来自190多个国家的代表齐聚日内瓦，讨论人工智能的全球治理框架，关注AI安全、公平获取与伦理规范等核心议题。<br/>
📎 Qazinform</li>
</ol>

<h3>💻 科技动态</h3>
<ol>
<li><b>2026世界人工智能大会开幕，300余款产品全球首发</b><br/>
大会展览面积首次突破10万平方米，多项AI首发首秀集中亮相，涵盖大模型、人形机器人、自动驾驶等前沿领域。<br/>
📎 科技日报 / 央视新闻</li>

<li><b>Meta拟向Anthropic出租算力，交易价值或达100亿美元</b><br/>
据外媒报道，Meta正与Anthropic洽谈大规模算力租赁合作，交易价值可能高达100亿美元，反映AI算力争夺战持续升温。<br/>
📎 星岛日报</li>

<li><b>美芯片股集体大跌，中概股逆势反弹</b><br/>
受全球贸易政策不确定性影响，美国芯片股遭遇抛售，费城半导体指数创近期新低；与此同时中概股表现强势，多只AI概念股大幅上涨。<br/>
📎 网易</li>
</ol>

<h3>💰 财经资讯</h3>
<ol>
<li><b>A股迎多个利好信号，市场情绪回暖</b><br/>
近期政策和资金面多重利好叠加，包括流动性宽松预期、外资回流、企业盈利改善等，A股三大指数连续回升。<br/>
📎 东方财富</li>

<li><b>首批18家主动ETF进入上报阶段</b><br/>
中国公募基金行业迎来重大创新——首批18家基金公司的主动管理型ETF产品正式进入监管审批阶段，标志着国内ETF市场多元化发展提速。<br/>
📎 财经杂志</li>

<li><b>A股科技板块走强，新能源半导体领涨</b><br/>
澜起科技因涉嫌反垄断事宜在韩国被调查；同时A股科技板块整体走强，新能源、半导体龙头获资金追捧。<br/>
📎 网易财经</li>
</ol>

<hr/>
<p style="color:gray;font-size:12px;">🤖 由 Claude AI 自动整理推送 · 新闻来源：央视新闻、新华社、UN News、科技日报等</p>"""

payload = {
    "token": TOKEN,
    "title": title,
    "content": content,
    "template": "html"
}

data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
req = urllib.request.Request(
    "http://www.pushplus.plus/send",
    data=data,
    headers={"Content-Type": "application/json; charset=utf-8"}
)
resp = urllib.request.urlopen(req)
result = resp.read().decode("utf-8")
print(result)

# Check success
result_json = json.loads(result)
if result_json.get("code") == 200:
    print("\n✅ 推送成功！请查看微信 PushPlus 公众号")
else:
    print(f"\n❌ 推送失败：{result}")
