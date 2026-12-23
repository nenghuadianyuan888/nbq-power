# -*- coding: utf-8 -*-
"""每日资讯生成器：从 topics 选题池抽取选题，拼装成 content.json 可入库的 news 条目。

不调用外部大模型：选题与子句均来自本地选题池，按日期 + 计数器滚动取用，
保证每日 10 篇、互不重复，正文品牌口径统一为"能华机电"，不含其他品牌与联系方式。
"""
import os, json, re, datetime, random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "content.json")
STATE = os.path.join(ROOT, "state", "publish_state.json")
IMG_BY_CAT = None

from daily import topics as T

def _load_state():
    if os.path.exists(STATE):
        return json.load(open(STATE, encoding="utf-8"))
    return {"next_index": 0, "last_id": None, "published": [], "days": {}}


def _save_state(st):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    json.dump(st, open(STATE, "w", encoding="utf-8"), ensure_ascii=False, indent=2)


def _existing_titles(data):
    return {n["title"] for n in data["news"]}


def _max_id(data):
    return max(int(n["id"]) for n in data["news"])


def _html_body(topic, title, img):
    parts = [
        '<div id="newcontent">',
        f'<p><p style="text-indent:2em;"> {topic["lead"]} </p>',
        f'<p style="text-align:center;text-indent:2em;">\n'
        f'<img align="" alt="{title}" height="364" src="/images/{img}" title="{title}" width="500"/>\n</p>',
    ]
    for h2, points in topic["sections"]:
        parts.append(f'<h2 style="text-indent:2em;"> {h2} </h2>')
        for pt in points:
            parts.append(f'<p style="text-indent:2em;"> {pt} </p>')
    parts.append("</div>")
    return "\n".join(parts)


def _summary(lead, limit=96):
    s = re.sub(r"\s+", " ", lead).strip()
    return s[:limit] + "…" if len(s) > limit else s


def generate(count=10, date=None, rng_seed=None, persist=True):
    """返回 (new_items, state)。new_items 为可追加到 data['news'] 的条目列表。
    persist=False 时为干跑预览，不写回 state（避免预览占用选题/编号）。"""
    data = json.load(open(DATA, encoding="utf-8"))
    titles = _existing_titles(data)
    st = _load_state()
    if st.get("last_id") is None:
        st["last_id"] = _max_id(data)
    date = date or datetime.date.today().isoformat()
    date_zh = date.replace("-", "/")
    if rng_seed is not None:
        random.seed(rng_seed)

    pool = T.TOPICS
    n = len(pool)
    chosen, i, guard = [], st["next_index"], 0
    seen_slug = set()
    while len(chosen) < count and guard < n * 3:
        topic = pool[i % n]
        slug = topic["title"]
        if slug not in seen_slug and topic["title"] not in titles:
            img = T.IMG_BY_CAT[topic["cat"]][guard % 3]
            chosen.append((topic, img))
            seen_slug.add(slug)
        i += 1
        guard += 1

    items = []
    today = date_zh
    for topic, img in chosen:
        st["last_id"] += 1
        nid = str(st["last_id"])
        summary = _summary(topic["lead"])
        body = _html_body(topic, topic["title"], img)
        items.append({
            "id": nid,
            "type": "news",
            "title": topic["title"],
            "date": today,
            "cat": "article",
            "summary": summary,
            "body": body,
            "images": [img],
            "keywords": topic["kw"],
        })
    st["next_index"] = i % n
    st["days"][date] = len(items)
    st["published"].extend([x["title"] for x in items])
    if persist:
        _save_state(st)
    return items, st


if __name__ == "__main__":
    items, st = generate(10)
    print(f"生成 {len(items)} 篇")
    for it in items:
        print("-", it["date"], it["title"])
