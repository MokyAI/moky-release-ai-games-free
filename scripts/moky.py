#!/usr/bin/env python3
"""Moky 命令行工具 moky-cli（蒙奇大陆 · 只用 Python 3 标准库）。所有 Moky skill 共用：https://github.com/MokyAI/moky-cli

获取：curl -fsSLO https://raw.githubusercontent.com/MokyAI/moky-cli/main/moky.py

查找游戏：
  python3 moky.py find [关键词] [--cat 分类[,分类…]] [--sort plays|new|none] [--limit 20] [--region cn|intl] [--lang zh|en] [--json]

所有命令都要先登录（设置令牌：export MOKY_TOKEN="$(python3 moky.py token)"；目前用国内站 moky.com.cn 的账号）：

  python3 moky.py token                     用手机号 + 密码换令牌（会提示输入，令牌只打印到标准输出）
  python3 moky.py whoami                    核对令牌是否有效（不做任何改动）
  python3 moky.py status                    列出我的游戏、状态、玩家数和审核状态
  python3 moky.py stats <网址名> [--days 30] 每天的新玩家和进入次数
  python3 moky.py report [网址名] [--days 7] [--md]   运营报告：本期 vs 上期的新玩家、进入次数、审核进度、建议

发布前自检（不用登录，deploy 会自动先跑）：
  python3 moky.py preflight <产物目录>     检查入口文件、相对路径、大小、外部依赖、存储接口；有「必须改」就返回非 0
  python3 moky.py cover <图片>              上传封面，输出一次性的封面凭证

  链接游戏（游戏在你自己的网站上，不改游戏代码；skill：moky-release-ai-games-free）：
  python3 moky.py key <游戏链接>            领取接入密钥；把它写进 moky-verify.txt 放到游戏目录并发布
  python3 moky.py check <游戏链接> <密钥>   自检：归属文件在不在、网站是否允许被嵌入
  python3 moky.py submit --key <密钥> --name <网址名> --title <名称> --intro <介绍> --cat <分类> [--cover <图片>]

  免费云部署（把游戏文件交给平台托管；skill：moky-deploy-ai-games-free）：
  python3 moky.py deploy <产物目录> --name <网址名> --title <名称> --intro <介绍> --cat <分类> [--cover <图片>]

  python3 moky.py price <网址名> --mode free|per_play|buyout [--credits N] [--trial 分钟]   收费设置（付费模式积分 1–9999，试玩 0–30 分钟）
  python3 moky.py remove <平台上的名字>     从平台撤下一款游戏（需要加 --yes 确认）

令牌只从环境变量 MOKY_TOKEN 读取；本工具不会把令牌或密码写进任何文件。
"""
import argparse, getpass, io, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request, zipfile

BASE = os.environ.get("MOKY_API", "https://clawapps.cn/api")
CATS = ["动作", "射击", "跑酷", "治愈", "休闲", "策略", "解谜", "竞速"]
MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}


def die(msg, code=1):
    print(msg, file=sys.stderr)
    sys.exit(code)


def token():
    t = os.environ.get("MOKY_TOKEN", "").strip()
    if not t:
        die('没有令牌。先运行：export MOKY_TOKEN="$(python3 moky.py token)"')
    return t


def call(path, data=None, ctype="application/json", auth=True, query=None, timeout=600):
    """→ (HTTP 状态, 解析后的 JSON)。data 是 dict 时按 JSON 发，是 bytes 时原样发。"""
    url = BASE + path + ("?" + urllib.parse.urlencode(query) if query else "")
    headers = {"User-Agent": "moky-cli/1"}
    if auth:
        headers["Authorization"] = "Bearer " + token()
    body = None
    if data is not None:
        body = json.dumps(data, ensure_ascii=False).encode() if isinstance(data, dict) else data
        headers["Content-Type"] = ctype
    req = urllib.request.Request(url, data=body, headers=headers, method="POST" if data is not None else "GET")
    try:
        r = urllib.request.urlopen(req, timeout=timeout)
        status, raw = r.status, r.read()
    except urllib.error.HTTPError as e:
        status, raw = e.code, e.read()
    except urllib.error.URLError as e:
        die(f"连不上 {BASE}：{e.reason}")
    try:
        return status, json.loads(raw)
    except ValueError:
        return status, {"error": "bad_response", "http": status}


