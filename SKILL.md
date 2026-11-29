---
name: moky-link
description: Link a web game hosted on the user's own site to Moky (蒙奇大陆) for free, without changing game code — put a moky-verify.txt proof file next to the game, submit, and it becomes playable at clawapps.cn/play/<name>/. Use when the user asks to publish to 蒙奇大陆 「以链接游戏的方式」 (old wording 「收录的方式」), or the game already has a public URL on a site they control.
---

# Moky free link

Full guide: `README.md` (Chinese) / `README.en.md`; every API call and error code: `docs/integrate.md`.

1. Requirements: a public http(s) domain URL (no IP/localhost), a site the user can add a file to, and the site must allow framing (no `X-Frame-Options`; CSP `frame-ancestors` allows `https://clawapps.cn`). Otherwise use the moky-deploy skill.
2. Token: the user runs `export MOKY_TOKEN="$(python3 scripts/moky.py token)"` themselves.
3. `python3 scripts/moky.py key <game-url>` → write the key into `moky-verify.txt` in the game's directory and republish the site.
4. `python3 scripts/moky.py check <game-url> <key>` → fix anything it reports.
5. `python3 scripts/moky.py submit --key <key> --name <name> --title <title> --intro <intro> --cat <分类> --cover cover.png`
6. `python3 scripts/moky.py status` → `live`. Tell the user the URL, that `moky-verify.txt` must stay online, and the private → 20 players → review rule.
