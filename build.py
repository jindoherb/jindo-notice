#!/usr/bin/env python3
"""config.json -> notice.html (인라인 CSS만 사용, script/iframe/외부 CSS 없음)"""
import calendar, json, sys, html
from datetime import date

cfg_path = sys.argv[1] if len(sys.argv) > 1 else "config.json"
out_path = sys.argv[2] if len(sys.argv) > 2 else "notice.html"
cfg = json.load(open(cfg_path, encoding="utf-8"))

DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
HEAD = ["월", "화", "수", "목", "금", "토", "일"]
COL = {  # 배경, 글자
    "ship": ("#ffffff", "#1a7f37", "택배발송"),
    "no": ("#fdeceb", "#c62828", "택배불가"),
    "special": ("#fff4e0", "#b26a00", ""),
}
e = html.escape


def cell(d, ov):
    key = d.isoformat()
    o = ov.get(key)
    status = o["status"] if o else cfg["weekly_rule"][DAYS[d.weekday()]]
    bg, fg, default = COL[status]
    label = (o or {}).get("label") or default
    return (
        f'<td style="border:1px solid #ddd;background:{bg};text-align:center;'
        f'padding:8px 2px;height:54px;vertical-align:top;font-size:13px;">'
        f'<div style="color:#666;font-size:12px;">{d.month}/{d.day}</div>'
        f'<div style="color:{fg};font-weight:bold;margin-top:4px;">{e(label)}</div></td>'
    )


def month_table(ym):
    y, m = map(int, ym.split("-"))
    cal = calendar.Calendar(firstweekday=0)
    rows = []
    for week in cal.monthdatescalendar(y, m):
        tds = []
        for d in week:
            if d.month != m:
                tds.append('<td style="border:1px solid #ddd;background:#fafafa;"></td>')
            else:
                tds.append(cell(d, cfg.get("overrides", {})))
        rows.append("<tr>" + "".join(tds) + "</tr>")
    th = "".join(
        f'<th style="border:1px solid #ddd;background:#f2f2f2;padding:6px 0;font-size:13px;'
        f'color:{"#c62828" if i == 6 else "#333"};">{h}</th>'
        for i, h in enumerate(HEAD)
    )
    return (
        f'<div style="font-size:18px;font-weight:bold;margin:22px 0 8px;color:#222;">{y}년 {m}월</div>'
        f'<table style="width:100%;border-collapse:collapse;table-layout:fixed;">'
        f"<thead><tr>{th}</tr></thead><tbody>{''.join(rows)}</tbody></table>"
    )


NOTE = {
    "head": 'text-align:center;font-size:22px;font-weight:bold;color:#c62828;margin:34px 0 12px;',
    "body": 'font-size:15px;line-height:1.7;color:#333;margin:8px 0;text-align:center;',
    "warn": 'font-size:14px;line-height:1.7;color:#c62828;margin:12px 0;text-align:center;',
    "info": 'font-size:14px;line-height:1.7;color:#1a6b3c;margin:12px 0;text-align:center;',
}

parts = [
    '<div style="max-width:860px;margin:0 auto;padding:20px 10px;'
    "font-family:'Malgun Gothic','Apple SD Gothic Neo','Noto Sans KR',sans-serif;\">",
    f'<div style="text-align:center;font-size:24px;font-weight:bold;color:#1d3f72;margin-bottom:4px;">{e(cfg["title"])}</div>',
    f'<div style="text-align:center;font-size:12px;color:#888;">{cfg["updated"]} 기준</div>',
]
parts += [month_table(ym) for ym in cfg["months"]]
for n in cfg["notices"]:
    parts.append(f'<div style="{NOTE[n["style"]]}">{e(n["text"])}</div>')
parts.append("</div>")

open(out_path, "w", encoding="utf-8").write("\n".join(parts))
print("wrote", out_path, len("\n".join(parts)), "bytes")
