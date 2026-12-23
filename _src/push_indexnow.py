# -*- coding: utf-8 -*-
"""nbq.nhpwr.com 上线后推送：IndexNow 实时通道（Bing/Yandex/Seznam）。

协议要求 keyLocation 必须在站点根目录可访问（已放 <key>.txt）。
仅在页面真实上线、sitemap 内 URL 均返回 200 后运行；未上线不得推送。
"""
import os, re, json, sys, time, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(ROOT, "site")
HOST = "nbq.nhpwr.com"
KEY = "490b80cffdc52e3f7adfef6e15676a6c"
NOW = "https://api.indexnow.org/indexnow"


def load_urls():
    sm = open(os.path.join(SITE, "sitemap.xml"), encoding="utf-8").read()
    return re.findall(r"<loc>(.*?)</loc>", sm)


def post(urls, chunk=10000):
    body = json.dumps({
        "host": HOST,
        "key": KEY,
        "keyLocation": f"https://{HOST}/{KEY}.txt",
        "urlList": urls,
    }).encode()
    req = urllib.request.Request(NOW, data=body, method="POST",
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    for i in range(2):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and i == 0:
                time.sleep(5)
                continue
            return e.code
        except Exception as e:
            if i == 0:
                time.sleep(3)
                continue
            return f"err:{type(e).__name__}"


def main():
    urls = load_urls()
    if "--check" in sys.argv:
        # 上线前自检：确认根目录 key 文件与 sitemap 可达由调用方在浏览器侧完成
        print(f"sitemap URLs: {len(urls)}")
        print("sample:", urls[:3])
        return
    if not urls:
        print("无 URL，退出")
        return
    print(f"IndexNow 推送 {len(urls)} 条 → {HOST}")
    code = post(urls)
    print("IndexNow 状态:", code)
    if code not in (200, 202):
        sys.exit(1)


if __name__ == "__main__":
    main()
