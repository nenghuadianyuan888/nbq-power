# NBQ 站点部署说明（nbq.nhpwr.com）

## 线上状态（已完成）
- 源站 100% 静态化抓取、清洗、去他牌；中文根目录 + `/en` 英文镜像，响应式适配手机（viewport + 断点 1080/760px，汉堡移动导航）。
- 公司信息：济南能华机电设备有限公司 / 济南市高新区联合财富广场1号楼1506 / 0531-68684888 / 18766446695（微信·WhatsApp +8618766446695）/ 18766446695@163.com；微信二维码 `assets/wechat-qr.jpg` 已入库。
- SEO/AI/GEO 索引：robots.txt（放行 GPTBot/ClaudeBot/PerplexityBot/Google-Extended/Bytespider/Sogou/360/Bingbot）、sitemap.xml（1040 URL，中英 hreflang）、llms.txt、feed.xml、IndexNow key、Product/Article JSON-LD。
- 仓库：`git@github.com:nenghuadianyuan888/nbq-power.git`（main 分支，站点在根目录），CNAME=`nbq.nhpwr.com`，`.nojekyll`。
- GitHub Pages：Deploy from a branch → main → /(root)；西部数码 DNS 已加 `nbq` CNAME → `nenghuadianyuan888.github.io`。
- 线上核验：`https://nbq.nhpwr.com/` 与 `/en/` 200，证书校验通过（ssl_verify=0）；图片抽样 200；已删图 404；HTML 无他牌/源站品牌与“深圳”地名残留。
- 图片二轮清洗（`patch_watermark.py`）：裁掉 9 张底部“深圳市华强伟业电源技术有限公司”水印条/宣传段落；遮盖 4 张左上角品牌徽章（蓝色底用右上角干净蓝底镜像回填，白底用白色覆盖）；全量 OCR 复扫品牌/公司名 0 命中。备份见 `review/img_backup/`。
- 移动端适配复核（2026-12-23）：补回缺失的汉堡菜单触发按钮（原先只有抽屉、无入口）；抽屉内补 5 个产品分类子链接；客服浮窗手机端默认收起，浮钮 40px、面板收窄至 280px、二维码 118px、内边距收紧；正文表格包裹横向滚动容器、剥离写死宽高；修复中英文页眉在窄屏横向溢出；Playwright 390px 视口扫描 19 个代表页面无横向溢出。
- IndexNow 已全量推送 1040 条（Bing/Yandex/Seznam），返回 200。

## 搜索/AI 平台推送进度
### 已完成
- **Google GSC**：属性 `sc-domain:nhpwr.com`（已覆盖 .com 全部子域），已提交 `https://nbq.nhpwr.com/sitemap.xml`；初始“无法抓取”为 Googlebot 重抓瞬态，稍后自动更新。
- **Bing Webmaster**：站点 `https://nbq.nhpwr.com/` 已通过 HTML meta 验证（`msvalidate.01=6AD877B328987A6992A62F83A4A03260`），sitemap 已提交（异步抓取中）；Bing AI Performance 随该属性覆盖。
- **百度站长**：站点 `https://nbq.nhpwr.com` 已通过 HTML 标签验证（`codeva-o6G4GASDwf`）；准入 token 存于本地受限凭证文件，不写入公开仓库。当前新建未备案站点 sitemap/API 配额为 0、提交入口禁用，待配额刷新或补备案号后再推送。
- **IndexNow**：1040 条 URL 已全量推送（Bing/Yandex/Seznam），返回 200。

### 待登录后操作（本地 Chrome 未登录；接管弹窗两次打开失败，需用户在可见浏览器里直接登录）
- **头条** https://zhanzhang.toutiao.com/ ：手机号+短信验证码 / 微信 / QQ / 微博扫码登录 → 添加站点 → 文件或 meta 验证 → 提交 sitemap。
- **360** https://zhanzhang.so.com/ ：账号密码登录 → 站点管理添加 `nbq.nhpwr.com` → 验证 → 提交 sitemap。
- **搜狗** https://zhanzhang.sogou.com/ ：账号/注册登录 → 添加站点 → 验证 → 提交 sitemap。
- **神马** https://zhanzhang.sm.cn/ ：阿里 UC 账号登录 → 待核。
- 注意：GitHub Pages 境外站点无 ICP 备案，部分平台可能拒绝添加/收录；登录后若提示需备案号，记录提示并反馈。

### AI/GEO 索引说明
AI 平台（GPT/Claude/Perplexity/Google 等）无开放主动推送接口，依靠 robots 放行主流 AI 爬虫 + `llms.txt` + `sitemap.xml` + Product/Article JSON-LD 被自然抓取；已生成索引产物见上方 SEO 清单。

## 每日 AI 资讯托管（2026-12-23 上线，GitHub Actions 仓库内调度）