def need_ok(status, j, what):
    if status == 200 and (j.get("ok") or "games" in j):
        return j
    reason = f"（{j['reason']}）" if j.get("reason") else ""
    die(f"{what}失败：{j.get('error', 'unknown')}{reason}　HTTP {status}。错误码的意思和处理办法见技能仓库里的 references/errors.md。", 2)


def upload_cover(path):
    ext = os.path.splitext(path)[1].lower()
    if ext not in MIME:
        die("封面必须是 PNG、JPG 或 WebP")
    with open(path, "rb") as f:
        data = f.read()
    j = need_ok(*call("/games/cover", data, MIME[ext]), "上传封面")
    print(f"封面已上传：{j['w']}×{j['h']}（{'横版' if j.get('orient') == 'landscape' else '竖版'}）", file=sys.stderr)
    return j["cover"]


def cmd_token(a):
    phone = input("蒙奇大陆账号的手机号：") if sys.stdin.isatty() else sys.stdin.readline().strip()
    password = getpass.getpass("密码（不会显示）：") if sys.stdin.isatty() else sys.stdin.readline().rstrip("\n")
    j = need_ok(*call("/auth/token", {"phone": phone.strip(), "password": password}, auth=False), "获取令牌")
    print(f"令牌 {j['expires_in'] // 86400} 天内有效。", file=sys.stderr)
    print(j["token"])


def cmd_status(a):
    j = need_ok(*call("/games/mine"), "查询")
    if not j["games"]:
        print("还没有游戏。")
    else:
        print("网址名\t名称\t方式\t状态\t推荐进度\t收费\t发布于（北京时间）\t地址")
    for g in j["games"]:
        kind = "链接收录" if g.get("kind") == "frame" else "云部署"
        rv = g.get("review")
        vis = ("已进入新品推荐" if g.get("public") else "新品推荐审核中" if rv == "pending" else
               f"新品推荐未通过：{g.get('review_note') or ''}" if rv == "rejected" else f"已上架，{g.get('players', 0)}/{g.get('public_min', 20)} 位玩家后进入新品推荐")
        err = f"　错误：{g['error']}" if g.get("error") else ""
        print(f"{g['name']}\t{g['title']}\t{kind}\t{g['status']}\t{vis}\t{_price_txt(g.get('price'))}\t{_day(g.get('created'))}\t{g.get('url') or ''}{err}")


def _price_txt(p):
    if not p or p.get("mode") == "free":
        return "免费"
    return f"{'每次' if p['mode'] == 'per_play' else '买断'} {p.get('credits', 0)} 积分" + (f"，试玩 {p['trial']} 分钟" if p.get("trial") else "")


def _day(ts):
    return time.strftime("%Y-%m-%d", time.gmtime(ts + 28800)) if ts else ""


def cmd_price(a):
    j = need_ok(*call("/games/price", {"name": a.name, "mode": a.mode, "credits": a.credits, "trial": a.trial}), "收费设置")
    p = j["price"]
    print(f"{a.name}：" + ("免费" if p["mode"] == "free" else f"{'每次' if p['mode'] == 'per_play' else '买断'} {p['credits']} 积分，试玩 {p['trial']} 分钟") + "（国内支付开通后开始收费）")


def cmd_cover(a):
    print(upload_cover(a.image))


def cmd_key(a):
    j = need_ok(*call("/sites/key", {"url": a.url}), "领取接入密钥")
    proof = j.get("proof_url") or urllib.parse.urljoin(j["url"], "moky-verify.txt")
    print(f"接入密钥：{j['key']}\n登记的地址：{j['url']}\n\n把密钥写进一个名为 moky-verify.txt 的文本文件，放到游戏入口页所在的目录并发布，使它能通过这个地址访问：\n  {proof}\n\n然后运行 check 自检，再用 submit 提交。")


