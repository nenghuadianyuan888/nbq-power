#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从草稿队列（data/drafts.json）取稿，升级为正式新闻并发布。

流程：取前 N 篇草稿 → 分配正式 id / 当天日期 → 入库 content.json →
从队列移除并回写 drafts.json → 更新发布状态 → 重建静态站（中/英）→
重建 SEO/AI 索引 → 同步仓库推送 GitHub Pages → IndexNow 推送 → 写日报。

草稿不进前台、不被索引；仅在本任务发布时才成为正式文章。

用法：
    python3 daily/publish_drafts.py                 # 正式发布 10 篇并部署推送
    python3 daily/publish_drafts.py --dry           # 干跑：不取稿/不入库/不部署
    python3 daily/publish_drafts.py --count 10 --date 2026-12-24
    python3 daily/publish_drafts.py --no-push      # 不做 IndexNow 推送
"""
import os, sys, json, shutil, subprocess, datetime, argparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

DATA = os.path.join(ROOT, "data", "content.json")
DRAFTS = os.path.join(ROOT, "data", "drafts.json")
REPO = os.path.join(ROOT, "repo")
STATE = os.path.join(ROOT, "state", "publish_state.json")
REP = os.path.join(ROOT, "daily", "reports")
SSH_KEY = os.path.expanduser("~/.ssh/id_ed25519_nhpwr")
HOST = "https://nbq.nhpwr.com"


def run(cmd, cwd=ROOT, env=None, check=True):
    print("  $", " ".join(cmd))
    p = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True)
    if p.stdout.strip():
        print(p.stdout.strip())
    if p.stderr.strip():
        print(p.stderr.strip())
    if check and p.returncode != 0:
        raise RuntimeError(f"命令失败: {cmd}\n{p.stderr}")
    return p.returncode, p.stdout


def git_env():
    env = dict(os.environ)
    env["GIT_SSH_COMMAND"] = f"ssh -i {SSH_KEY} -o IdentitiesOnly=yes"
    return env


def load_state():
    if os.path.exists(STATE):
        return json.load(open(STATE, encoding="utf-8"))
    return {"next_index": 0, "last_id": None, "published": [], "days": {}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=datetime.date.today().isoformat())
    ap.add_argument("--count", type=int, default=10)
    ap.add_argument("--dry", action="store_true", help="干跑：不取稿/不入库/部署/推送")
    ap.add_argument("--no-deploy", action="store_true", help="不部署到 GitHub")
    ap.add_argument("--no-push", action="store_true", help="不做 IndexNow 推送")
    args = ap.parse_args()

    date = args.date
    ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    os.makedirs(REP, exist_ok=True)
    date_zh = date.replace("-", "/")

    # 1) 读取草稿队列与状态
    drafts_doc = json.load(open(DRAFTS, encoding="utf-8"))
    queue = drafts_doc.get("drafts", [])
    st = load_state()
    data = json.load(open(DATA, encoding="utf-8"))
    existing = {n["title"] for n in data["news"]}
    if st.get("last_id") is None:
        st["last_id"] = max(int(n["id"]) for n in data["news"])

    chosen = [d for d in queue if d["title"] not in existing][:args.count]
    print(f"[1/6] 草稿队列剩余 {len(queue)} 篇，本次取 {len(chosen)} 篇")

    if args.dry:
        for d in chosen:
            print("  -", d["title"])
        print("\n[DRY] 干跑结束，未入库、未部署、未推送。")
        return

    # 2) 升级为正式条目并入库
    items = []
    for d in chosen:
        st["last_id"] += 1
        items.append({
            "id": str(st["last_id"]),
            "type": "news",
            "title": d["title"],
            "date": date_zh,
            "cat": "article",
            "summary": d["summary"],
            "body": d["body"],
            "images": d["images"],
            "keywords": d["keywords"],
        })
    data["news"].extend(items)
    json.dump(data, open(DATA, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"[2/6] 入库 {len(items)} 篇（news 总数 {len(data['news'])}）")

    # 3) 从队列移除已发草稿并回写；更新状态
    remain = [d for d in queue if d["title"] not in {i["title"] for i in items}]
    json.dump({"drafts": remain}, open(DRAFTS, "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    st["days"][date] = len(items)
    st["published"].extend([i["title"] for i in items])
    json.dump(st, open(STATE, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"      草稿队列剩余 {len(remain)} 篇；状态已更新")

    # 4) 重建静态站 + SEO/AI 索引
    print("[3/6] 重建静态站与 SEO/AI 索引")
    run([sys.executable, "build.py"])
    run([sys.executable, "gen_seo.py"])

    if args.no_deploy:
        print("[跳过] 未部署到 GitHub。")
    else:
        print("[4/6] 同步静态文件到仓库")
        run(["rsync", "-a", "--delete", "--exclude=.git", "--exclude=CNAME",
             "--exclude=.nojekyll", f"{ROOT}/site/", f"{REPO}/"])
        run(["git", "add", "-A"], cwd=REPO, env=git_env())
        msg = f"news(daily): {date} 草稿发布 {len(items)} 篇"
        run(["git", "commit", "-m", msg], cwd=REPO, env=git_env())
        print("[5/6] 推送到 GitHub Pages")
        run(["git", "push", "origin", "main"], cwd=REPO, env=git_env())

    # 5) IndexNow 推送
    if args.no_push:
        print("[跳过] 未做 IndexNow 推送。")
    else:
        print("[6/6] IndexNow 自动推送")
        run([sys.executable, "push_indexnow.py"])

    # 6) 日报
    report = os.path.join(REP, f"{date}-news-publish.md")
    lines = [
        f"# nbq.nhpwr.com 每日资讯发布日报 {date}",
        "",
        f"- 新增篇数：{len(items)}",
        f"- 草稿队列剩余：{len(remain)}",
        f"- 发布时间：{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- 部署：{'已推送 GitHub Pages' if not args.no_deploy else '跳过'}",
        f"- IndexNow：{'已推送' if not args.no_push else '跳过'}",
        "",
        "## 本次文章",
    ]
    for i in items:
        lines.append(f"- [{i['title']}]({HOST}/newshow-{i['id']}.html)")
    open(report, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(f"\n日报已写入：{report}")
    print(f"完成：新增 {len(items)} 篇，news 总数 {len(data['news'])}，队列剩余 {len(remain)}")


if __name__ == "__main__":
    main()
