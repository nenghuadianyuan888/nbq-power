#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""nbq.nhpwr.com 每日资讯发布编排（托管任务入口）。

流程：生成 N 篇 AI 资讯 → 入库 content.json → 重建静态站（中/英）→ 重建 SEO/AI 索引
→ 同步仓库并推送到 GitHub Pages → IndexNow 自动推送 → 写日报。

用法：
    python3 daily/publish_news.py                 # 正式发布 10 篇并部署推送
    python3 daily/publish_news.py --dry           # 干跑：只生成预览，不入库/部署/推送
    python3 daily/publish_news.py --count 10 --date 2026-12-24
    python3 daily/publish_news.py --no-push       # 不做 IndexNow 推送
"""
import os, sys, json, shutil, subprocess, datetime, argparse, time, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from daily.generate import generate

DATA = os.path.join(ROOT, "data", "content.json")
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=datetime.date.today().isoformat())
    ap.add_argument("--count", type=int, default=10)
    ap.add_argument("--dry", action="store_true", help="干跑：不入库/部署/推送")
    ap.add_argument("--no-deploy", action="store_true", help="不部署到 GitHub")
    ap.add_argument("--no-push", action="store_true", help="不做 IndexNow 推送")
    args = ap.parse_args()

    date = args.date
    ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    os.makedirs(REP, exist_ok=True)

    # 1) 生成
    items, st = generate(count=args.count, date=date, persist=not args.dry)
    print(f"[1/6] 生成 {len(items)} 篇资讯")
    for it in items:
        print("  -", it["date"], it["title"])

    if args.dry:
        print("\n[DRY] 干跑结束，未入库、未部署、未推送。")
        return

    # 2) 备份并入库
    shutil.copy(DATA, os.path.join(ROOT, "data", f"content.json.bak-{ts}"))
    data = json.load(open(DATA, encoding="utf-8"))
    existing = {n["title"] for n in data["news"]}
    added = [it for it in items if it["title"] not in existing]
    data["news"].extend(added)
    json.dump(data, open(DATA, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"[2/6] 入库 {len(added)} 篇（news 总数 {len(data['news'])}）")

    # 3) 重建静态站 + SEO/AI 索引
    print("[3/6] 重建静态站与 SEO/AI 索引")
    run([sys.executable, "build.py"])
    run([sys.executable, "gen_seo.py"])

    if args.no_deploy:
        print("[跳过] 未部署到 GitHub。")
    else:
        # 4) 同步仓库
        print("[4/6] 同步静态文件到仓库")
        run(["rsync", "-a", "--delete", "--exclude=.git", "--exclude=CNAME",
             "--exclude=.nojekyll", f"{ROOT}/site/", f"{REPO}/"])
        run(["git", "add", "-A"], cwd=REPO, env=git_env())
        msg = f"news(daily): {date} 新增 {len(added)} 篇 AI 资讯"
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
        f"- 新增篇数：{len(added)}",
        f"- 发布时间：{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- 部署：{'已推送 GitHub Pages' if not args.no_deploy else '跳过'}",
        f"- IndexNow：{'已推送' if not args.no_push else '跳过'}",
        "",
        "## 本次文章",
    ]
    for it in added:
        lines.append(f"- [{it['title']}]({HOST}/newshow-{it['id']}.html)")
    open(report, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(f"\n日报已写入：{report}")
    print(f"完成：新增 {len(added)} 篇，news 总数 {len(data['news'])}")


if __name__ == "__main__":
    main()