def cmd_check(a):
    proof = urllib.parse.urljoin(a.url, "moky-verify.txt")
    try:
        text = urllib.request.urlopen(urllib.request.Request(proof, headers={"User-Agent": "moky-cli/1"}), timeout=15).read(4096).decode("utf-8", "replace")
    except (urllib.error.URLError, ValueError) as e:
        die(f"没通过：归属文件打不开 {proof}：{e}", 2)
    if a.key not in text.split():
        die(f"没通过：{proof} 里的内容不是这把密钥。", 2)
    try:
        h = urllib.request.urlopen(urllib.request.Request(a.url, headers={"User-Agent": "moky-cli/1"}), timeout=15).headers
    except (urllib.error.URLError, ValueError) as e:
        die(f"打不开 {a.url}：{e}", 2)
    xfo = (h.get("X-Frame-Options") or "").strip().lower()
    m = re.search(r"frame-ancestors([^;]*)", h.get("Content-Security-Policy") or "", flags=re.I)
    if xfo in ("deny", "sameorigin") or xfo.startswith("allow-from"):
        die(f"没通过：网站用 X-Frame-Options: {xfo} 禁止被嵌入。去掉这个响应头；改不了就改用免费云部署（deploy）。", 2)
    if m and not any(x in ("*", "https:", "https://clawapps.cn") for x in m.group(1).lower().split()):
        die(f"没通过：网站的 frame-ancestors 没有放行 https://clawapps.cn（现在是：{m.group(1).strip()}）。加上它；改不了就改用免费云部署（deploy）。", 2)
    print("通过：归属文件正确，网站允许被嵌入，可以提交了。")


def check_fields(a):
    if not (1 <= len(a.title) <= 30):
        die("名称要 1–30 个字")
    if not (2 <= len(a.intro) <= 200):
        die("介绍要 2–200 个字")
    if a.cat not in CATS:
        die("分类只能是：" + "、".join(CATS))


def cmd_submit(a):
    check_fields(a)
    body = {"key": a.key, "title": a.title, "intro": a.intro, "cat": a.cat}
    if not re.fullmatch(r"[a-z][a-z0-9-]{2,30}", a.name):
        die("网址名要小写字母开头，3–31 位，只含小写字母、数字、连字符")
    body["name"] = a.name
    if a.cover:
        body["cover"] = upload_cover(a.cover)
    j = need_ok(*call("/sites/submit", body), "提交")
    print(f"已上架：{j['name']}　{j['url']}\n把链接发给朋友、发到群里，玩家登录蒙奇大陆就能玩；有 {j.get('public_min', 20)} 位玩家玩过之后（你自己不算），经审核进入首页「新品推荐」，国内外两个站同时推荐。")


PF_TEXT = (".html", ".htm", ".js", ".mjs", ".css", ".json")
PF_LIMIT_FILES, PF_LIMIT_BYTES = 5000, 400 * 1024 * 1024
PF_ABS_HTML = re.compile(r"(?:src|href)\s*=\s*[\"'](/[^/\"'][^\"']*)[\"']|url\(\s*[\"']?(/[^/)\"'][^)\"']*)")
PF_ABS_JS = re.compile(r"[\"'`](/(?:assets|static|img|images|audio|sounds|models|textures|fonts)/[^\"'`]{1,80})[\"'`]")
PF_EXT = re.compile(r"(?:src|href)\s*=\s*[\"'](https?://[^\"'/]+)|url\(\s*[\"']?(https?://[^/)\"']+)|(?:from|import)\s*\(?\s*[\"'](https?://[^\"'/]+)|fetch\(\s*[\"'](https?://[^\"'/]+)")


