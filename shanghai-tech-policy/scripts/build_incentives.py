#!/usr/bin/env python3
"""合并 data/incentives_base.json 与两份调研 JSON，生成 data/incentives.js。"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def load(name):
    with open(os.path.join(ROOT, "data", name), encoding="utf-8") as f:
        return json.load(f)


def conv_row(row):
    src = row.get("source")
    notes = []
    if row.get("levelName"):
        notes.append("名称：" + str(row["levelName"]))
    if row.get("sourceNote"):
        notes.append("依据：" + str(row["sourceNote"]))
    if row.get("validUntil"):
        notes.append("有效期/施行：" + str(row["validUntil"]))
    if row.get("note"):
        notes.append(str(row["note"]))
    srcobj = None
    if src:
        if str(src).startswith("http"):
            srcobj = {"name": "官方原文", "url": str(src)}
        else:
            srcobj = {"name": str(src)}
    return {
        "conditions": row.get("conditions") or [],
        "subsidy": row.get("subsidy") if row.get("subsidy") is not None else "",
        "source": srcobj,
        "note": "；".join(notes) or None,
        "subsidyNote": row.get("subsidyNote") or None,
    }


def conv_block(research):
    out = {}
    city = research.get("city") or {}
    if city:
        out["city"] = conv_row(city)
    ds = research.get("districts") or {}
    rows = []
    if isinstance(ds, dict):
        for name, row in ds.items():
            r = conv_row(row)
            r["d"] = name
            rows.append(r)
    else:
        for row in ds:
            r = conv_row(row)
            r["d"] = row.get("d") or row.get("name") or ""
            rows.append(r)
    out["districts"] = rows
    notes = research.get("notes") or []
    if isinstance(notes, str):
        notes = [notes]
    out["note"] = " ".join(str(x) for x in notes) or None
    return out


def main():
    out = load("incentives_base.json")
    for key, fn in [("techcenter", "research_techcenter.json"),
                    ("jiigai", "research_jiigai.json")]:
        path = os.path.join(ROOT, "data", fn)
        if os.path.exists(path):
            out[key] = conv_block(load(fn))
        else:
            out[key] = None
    js = "/* 自动生成：python3 scripts/build_incentives.py */\nwindow.__INCENTIVES_DATA__ = " + \
        json.dumps(out, ensure_ascii=False, indent=1) + ";\n"
    with open(os.path.join(ROOT, "data", "incentives.js"), "w", encoding="utf-8") as f:
        f.write(js)
    print("incentives.js:", len(js), "bytes; techcenter:", bool(out.get("techcenter")),
          "jiigai:", bool(out.get("jiigai")))


if __name__ == "__main__":
    main()
