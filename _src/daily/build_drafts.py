#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""批量生成草稿队列：结合产品关键词 × 选题角度 × 场景/规格修饰，产出 N 篇草稿。

输出到 data/drafts.json（静态站版"草稿箱"待发队列）。草稿不在前台展示，
每日发布任务按队列顺序取稿升级为正式文章。

生成后按"品类 → 角度 → 关键词"两级轮转交错，使相邻文章跨品类、跨角度、
跨关键词，避免同角度同根扎堆造成模板化重复内容。

用法：
    python3 daily/build_drafts.py --count 3000
    python3 daily/build_drafts.py --dry        # 只统计候选与去重，不写文件
"""
import os, sys, json, re, argparse, datetime, itertools
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from daily import draft_pool as P
from daily.topics import IMG_BY_CAT

DRAFTS = os.path.join(ROOT, "data", "drafts.json")
CONTENT = os.path.join(ROOT, "data", "content.json")
TODAY = datetime.date.today().isoformat()


def _existing_titles():
    if os.path.exists(CONTENT):
        return {n["title"] for n in json.load(open(CONTENT, encoding="utf-8"))["news"]}
    return set()


def fill(tpl, kw, scene, spec):
    return tpl.replace("{kw}", kw).replace("{scene}", scene).replace("{spec}", spec)


def make_body(angle, kw, scene, spec, title, img):
    parts = [
        '<div id="newcontent">',
        f'<p><p style="text-indent:2em;"> {fill(angle["lead"], kw, scene, spec)} </p>',
        f'<p style="text-align:center;text-indent:2em;">\n'
        f'<img align="" alt="{title}" height="364" src="/images/{img}" title="{title}" width="500"/>\n</p>',
    ]
    for h2, points in angle["sections"]:
        parts.append(f'<h2 style="text-indent:2em;"> {h2} </h2>')
        for pt in points:
            parts.append(f'<p style="text-indent:2em;"> {fill(pt, kw, scene, spec)} </p>')
    parts.append("</div>")
    return "\n".join(parts)


def clean_ok(text):
    return not any(b in text for b in P.BANNED)


def _roundrobin(buckets):
    """buckets: list[list]；轮流从每个桶取一篇直到全部取完。"""
    queues = [list(b) for b in buckets if b]
    out = []
    while queues:
        nxt = []
        for q in queues:
            if q:
                out.append(q.pop(0))
            if q:
                nxt.append(q)
        queues = nxt
    return out


def _interleave(items):
    """品类 → 角度 → 关键词 三级轮转交错。"""
    by_cat = defaultdict(list)
    for it in items:
        by_cat[it["cat"]].append(it)
    cat_order = list(by_cat.keys())

    out_by_cat = {}
    for cat, its in by_cat.items():
        by_angle = defaultdict(list)
        for it in its:
            by_angle[it["_angle"]].append(it)
        angle_buckets = []
        for ang, its in by_angle.items():
            by_kw = defaultdict(list)
            for it in its:
                by_kw[it["_kw"]].append(it)
            angle_buckets.append(_roundrobin(list(by_kw.values())))
        out_by_cat[cat] = _roundrobin(angle_buckets)

    # 品类间轮转
    cat_lists = [out_by_cat[c] for c in cat_order]
    return _roundrobin(cat_lists)


def build(count=3000, dry=False):
    raw = []
    seen_titles = _existing_titles()
    used = 0
    mods = [("scene", s) for s in P.SCENES] + [("spec", s) for s in P.SPECS]

    cats = list(P.KEYWORDS.keys())
    quota = {c: count // len(cats) for c in cats}
    quota[cats[-1]] += count - quota[cats[0]] * len(cats)

    for cat, kws in P.KEYWORDS.items():
        imgs = IMG_BY_CAT[cat]
        n_cat = quota[cat]
        for kw, angle, (mtype, mod) in itertools.product(kws, P.ANGLES, mods):
            if sum(1 for d in raw if d["cat"] == cat) >= n_cat:
                break
            scene = mod if mtype == "scene" else P.SCENES[used % len(P.SCENES)]
            spec = mod if mtype == "spec" else P.SPECS[used % len(P.SPECS)]

            base_title = fill(angle["title"], kw, scene, spec)
            title = base_title
            if title in seen_titles:
                title = f"{base_title}（{mod}）"
            if title in seen_titles:
                continue

            body = make_body(angle, kw, scene, spec, title, imgs[used % len(imgs)])
            summary = re.sub(r"\s+", " ", fill(angle["lead"], kw, scene, spec)).strip()
            summary = summary[:96] + "…" if len(summary) > 96 else summary

            blob = title + body
            if not clean_ok(blob):
                continue

            raw.append({
                "status": "draft",
                "type": "news",
                "cat": cat,
                "_angle": angle["slug"],
                "_kw": kw,
                "title": title,
                "keywords": f"{kw},{angle['slug']}",
                "summary": summary,
                "body": body,
                "images": [imgs[used % len(imgs)]],
                "created": TODAY,
            })
            seen_titles.add(title)
            used += 1

    ordered = _interleave(raw)
    drafts = []
    for i, d in enumerate(ordered, start=1):
        d["draft_id"] = f"d{i:06d}"
        d.pop("_angle")
        d.pop("_kw")
        drafts.append(d)

    print(f"生成草稿 {len(drafts)} 篇（目标 {count}）；唯一标题 {len(seen_titles)}")
    print("品类分布:", dict(Counter(d["cat"] for d in drafts)))
    if not dry:
        os.makedirs(os.path.dirname(DRAFTS), exist_ok=True)
        json.dump({"drafts": drafts}, open(DRAFTS, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=2)
        size = os.path.getsize(DRAFTS) / 1024 / 1024
        print(f"已写入 {DRAFTS}（{size:.2f} MB）")
    return drafts


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=3000)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    build(count=a.count, dry=a.dry)