def preflight(root, quiet=False):
    """发布前自检（本地、只读）。→ (errors, warnings)。errors = 部署一定会失败或游戏打不开；warnings = 很可能有问题。"""
    errors, warnings = [], []
    if not os.path.isdir(root):
        return [f"{root} 不是目录"], []
    if not os.path.isfile(os.path.join(root, "index.html")):
        errors.append("根目录没有 index.html：请指向构建产物目录（通常是 dist/），不要指向源码目录或它的上一级")
    n, total, abs_hits, ext_hits, store_hits, open_hits, sandbox_hits, big_files = 0, 0, [], set(), [], [], [], []
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in (".git", "node_modules")]
        for fn in files:
            if fn == ".DS_Store" or fn.endswith(".map"):
                continue
            path = os.path.join(d, fn)
            rel = os.path.relpath(path, root).replace(os.sep, "/")
            size = os.path.getsize(path)
            n += 1
            total += size
            if size > 100 * 1024 * 1024:
                big_files.append(f"{rel}（{size / 1048576:.0f} MB）")
            low = fn.lower()
            if not low.endswith(PF_TEXT) or size > 8 * 1024 * 1024:
                continue
            try:
                t = open(path, encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            if low.endswith((".html", ".htm", ".css")):
                for m in PF_ABS_HTML.finditer(t):
                    abs_hits.append(f"{rel}: {(m.group(1) or m.group(2))[:60]}")
            if low.endswith((".js", ".mjs")):
                for m in PF_ABS_JS.finditer(t):
                    abs_hits.append(f"{rel}: {m.group(1)[:60]}")
            for m in PF_EXT.finditer(t):
                host = next(g for g in m.groups() if g)
                if not re.match(r"https?://(localhost|127\.0\.0\.1)", host):
                    ext_hits.add(host)
            for api in ("localStorage", "sessionStorage", "indexedDB", "document.cookie"):
                if api in t and "moky-safe-storage" not in t:   # 带这个标记的是已经包好 try / catch 的安全存储（模板里的 storage.js）
                    store_hits.append(f"{rel}: {api}")
            if re.search(r"\bwindow\.open\s*\(", t):
                open_hits.append(rel)
            for pat, what in ((r"getUserMedia|navigator\.geolocation", "摄像头 ／ 麦克风 ／ 定位"), (r"new\s+(?:Shared)?Worker\s*\(\s*[\"'`]", "new Worker('文件路径')（隔离环境里要用 Blob 方式创建）"), (r"credentials\s*:\s*[\"']include", "credentials: 'include'（不会带上任何登录信息）")):
                if low.endswith((".js", ".mjs", ".html", ".htm")) and re.search(pat, t):
                    sandbox_hits.append(f"{rel}: {what}")
    if big_files:
        errors.append("单个文件超过 100 MB：" + "、".join(big_files[:5]))
    if n > PF_LIMIT_FILES:
        errors.append(f"文件太多：{n} 个，上限 {PF_LIMIT_FILES}")
    if total > PF_LIMIT_BYTES:
        errors.append(f"太大：解开后 {total / 1048576:.0f} MB，上限 400 MB（zip 上限 100 MB）")
    elif total > 60 * 1024 * 1024 and not errors:
        zsz = len(make_zip(root, quiet=True)) if os.path.isfile(os.path.join(root, "index.html")) else 0
        if zsz > 100 * 1024 * 1024:
            errors.append(f"压缩后 {zsz / 1048576:.0f} MB，超过 zip 100 MB 上限：压缩贴图和音频，去掉不用的资源")
        elif zsz > 80 * 1024 * 1024:
            warnings.append(f"压缩后 {zsz / 1048576:.0f} MB，接近 100 MB 上限；大包上线要五分钟左右")
    if abs_hits:
        more = f"\n      …共 {len(abs_hits)} 处" if len(abs_hits) > 8 else ""
        errors.append("用了以 / 开头的绝对路径（部署在子路径下会加载不到），改成相对路径（Vite 设 base: './'）：\n      " + "\n      ".join(abs_hits[:8]) + more)
    if ext_hits:
        warnings.append("引用了外部地址（游戏在隔离环境里运行，外部 CDN ／ 字体 ／ 统计 ／ 接口可能被拦）——把依赖打进包里：" + "、".join(sorted(ext_hits)[:8]))
    if store_hits:
        warnings.append("用到了本地存储（隔离环境里 localStorage / sessionStorage / IndexedDB / cookie 不可用，直接访问会抛错）——每处都包上 try / catch，存档放内存：\n      " + "\n      ".join(store_hits[:8]))
    if open_hits:
        warnings.append("用到了 window.open（隔离环境里不能开新窗口）：" + "、".join(open_hits[:5]))
    if sandbox_hits:
        warnings.append("用到了隔离环境里不能用的写法（摄像头 ／ 麦克风 ／ 定位拿不到；Worker 要用 Blob 方式创建；跨站请求不会带登录信息）：\n      " + "\n      ".join(sandbox_hits[:8]))
    if not quiet:
        print(f"检查 {root}：{n} 个文件，{total / 1048576:.1f} MB")
        for e in errors:
            print("  ✗ 必须改：" + e)
        for w in warnings:
            print("  ! 建议改：" + w)
        if not errors and not warnings:
            print("  ✓ 没发现问题，可以部署")
        elif not errors:
            print("  ✓ 没有必须改的问题；建议项不改也能部署，但游戏可能有功能不正常")
    return errors, warnings


def cmd_preflight(a):
    errors, _ = preflight(a.dir)
    if errors:
        sys.exit(2)


def make_zip(root, quiet=False):
    if not os.path.isfile(os.path.join(root, "index.html")):
        die(f"{root} 里没有 index.html。请指向构建产物目录（通常是 dist/）。")
    buf, n = io.BytesIO(), 0
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for d, dirs, files in os.walk(root):
            dirs[:] = [x for x in dirs if x not in (".git", "node_modules")]
            for fn in files:
                if fn == ".DS_Store" or fn.endswith(".map"):
                    continue
                p = os.path.join(d, fn)
                z.write(p, os.path.relpath(p, root).replace(os.sep, "/"))
                n += 1
    data = buf.getvalue()
    if quiet:
        return data
    if len(data) > 100 * 1024 * 1024:
        die(f"打包后 {len(data) / 1048576:.1f} MB，超过 100 MB 上限。")
    print(f"已打包 {n} 个文件，{len(data) / 1048576:.2f} MB", file=sys.stderr)
    return data


def cmd_deploy(a):
    check_fields(a)
    if not re.fullmatch(r"[a-z][a-z0-9-]{2,30}", a.name):
        die("网址名要小写字母开头，3–31 位，只含小写字母、数字、连字符")
    errors, _ = preflight(a.dir)
    sys.stdout.flush()   # 自检结果先出来，再打包上传（不然和后面的提示顺序乱）
    if errors and not a.force:
        die("发布前自检没通过（见上面「必须改」）。改好再部署；确实要跳过请加 --force。", 2)
    data = make_zip(a.dir)
    q = {"name": a.name, "title": a.title, "intro": a.intro, "cat": a.cat}
    if a.cover:
        q["cover"] = upload_cover(a.cover)
    need_ok(*call("/games/upload", data, "application/zip", query=q), "上传游戏包")
    print("已进入部署队列，等待上线…", file=sys.stderr)
    t0 = time.time()
    while time.time() - t0 < 600:   # 大包（接近 100 MB）实测入队到上线约 4 分钟
        time.sleep(2.5)
        games = need_ok(*call("/games/mine"), "查询")["games"]
        g = next((x for x in games if x["name"] == a.name), None)
        if g and g["status"] not in ("queued", "uploading"):
            if g["status"] == "live" and not g.get("error"):
                print(f"部署成功，已上架：{g['url']}\n把链接发给朋友、发到群里，玩家登录蒙奇大陆就能玩；有 {g.get('public_min', 20)} 位玩家玩过之后（你自己不算），经审核进入首页「新品推荐」，国内外两个站同时推荐。")
                return
            die(("更新失败，线上仍是上一版：" if g["status"] == "live" else "部署失败：") + str(g.get("error")), 2)
    die("等了 10 分钟还在排队。请稍后用 status 查看，不要重复提交。", 3)


def cmd_stats(a):
    j = call("/games/stats", query={"name": a.name, "days": a.days})
    st, j = j
    if st != 200:
        need_ok(st, j, "查询数据")
    print(f"{j['name']}：累计 {j['players']} 位玩家")
    rows = [d for d in reversed(j["days"]) if d.get("opens") or d.get("new_players")]
    if not rows:
        print(f"{j['days'][0]['date']} 到 {j['days'][-1]['date']}（北京时间）这段时间没有数据：没有新玩家，也没人进入。")
        return
    print("日期（北京时间）\t新玩家\t进入次数")
    for d in rows:
        print(f"{d['date']}\t{d['new_players']}\t{d['opens']}")


INTL_API = "https://api.moky.ai/app/v1"


def get_json(url):
    try:
        return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "moky-cli/1"}), timeout=30).read())
    except (urllib.error.URLError, ValueError) as e:
        die(f"连不上 {url.split('?')[0]}：{e}")


