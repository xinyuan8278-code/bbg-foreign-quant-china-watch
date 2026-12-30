# 彭博·外资量化与中国业务监测 · 执行记录

## 2026-12-07（第 2 期）
- 检索：bloomberg.com + freshness d30，16 组短查询 + 4 组补充查询（关键词均 ≤2 个词）。
- 结果：新增入池 8 条（强命中 1 / 政策侧 1 / 边缘 2 / 背景 4），已跑 publish 并推送成功（b428127）。
- 归档：archive/2026-12-07.js + index.json（2 期）。
- 已把 8 条链接追加进 ~/.workbuddy/bbg-quant-china-monitor/seen_links.md。

## 运维要点（重要，后续必须注意）
1. **publish.py 的推送会「假死」**：git push 失败后它连跑 3 次 + 每次 `pull --rebase --autostash`，在本机因无凭据直接超时，单次可挂 5 分钟以上且 `| tail` 看不到进度。
   → 排查办法：另开一条命令查 `git status` / `.git/rebase-merge`，必要时 `git rebase --abort`。
2. **本机 PortableGit 缺 git-credential-manager.exe**，https 推送必然报 "User cancelled dialog"。
   已给本仓库写 repo-local 凭据助手（读 `~/.workbuddy/secrets/github_token`）：
   `git config --local credential.helper '!f() { echo username=x-access-token; echo "password=$(cat /c/Users/HTFC/.workbuddy/secrets/github_token)"; }; f'`
3. **2026-12-07 曾出现本地与远端历史不相关**（本地两个 root commit vs 远端单个 root），push 必然被拒、pull --rebase 会卡在 add/add 冲突。
   修法：`git fetch origin && git reset --soft origin/main` → 重新 commit → push（历史恢复正常）。
4. publish.py 用 `write_text` 写文件，Windows 下产生 CRLF，与远端 LF 版本比对会出现整文件 diff；不影响功能，暂不修改脚本。
5. `.shots/` 已加入 .gitignore（原先会被 `git add -A` 误提交）。

## 2026-12-09（第 3 期）
- 检索：16 组指定短查询 + 7 组补充查询（含 CSRC / China stocks / Shanghai hedge fund 等），关键词均 ≤2 词。
- 结果：新增入池 4 条（强命中 0 / 政策侧 1 / 边缘 2 / 背景 1）；无强命中——近 30 天彭博无外资量化在岸扩张/撤退的机构级报道。
- 归档：archive/2026-12-09.js + index.json（3 期）；已 commit/push（2b48c96，git push 一次成功，未走 REST 兜底）。
- 已把 4 条新链接追加进 ~/.workbuddy/bbg-quant-china-monitor/seen_links.md。
- 新增运维动作：把 `.workbuddy/` 加进 .gitignore，避免自动化记忆被 `git add -A` 带进公开仓库。
- 未解决：仓库内没有记录 Netlify 站点域名（DEPLOY.md/README 只有 `<站点>` 占位），线上地址无法核验；常见 netlify.app 子域探测均 404。下次应让用户确认站点 URL 并写入 DEPLOY.md。

## 2026-12-11（第 4 期）
- 站点已迁移：线上地址改为 GitHub Pages `https://xinyuan8278-code.github.io/bbg-foreign-quant-china-watch/`（Netlify 额度耗尽、新部署一律 403，不再调用 Netlify API / build hook）。DEPLOY.md 里的 Netlify 说明已过时。
- 检索：16 组指定短查询 + 约 15 组补充；本期 WebSearch 命中率低，多组短词（China quant / China quantitative / China regulator / China QFII / China stocks 等）返回 0 条，有效结果集中在 3~4 词查询（如 China hedge fund、China trading、global banks China）。
- 结果：新增入池 3 条（强命中 1 / 政策侧 1 / 边缘 1 / 背景 0）。首个强命中为「China Warned Funds Against Heavy Selling」（交易所电话告诫量化减卖、否则限账户）。
- 发布：git push 一次成功（cfdb2f0），未走 REST 兜底；GitHub Pages 构建状态 `built`，线上 data.js 已核验为新数据。
- 已把 3 条新链接追加进 ~/.workbuddy/bbg-quant-china-monitor/seen_links.md。
- 运维要点：Python 用 venv `C:/Users/HTFC/.workbuddy/binaries/python/envs/default/Scripts/python.exe`（`python` 不在 PATH 时直接用绝对路径）。Pages 构建状态可用 GitHub REST `/pages/builds/latest`（token 读 ~/.workbuddy/secrets/github_token）核验，约 40 秒完成。

## 2026-12-14（第 5 期）
- 检索：16 组指定短查询 + 8 组补充（China trading / China stocks / global banks China / China hedge fund / China derivatives / Shanghai hedge fund / China brokerage / China fund），全部 allowed_domains=bloomberg.com、d30。仍是 1~2 词查询有效，3 词以上常 0 条。
- 结果：新增入池 6 条（强命中 1 / 政策侧 3 / 边缘 2 / 背景 0）。强命中=离岸人民币对冲（海外交易员 11 月看跌期权超看涨 133 亿美元）。本期无外资量化在岸扩张/撤退的机构级报道（连续第 5 期无此类）。
- 发布：git push 一次成功（exit 0），未走 REST 兜底；Pages 构建 status=built，线上 data.js 已核验 scanDate 2026-12-14 / total 6。
- 归档 archive/2026-12-14.js + index.json（5 期）；6 条链接已追加进 ~/.workbuddy/bbg-quant-china-monitor/seen_links.md（现 37 行）。
- 运维：curl 校验线上 data.js 是判定的可靠手段；builds/latest 约 40~45 秒从 building 转 built。