### 调度方式
- 定时任务建在**网站所属 GitHub 仓库自带的 GitHub Actions** 里，不依赖豆包或任何外部定时平台。
- workflow：`.github/workflows/daily-news.yml`（`Daily News Publish`）；schedule cron `50 22 * * *`（UTC）= 北京时间 **06:50**（Asia/Shanghai）；另支持 Actions 页 `workflow_dispatch` 手动触发一次。
- 仓库布局：构建源码全部在 `_src/`（脚本、`data/content.json`、`daily/`、`state/`、`requirements.txt`）；仓库根目录是 Pages 发布的静态产物。`.gitignore` 忽略 `_src/site/` 构建产物与 `_src/data/*.bak*` 备份。
- Actions 闭环：checkout → setup-python 装 jinja2 → 复制既有 `images/`、`assets/` 作素材底座 → `python3 daily/publish_drafts.py --count 10 --no-deploy --no-push`（从草稿队列取 10 篇升级入库 + 重建中/英静态站与索引）→ rsync `_src/site/` 到仓库根 → 用 `GITHUB_TOKEN` 提交并推送 main → `push_indexnow.py` 全量 IndexNow 推送。

### 草稿队列（`_src/data/drafts.json`）
- 3000 篇文章以**待发草稿**形式存于仓库 `_src/data/drafts.json`，草稿不在前台生成页面、不被搜索引擎/AI 索引；仅每日发布时被取走升级为正式文章。
- 素材库与生成脚本：`daily/draft_pool.py`（品类关键词根 / 场景 / 规格修饰 / 12 套选题角度骨架 / 禁用词表）、`daily/build_drafts.py`（按品类均分配额，角度→关键词→修饰三级轮转交错，标题全局去重，输出草稿队列）。本地重跑：`python3 daily/build_drafts.py --count 3000`。
- 消费入口：`daily/publish_drafts.py`——读队列取前 N 篇 → 分配正式 `id` / 当天日期 / `cat=article` → 追加进 `data/content.json` 的 `news` → 从队列移除并回写 `drafts.json` → 更新 `state/publish_state.json` → 重建静态站与索引；`--no-deploy/--no-push` 跳过部署与推送（Actions 由后续步骤完成）。
- 队列余量：每篇草稿含 `draft_id/status=draft/cat/title/keywords/summary/body/images/created`；日报与 `state` 记录剩余篇数。当前队列 2990 篇，按每日 10 篇约可支撑 299 天；耗尽后重跑 `build_drafts.py` 补队列。
- 旧链路 `daily/topics.py`、`daily/generate.py`、`daily/publish_news.py` 保留备查，当前 workflow 不再调用。
- 状态文件：`_src/state/publish_state.json`（last_id、每日篇数、已发标题），随每次提交回 main，编号连续不重复。
- 本地手动发布：在 `_src/` 下 `python3 daily/publish_drafts.py`；干跑预览：`python3 daily/publish_drafts.py --dry`。

### 仓库侧前置条件（已验证）
- 2026-12-23 首次自动运行已通过：workflow 提交 `a82fd75`，新增 10 篇（11072073–11072082），中/英镜像 200，sitemap/llms/feed 纳入，IndexNow 200；仓库 Workflow permissions 为 Read and write，GITHUB_TOKEN 提交 main 正常，无 403。
- Pages 仍为 Deploy from a branch → main → /(root)；Actions 提交 main 后 Pages 自动重新发布（线上索引文件偶发上游超时，等待 30–60s 重试即恢复）。
- 触发方式：schedule 每日 06:50（北京）；Actions 页可 workflow_dispatch 手动跑一次。不配置 push 触发，避免每次代码推送都多发一轮资讯。
- 若日后推送 main 报 403/权限不足：Settings → Actions → General → Workflow permissions 改回 Read and write。

### 说明
- 新文章日期统一为 `YYYY/MM/DD` 补零格式（已对历史 237 条日期补零规范化），保证 llms.txt / feed.xml / JSON-LD 按日期倒序排列时新文章排在最前。
- 推送：IndexNow 自动随发布完成；Google GSC / Bing / 百度及头条、360、搜狗、神马仍需登录态，见下方待办。
- 原豆包定时任务（nbq.nhpwr.com 每日10篇资讯AI发布）已删除，避免与 Actions 重复发布。

## 重建命令（改内容后）
```
python3 clean_content.py && python3 process_images.py && python3 patch_brands.py
python3 build.py && python3 gen_seo.py
```
同步到发布仓库：`rsync -a --delete --exclude='.git' --exclude='CNAME' --exclude='.nojekyll' site/ repo/`，然后在 `repo/` 内：
```
git add -A && git commit -m "..." && git push origin main
```
IndexNow 重推：`python3 push_indexnow.py`（须页面真实 200、key 文件 https 可达后再推）。