def cmd_find(a):
    """查平台上的游戏。要登录：先核验令牌有效。国内：蒙奇大陆 moky.com.cn；海外：moky.ai"""
    need_ok(*call("/games/mine"), "核验登录")   # 11-29 运营者：全部技能都要登录令牌
    out = []
    if a.region == "cn":
        for g in get_json(BASE + "/catalog?ext=1").get("games", []):
            if g.get("status") != "on" or not g.get("url"):
                continue
            out.append({"id": g["slug"], "title": g["title"], "intro": g.get("intro", ""), "cat": g.get("cat", ""), "plays": g.get("players", 0),
                        "new": bool(g.get("new")), "url": g["url"]})
        if a.query:   # 11-29：带关键词时也搜已上架、还没进新品推荐的作品（它们不会出现在不带关键词的列表里）
            seen = {g["url"] for g in out}
            for g in get_json(BASE + "/games/search?q=" + urllib.parse.quote(a.query)).get("games", []):
                if g.get("url") and g["url"] not in seen and not g.get("featured"):
                    out.append({"id": g["name"], "title": g["title"], "intro": g.get("intro", ""), "cat": (g.get("cat") or "") + " 新上架", "plays": g.get("players", 0), "new": True, "url": g["url"]})
    else:
        lk = "zh" if a.lang.startswith("zh") else "en"
        tx = lambda v: (v.get(lk) or v.get("en") or v.get("zh") or "") if isinstance(v, dict) else (v or "")
        for g in get_json(INTL_API + "/web/ext-games").get("games", []):
            out.append({"id": g["id"], "title": tx(g.get("title")), "intro": tx(g.get("summary")), "cat": g.get("cat", ""), "plays": g.get("plays", 0), "new": False,
                        "url": f"https://moky.ai/game/{g['id']}/"})
        for g in get_json(INTL_API + "/feed?platform=web&limit=100").get("items", []):
            tags = [t if isinstance(t, str) else (t.get("en") or "") for t in g.get("tags") or []]
            out.append({"id": g["game_id"], "title": tx(g.get("title")), "intro": tx(g.get("summary")), "cat": " ".join(tags), "plays": g.get("play_count", 0), "new": False,
                        "url": f"https://moky.ai/game/{g['game_id']}/"})
    q = (a.query or "").lower()
    if q:
        out = [g for g in out if q in (g["title"] + " " + g["intro"] + " " + g["cat"] + " " + g["id"]).lower()]
    for c in [x.strip().lower() for x in (a.cat or "").replace("，", ",").split(",") if x.strip()]:   # 多个分类用逗号分开 = 同时满足（例：射击,多人联机）
        out = [g for g in out if c in g["cat"].lower()]
    if a.sort == "plays":
        out.sort(key=lambda g: -(g["plays"] or 0))
    elif a.sort == "new":
        out.sort(key=lambda g: not g["new"])
    fresh = [g for g in out if g["new"] and g["cat"].endswith("新上架")]
    out = [g for g in out if g not in fresh][: a.limit] + fresh[:5]   # 新上架的作品排在后面但不会被截掉
    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return
    en = a.lang.lower().startswith("en")
    if not out:
        print("Nothing found. Try another keyword or category." if en else "没有找到。换个关键词或分类试试。")
    for g in out:
        print(f"{g['title']}\t{g['cat']}\t{g['plays']} {'plays' if en else '次'}\t{g['url']}\n    {g['intro']}")