## 2026-12-16（第 6 期）
- 检索：16 组指定短查询 + 约 16 组补充（China hedge fund / China trading / China stocks / China derivatives / global banks China / Shanghai hedge fund / China asset managers / China securities / China fund / China private fund / Hong Kong hedge fund / China quants / China exchange / China markets / foreign investors China / China crackdown / quant trading / China broker / China IPO），allowed_domains=bloomberg.com、d30，关键词均 ≤2 词。
- 结果：新增入池 3 条（强命中 0 / 政策侧 1 / 边缘 0 / 背景 2）。政策侧=中投暂停对美私募新出资（12-11）；背景=CFM 重开 Discus 策略、华尔街量化永续合约（均 12-11，无中国要素）。连续第 6 期无外资量化在岸扩张/撤退的机构级报道。
- 发布：git push 一次成功（69eaa5f），未走 REST 兜底；Pages builds/latest=built，线上 data.js 已核验 scanDate 2026-12-16 / total 3。
- 归档 archive/2026-12-16.js + index.json（6 期）；3 条链接已追加进 ~/.workbuddy/bbg-quant-china-monitor/seen_links.md（现 40 行）。

## 2026-12-23（第 7 期）
- 检索：16 组指定短查询 + 8 组补充（China quants / China trading / China derivatives / global banks China / hedge fund China / China asset managers / China securities / China exchange），allowed_domains=bloomberg.com、d30。
- 结果：新增入池 6 条（强命中 2 / 政策侧 2 / 边缘 1 / 背景 1）。强命中=量化私募 Baiont Quant 创始人冯骥创办 AI 操作系统初创（11-27）、阿布扎比基金 Axight 持股华为服务器子公司 xFusion 拟深上市（12-10）；政策侧=上期所再干预铜市（12-16）、证监会追回 196 亿元占款（12-06）；边缘=港交所拟推美元/离岸人民币期货（12-14）；背景=Two Sigma 创始人不和（12-17）。
- 发布：publish 一次成功（git push exit 0，未走 REST 兜底）；Pages builds/latest=built，线上 data.js 已核验 scanDate 2026-12-23 / total 6。
- 归档 archive/2026-12-23.js + index.json（7 期）；6 条链接已追加进 seen_links.md（现 46 行）。
- 判定口径备忘：外资机构持股/入股中国资产按 A+D 归强命中；交易所干预类归政策侧；港澳/离岸产品归边缘。

## 2026-12-25（第 8 期）
- 本期 WebSearch 全域异常（524/503 频发、且 allowed_domains 被忽略返回非彭博结果）；改用 **WebFetch 直取彭博站内搜索** `https://www.bloomberg.com/search?query=<词>&sort=published`（16 组指定查询 + 约 15 组补充），逐篇拿到标题/日期/URL/导语。该通道稳定可用，后续可作主力或兜底。
- 结果：新增入池 13 条（强命中 4 / 政策侧 2 / 边缘 4 / 背景 3）。强命中=华尔街押注中国股市再落空（12-20）、中国量化获阿布扎比投资局与 CPPIB 出资（12-08）、桥水中国转亏拟推新工具（12-04）、美方警告在华营商风险（11-30）。
- 发布：publish.py 校验通过并已 git commit，但 git push 三次失败 → **走 REST 兜底成功（e6e1e7a）**；Pages builds/latest=built，线上 data.js 已核验 scanDate 2026-12-25 / total 13。
- 关键收尾动作：REST 兜底后本地 commit sha(18d9990) 与远端(e6e1e7a) 分叉 → 已 `git fetch origin && git reset --hard origin/main` 对齐，避免下期 push 被拒。**凡是走了 REST 兜底，都要做这一步。**
- 归档 archive/2026-12-25.js + index.json（8 期）；13 条链接已追加 seen_links.md（现 59 行）。

## 2026-12-29（第 9 期）
- 检索：WebSearch 基本失效（16 组指定查询几乎全 0 条，仅 "quant fund" 返回 1 条旧结果）；全程改用 WebFetch 彭博站内搜索 `https://www.bloomberg.com/search?query=<词>&sort=published`（约 20 组短查询），稳定可用，偶发一次机器人拦截。**以后直接用该通道为主。**
- 结果：新增入池 17 条（强命中 2 / 政策侧 7 / 边缘 7 / 背景 1）。强命中=PAG 拟设基金收购万科购物中心平台（12-22）、海湾资本对华私募投资上升（12-08 视频）；政策侧=央行警示债市风险（12-25）、国家队 ETF 规模创纪录（12-22）、证券业协会倡议平准基金协同（12-27）、收紧企业支付管控（12-28）、地产富豪离岸财富补税（12-23）、2027 加快财政支出（12-25）、光伏电池产能调控（12-26）。
- 发布：git push 三次失败（schannel 吊销检查失败 + 连接超时）→ **REST 兜底成功（505c7cc）**；Pages builds/latest=built（约 43 秒）；线上 data.js 已核验 scanDate 2026-12-29 / total 17。
- 注意：本期 `git fetch origin` 也失败（github:443 不通），无法 reset 对齐远端；本地 commit 与远端分叉未消除，但下次仍可走 REST 兜底，不影响发布。若网络恢复应补做 `git fetch origin && git reset --hard origin/main`。
- 归档 archive/2026-12-29.js + index.json（9 期）；17 条链接已追加 seen_links.md（现 76 行）。
