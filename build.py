#!/usr/bin/env python3
"""config.json -> notice.html / index.html / notice.png

달력 서식: 일요일 시작, 일=붉은 배경, 토=초록 배경, 공휴일=붉은 글씨.
인라인 CSS만 사용(script/iframe/외부 CSS 없음)이라 스마트스토어 HTML 칸에 붙여넣을 수 있다.
사용: python3 build.py [config.json]
"""
import html, json, sys
from datetime import date, timedelta

cfg = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "config.json", encoding="utf-8"))
KEYS = ["sun", "mon", "tue", "wed", "thu", "fri", "sat"]   # 일요일 시작
HEAD = ["일", "월", "화", "수", "목", "금", "토"]
e = html.escape

RED, BLUE, BLACK = "#ff0000", "#0066cc", "#111111"
BG_SUN, BG_SAT, BG_HEAD = "#ffab99", "#e3fbc8", "#f7f7f7"


def cell(d):
    idx = (d.weekday() + 1) % 7            # 월=0 → 일=0 기준으로 변환
    key = KEYS[idx]
    base = cfg["weekly"][key]
    ov = cfg.get("overrides", {}).get(d.isoformat(), {})
    label = ov.get("label", base["label"])
    sub = ov.get("sub", "")
    holiday = ov.get("holiday", False)

    bg, color = "#ffffff", BLACK
    if key == "sun":
        bg, color = BG_SUN, RED
    elif key == "sat":
        bg, color = BG_SAT, BLUE
    if holiday:
        bg, color = "#ffffff", RED

    sub_html = (f'<div style="font-size:12px;color:{RED};margin-top:2px;">({e(sub)})</div>'
                if sub else "")
    return (
        f'<td style="border:1px solid #d9d9d9;background:{bg};text-align:right;'
        f'vertical-align:top;padding:10px 12px;height:66px;">'
        f'<div style="font-size:13px;color:{color};">{d.month}/{d.day}</div>'
        f'<div style="font-size:16px;color:{color};margin-top:4px;">{e(label)}</div>'
        f'{sub_html}</td>'
    )


start = date.fromisoformat(cfg["calendar"]["start"])
assert (start.weekday() + 1) % 7 == 0, "calendar.start 는 일요일이어야 합니다"

th = "".join(
    f'<th style="border:1px solid #d9d9d9;background:{BG_HEAD};padding:14px 0;'
    f'font-size:16px;font-weight:normal;color:{RED if i == 0 else BLUE if i == 6 else BLACK};">{h}</th>'
    for i, h in enumerate(HEAD)
)
rows = []
for w in range(cfg["calendar"]["weeks"]):
    tds = "".join(cell(start + timedelta(days=w * 7 + i)) for i in range(7))
    rows.append(f"<tr>{tds}</tr>")

SERIF = "'Nanum Myeongjo','Batang','Noto Serif KR','Noto Serif CJK KR',serif"
heading_html = ""
h = cfg.get("heading")
if h:
    subs = "".join(
        f'<div style="font-size:20px;line-height:1.7;color:#0088dd;font-style:italic;">{e(s)}</div>'
        for s in h.get("sub", [])
    )
    heading_html = (
        f'<div style="text-align:center;font-family:{SERIF};margin:0 0 56px;">'
        f'<div style="font-size:44px;line-height:1;color:#c8c8c8;font-weight:bold;">&#8220;</div>'
        f'<div style="font-size:34px;line-height:1.4;color:#ff0000;font-style:italic;margin:4px 0 8px;">{e(h["title"])}</div>'
        f"{subs}"
        f'<div style="font-size:44px;line-height:1;color:#c8c8c8;font-weight:bold;margin-top:8px;">&#8221;</div>'
        f"</div>"
    )

parts = [
    "<div style=\"max-width:860px;margin:0 auto;padding:10px 0;"
    "font-family:'Malgun Gothic','Apple SD Gothic Neo','Noto Sans KR',sans-serif;\">",
    heading_html,
    '<table style="width:100%;border-collapse:collapse;table-layout:fixed;">',
    f"<thead><tr>{th}</tr></thead><tbody>{''.join(rows)}</tbody></table>",
]
NOTE = {
    "head": "text-align:center;font-size:22px;font-weight:bold;color:#c62828;margin:34px 0 12px;",
    "body": "font-size:15px;line-height:1.7;color:#333;margin:8px 0;text-align:center;",
    "warn": "font-size:14px;line-height:1.7;color:#c62828;margin:12px 0;text-align:center;",
    "info": "font-size:14px;line-height:1.7;color:#1a6b3c;margin:12px 0;text-align:center;",
}
for n in cfg.get("notices", []):
    parts.append(f'<div style="{NOTE[n["style"]]}">{e(n["text"])}</div>')
parts.append("</div>")
frag = "\n".join(parts)

open("notice.html", "w", encoding="utf-8").write(frag)
open("index.html", "w", encoding="utf-8").write(
    '<!DOCTYPE html>\n<html lang="ko"><head><meta charset="utf-8">'
    '<meta name="viewport" content="width=device-width,initial-scale=1">'
    '<title>택배 발송 안내</title></head><body style="margin:0;background:#fff;">\n'
    + frag + "\n</body></html>\n"
)

try:  # PNG(이미지판)도 같이 만든다
    from playwright.sync_api import sync_playwright
    import os
    with sync_playwright() as p:
        b = p.chromium.launch()
        # 2배 해상도(1720px)로 그려서 확대/모바일에서도 선명하게
        pg = b.new_page(viewport={"width": 880, "height": 600}, device_scale_factor=2)
        pg.goto("file://" + os.path.abspath("index.html"))
        pg.locator("div").first.screenshot(path="notice.png")
        b.close()
    from PIL import Image
    im = Image.open("notice.png").convert("RGB")
    im.save("notice.jpg", "JPEG", quality=95, subsampling=0, optimize=True)
    im.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save("notice.gif", optimize=True)
except Exception as ex:
    print("PNG 생략:", ex)
print("done")