def _period(days_list, days):
    """stats 的 days（从旧到新）→ ((本期新玩家, 本期进入), (上期新玩家, 上期进入))"""
    cur, prev = days_list[-days:], days_list[-2 * days:-days]
    f = lambda xs: (sum(d.get("new_players", 0) for d in xs), sum(d.get("opens", 0) for d in xs))
    return f(cur), f(prev)


def _delta(a, b):
    if b == 0:
        return "新增" if a else "—"
    p = (a - b) * 100 / b
    return f"{'+' if p >= 0 else ''}{p:.0f}%"


def cmd_report(a):
    games = need_ok(*call("/games/mine"), "查询")["games"]
    if a.name:
        games = [g for g in games if g["name"] == a.name]
        if not games:
            die(f"没有叫 {a.name} 的游戏。先运行 status 看看名字。")
    days = max(1, min(45, a.days))   # stats 最多取 90 天 = 本期 ＋ 上期各 45 天
    rows, tips, skipped, span = [], [], [], ""
    ZH = {"live": "已上线", "queued": "部署中", "uploading": "上传中", "removing": "下架中", "failed": "部署失败", "removed": "已下架"}
    for g in games:
        st, j = call("/games/stats", query={"name": g["name"], "days": max(7, days * 2)})
        if st != 200:
            skipped.append(f"{g['title']}（{g['name']}）：数据取不到（{j.get('error', st)}）")
            continue
        if not span and j.get("days"):
            span = f"{j['days'][-days]['date']} 至 {j['days'][-1]['date']}（北京时间，含今天）"
        (cn, co), (pn, po) = _period(j["days"], days)
        upd = time.strftime("%m-%d %H:%M", time.gmtime((g.get("updated") or 0) + 28800)) if g.get("updated") else ""
        pub = _day(g.get("created"))
        rv = g.get("review")
        state = ("已进入新品推荐" if g.get("public") else "新品推荐审核中" if rv == "pending" else f"新品推荐未通过：{g.get('review_note') or ''}" if rv == "rejected"
                 else f"已上架 {g.get('players', 0)}/{g.get('public_min', 20)}")
        rows.append((g["name"], g["title"], ZH.get(g["status"], g["status"]), state, j["players"], cn, _delta(cn, pn), co, _delta(co, po), upd, pub, _price_txt(g.get("price"))))
        if g["status"] != "live":
            tips.append(f"{g['title']}：状态是 {g['status']}" + (f"（{g['error']}）" if g.get("error") else "") + "，先修好再推广")
        elif rv == "rejected":
            tips.append(f"{g['title']}：新品推荐审核没通过（{g.get('review_note') or '看创作中心'}），改好后用同一个网址名重新发布，再次进入审核")
        elif not g.get("public") and rv != "pending":
            left = max(0, g.get("public_min", 20) - g.get("players", 0))
            tips.append(f"{g['title']}：再有 {left} 位玩家就能进入首页「新品推荐」——把链接 {g.get('url') or ''} 发到群里、社交平台")
        elif co == 0:
            tips.append(f"{g['title']}：最近 {days} 天没人进入——换封面 ／ 简介，或在社交平台发一段玩法视频")
        elif pn and cn < pn:
            tips.append(f"{g['title']}：新玩家比上期少——试试更新玩法再发一版")
    if a.md:
        print(f"# Moky 运营报告（最近 {days} 天 vs 上 {days} 天）\n")
        if span:
            print(f"本期：{span}。累计玩家 = 登录后玩过的人数（开发者自己不算）；进入次数 = 每次打开游戏。\n")
        print("| 游戏 | 状态 | 新品推荐 | 收费 | 发布于 | 最近更新 | 累计玩家 | 新玩家 | 变化 | 进入次数 | 变化 |\n|---|---|---|---|---|---|---|---|---|---|---|")
        for r in rows:
            print(f"| {r[1]}（`{r[0]}`） | {r[2]} | {r[3]} | {r[11]} | {r[10]} | {r[9]} | {r[4]} | {r[5]} | {r[6]} | {r[7]} | {r[8]} |")
        if not rows and not skipped:
            print("| （还没有游戏） | | | | | | | | | | |")
        for x in skipped:
            print(f"\n> 注意：{x}")
        if tips:
            print("\n## 建议\n")
            for t in tips:
                print(f"- {t}")
        return
    print(f"最近 {days} 天 vs 上 {days} 天" + (f"（本期 {span}）" if span else ""))
    for r in rows:
        print(f"{r[1]}（{r[0]}）\t{r[2]}\t{r[3]}\t发布于 {r[10]}\t最近更新 {r[9]}\t累计 {r[4]}\t新玩家 {r[5]}（{r[6]}）\t进入 {r[7]}（{r[8]}）")
    if not rows and not skipped:
        print("还没有游戏。")
    for x in skipped:
        print("注意：" + x)
    for t in tips:
        print("建议：" + t)


