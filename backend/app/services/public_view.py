from decimal import Decimal
from html import escape
from io import BytesIO

from PIL import Image, ImageDraw, ImageFont


def money(value):
    return f"${Decimal(value):,.2f}"


def card(data):
    image = Image.new("RGB", (1200, 630), "#073c32")
    draw = ImageDraw.Draw(image)
    def title(x, y, value, size, color):
        draw.text((x,y), value, font=ImageFont.load_default(size=size), fill=color)
    title(72,60,"CostLens AI",47,"#abf3ca")
    title(72,183,"Estimated monthly savings",40,"white")
    amount = money(data["monthly"])
    title(65,250,amount,min(112, 1160 // len(amount)),"#abf3ca")
    title(72,416,f'{data["pct"]}% reduction   /   {money(data["annual"])} per year',34,"white")
    draw.rounded_rectangle((72,530,1128,552),11,fill="#457366")
    width = int(1056 * min(100,max(0,float(data["pct"])))/100)
    if width:
        draw.rounded_rectangle((72,530,72+width,552),min(11,width//2),fill="#abf3ca")
    buffer = BytesIO()
    image.save(buffer, "PNG")
    return buffer.getvalue()


def page(data, url, home):
    title = money(data["monthly"]) + " estimated monthly savings | CostLens AI"
    desc = f'{data["pct"]}% estimated reduction across {len(data["lines"])} workload(s).'
    sections = []
    for i, line in enumerate(data["lines"], 1):
        options = "".join(
            f'<li>{escape(m["name"])} · Tier {m["tier"]} · {money(m["cost"])}/mo</li>'
            for m in line["models"])
        extra = line.get("commitment")  # Older saved reports omit this scenario.
        scenario = ""
        if extra:
            scenario = (
                f'<p>Hypothetical Meterline discount after optimization '
                f'({escape(str(extra["discount_percentage"]))}% if all spend qualifies) '
                f'would save an extra {money(extra["monthly_savings"])}/mo, '
                f'bringing cost to {money(extra["monthly_cost"])}/mo. Excluded from totals.</p>'
            )
        sections.append(f"""<article><h2>Workload {i} · {escape(line['task'])}</h2>
        <p>{line['volume']:,} requests/month · {line['input']:,} input and {line['output']:,} output tokens per request</p>
        <p>{escape(line['current'])} ({money(line['before'])}/mo) → {escape(line['choice'])} ({money(line['after'])}/mo)</p>
        <strong>{money(line['saving'])} estimated monthly savings</strong>
        <p>{escape(line['reason'])}</p><h3>Single-model options</h3><ol>{options}</ol>{scenario}</article>""")
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta name="robots" content="noindex,nofollow"><title>{title}</title>
    <meta property="og:title" content="{title}"><meta property="og:type" content="website">
    <meta property="og:description" content="{desc}"><meta property="og:url" content="{escape(url)}">
    <meta property="og:image" content="{escape(url)}/card.png">
    <meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
    <meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{title}">
    <meta name="twitter:image" content="{escape(url)}/card.png"><meta name="twitter:description" content="{desc}">
    <style>body{{background:#f1f6f3;color:#14372f;font:16px/1.55 system-ui;max-width:860px;margin:auto;padding:5vw;overflow-wrap:anywhere}}
    article,header{{padding:clamp(18px,4vw,36px);border-radius:24px;background:white;margin:20px 0}}
    header{{background:#073c32;color:white}}h1{{font-size:clamp(28px,6vw,58px);line-height:1.12;color:#abf3ca;margin:14px 0}}
    h2{{margin:0;font-size:22px}}a{{color:#006749;font-weight:bold}}li{{padding:5px 0}}</style></head>
    <body><b>CostLens AI</b> · {data['date']} UTC<header>Estimated monthly savings
    <h1>{money(data['monthly'])}</h1>{desc}<p>Current {money(data['before'])}/mo · Optimized {money(data['after'])}/mo</p>
    <b>{money(data['annual'])} estimated annual savings</b></header>{''.join(sections)}
    <p>Task tiers estimate suitability (1 basic, 2 balanced, 3 frontier). Validate on real examples.
    Eligible scenarios assume 70% cache hits and a 30% routing share. Display values are rounded.</p>
    <a href="{escape(home)}">Analyze your own workload →</a></body></html>"""
