# 发布链路与换机重建

```
自动化任务（周一/三/五 09:00）
  ├─ 16 组短查询（bloomberg.com，d30）
  ├─ 五关键词桶判定 → 三档分类 → 去重（seen_links.md）
  ├─ 覆盖 data.js
  └─ python scripts/publish.py publish
        ├─ 校验（日期/标题/导语/域名/去重）
        ├─ archive/<scanDate>.js 快照
        ├─ archive/index.json 重建
        └─ git commit + push（失败重试 3 次，先 pull --rebase）
              ↓
          Netlify 自动构建（纯静态，无 build 命令）→ 30~60 秒生效
```

## 仓库与部署

- GitHub：`https://github.com/xinyuan8278-code/bbg-foreign-quant-china-watch`（Public，main）
- Netlify：Import from GitHub 选择该仓库 → 分支 `main` → Build command 留空 → Publish directory 填 `.`
- 之后每次 push 自动部署，无需再手动操作。

## 凭据

- GitHub PAT 已存于 `~/.workbuddy/secrets/github_token`，也写在 `~/.git-credentials` 里，`git push` 自动取用。
- **不要把 token 拼进 remote URL**，会留在 `.git/config` 泄漏。

## 自动化任务 prompt（换机时原样复制）

```
【每周一/三/五 09:00】更新「彭博·外资量化与中国业务监测」网站。

工作目录：C:\Users\HTFC\WorkBuddy\<会话>\bbg-quant-china-watch
该目录含 index.html / data.js / archive/ / scripts/publish.py，且是已配置 remote 的 git 仓库。

一、检索
用 WebSearch，allowed_domains = ["bloomberg.com"]，freshness = "d30"。
跑 16 组短查询，每次关键词不超过 2 个（多词组会被当 AND，返回 0 条）：
China quant / China quantitative / China hedge funds / China regulator /
China brokerage derivatives / China futures exchange / China stocks foreign investors /
hedge fund Asia / quant / quant fund China foreign investors /
Hong Kong Singapore hedge fund hiring / Citadel Millennium Asia / China QFII /
China private fund rules / China short selling curbs / quant firm China exit

二、判定（命中 ≥2 个关键词桶即入池）
A 外资：foreign/global/overseas/offshore
B 量化：quant/quantitative/high-frequency/algo/systematic
C 监管：regulator/curb/rule/ban/clamp/tighten/CSRC/央行/国务院
D 中国：China/Chinese/mainland/Shanghai/Shenzhen（港台属边缘，降权）
E 团队：team/hire/fired/staff/relocate/office/headcount/expansion/retreat
档位：强命中=（A或B）且D；政策侧=C且D无A/B；边缘=港台主体或纯宏观；背景=仅A或B无D。

三、去重
读 C:/Users/HTFC/.workbuddy/bbg-quant-china-monitor/seen_links.md，已记录的链接不重复入池；
发布后把本期新链接追加写入（格式：日期 | 标题 | URL）。

四、写 data.js
保持 window.SCAN_DATA 结构不变，只换值：
meta.scanDate（今天，YYYY-MM-DD）、meta.windowStart/End（近 30 天）、meta.updatedAt、
summary（一句话结论，≤80 字）、items（date/title/gist/url/tier）。
title 照抄英文原标题不译不改；gist ≤60 字，严格忠于导语，不扩写、不推测；
url 必须是 https://www.bloomberg.com/ 开头的真实原文链接；导语抓不到就写「仅标题」。
条目按档位排序：strong → policy → edge → background，同档内按日期倒序。

五、发布
python scripts/publish.py publish
返回码非 0 时把报错原文报给用户，不要静默跳过。
若无任何新增条目，不要覆盖 data.js，直接回复「本期无新增」并结束。

六、完成后一句话说明：本期入池几条、强命中几条、push 与部署是否成功。不输出检索过程。
```

## 自检

```bash
python scripts/publish.py status
curl -s -o /dev/null -w "index:%{http_code}\n" https://<站点>/index.html
curl -s -o /dev/null -w "archive:%{http_code}\n" https://<站点>/archive.html
curl -s https://<站点>/archive/index.json | head -20
```