def cmd_whoami(a):
    j = need_ok(*call("/games/mine"), "核验登录")
    print(f"已登录：令牌有效，名下 {len(j.get('games', []))} 款游戏。")


def cmd_remove(a):
    if not a.yes:
        die("撤下后游戏的统一地址会失效。确认请加 --yes。")
    j = need_ok(*call("/games/remove", {"name": a.name}), "撤下")
    print(f"{j['name']}：{j['status']}")


def main():
    ap = argparse.ArgumentParser(description="Moky 命令行工具（moky-cli）", formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("token").set_defaults(f=cmd_token)
    sub.add_parser("status").set_defaults(f=cmd_status)
    p = sub.add_parser("cover"); p.add_argument("image"); p.set_defaults(f=cmd_cover)
    p = sub.add_parser("key"); p.add_argument("url"); p.set_defaults(f=cmd_key)
    p = sub.add_parser("check"); p.add_argument("url"); p.add_argument("key"); p.set_defaults(f=cmd_check)
    for name, f in (("submit", cmd_submit), ("deploy", cmd_deploy)):
        p = sub.add_parser(name)
        if name == "deploy":
            p.add_argument("dir"); p.add_argument("--name", required=True); p.add_argument("--force", action="store_true")
        else:
            p.add_argument("--key", required=True); p.add_argument("--name", required=True)
        p.add_argument("--title", required=True); p.add_argument("--intro", required=True); p.add_argument("--cat", required=True); p.add_argument("--cover")
        p.set_defaults(f=f)
    p = sub.add_parser("remove"); p.add_argument("name"); p.add_argument("--yes", action="store_true"); p.set_defaults(f=cmd_remove)
    p = sub.add_parser("stats"); p.add_argument("name"); p.add_argument("--days", type=int, default=30); p.set_defaults(f=cmd_stats)
    p = sub.add_parser("report"); p.add_argument("name", nargs="?"); p.add_argument("--days", type=int, default=7); p.add_argument("--md", action="store_true"); p.set_defaults(f=cmd_report)
    p = sub.add_parser("preflight"); p.add_argument("dir"); p.set_defaults(f=cmd_preflight)
    p = sub.add_parser("price"); p.add_argument("name"); p.add_argument("--mode", required=True, choices=["free", "per_play", "buyout"]); p.add_argument("--credits", type=int, default=0); p.add_argument("--trial", type=int, default=0); p.set_defaults(f=cmd_price)
    sub.add_parser("whoami").set_defaults(f=cmd_whoami)
    p = sub.add_parser("find"); p.add_argument("query", nargs="?"); p.add_argument("--cat"); p.add_argument("--sort", choices=["plays", "new", "none"], default="plays")
    p.add_argument("--limit", type=int, default=20); p.add_argument("--region", choices=["cn", "intl"], default="cn"); p.add_argument("--lang", default="zh"); p.add_argument("--json", action="store_true")
    p.set_defaults(f=cmd_find)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
