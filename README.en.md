# moky-release-ai-games-free · release your self-hosted AI game for free

**English** | [中文](README.md)

Already host your game on your own site? Plug it into Moky **for free without changing any game code**: drop a small proof file next to the game, submit, and players sign in and play it on Moky — at `https://api.moky.ai/app/v1/web/ext/play?g=<name>` with a moky.ai account (international), or `https://clawapps.cn/play/<name>/` with a moky.com.cn account (China). Update your site and Moky updates with it; your saves and back-end keep working.

> **For AI coding agents:** use this when the user says 「以链接游戏的方式」 (old wording 「收录的方式」). If they only have game files and no site, use [moky-deploy-ai-games-free](https://github.com/MokyAI/moky-deploy-ai-games-free/blob/main/README.en.md). Every API call and error code: [`docs/integrate.md`](docs/integrate.md) (Chinese).

## Requirements

- A public `http(s)://` domain URL (no IP or localhost, default ports only) that opens without sign-in.
- Your own site — you can add a file to the game's directory and republish.
- The site allows framing: no `X-Frame-Options`, or CSP `frame-ancestors` allows `https://api.moky.ai` (international) / `https://clawapps.cn` (China). If you can't change that, use free cloud deploy.

## Account and token (every skill requires sign-in)

**International (moky.ai):** the user signs in at https://moky.ai/token.html, creates a personal token (`mkt_…`, valid 30 days) and gives only the token to the AI agent:

```bash
export MOKY_TOKEN=mkt_...        # the CLI switches to the international region automatically
```

**China (moky.com.cn):** the user registers at https://moky.com.cn with a phone number, then runs this themselves (token valid 7 days) — never share the password:

```bash
export MOKY_TOKEN="$(python3 scripts/moky.py token)"
```

Keep the token in the `MOKY_TOKEN` environment variable only — never in files, commits or logs. To force a region, set `MOKY_REGION=intl` or `MOKY_REGION=cn`.

## Steps

```bash
python3 scripts/moky.py key https://games.example.com/star-catch/          # get a key
echo 'mk0123456789abcdef' > moky-verify.txt                                # put it in the game directory, republish
python3 scripts/moky.py check https://games.example.com/star-catch/ mk0123456789abcdef
python3 scripts/moky.py submit --key mk0123456789abcdef --name star-catch --title "Star Catch" \
    --intro 'Catch the falling stars, dodge the meteors.' --cat casual --cover cover.png
python3 scripts/moky.py status                                             # status should be live
```

Categories — international: `action shooter runner cozy casual strategy puzzle racing`; China: `动作 射击 跑酷 治愈 休闲 策略 解谜 竞速`. The cover is a PNG/JPG/WebP, at least 480 px on the short side.

## Rules

- Your game is **live right away** with its own page: share the link and anyone with a Moky account can play.
- Once **20 players** have played it (not counting you), it's reviewed and **featured in New Releases** on the home page of both Moky sites (China and international).
- Up to 5 games per account (deploy + link combined).
- Keep `moky-verify.txt` online; Moky may take the game down if it disappears.

## The Moky skill family (build → check → publish → grow)

| Repo | What it does |
|---|---|
| [moky-build-ai-games](https://github.com/MokyAI/moky-build-ai-games) | Build: requirements, starter template, pre-flight check |
| [moky-deploy-ai-games-free](https://github.com/MokyAI/moky-deploy-ai-games-free) | Publish: free cloud deploy |
| [moky-release-ai-games-free](https://github.com/MokyAI/moky-release-ai-games-free) | Publish: link a game on your own site, free |
| [moky-manage-my-games](https://github.com/MokyAI/moky-manage-my-games) | Grow: status, review, reports, updates, take-down |
| [moky-find-ai-games](https://github.com/MokyAI/moky-find-ai-games) | Find AI games |
| [moky-skills](https://github.com/MokyAI/moky-skills) | Every skill in one place |

## Terms

By using this you agree to the [Terms](legal/terms.md) and [Privacy Policy](legal/privacy.md) (Chinese).

## Contact

Partnerships, complaints, account issues: hi@moky.ai
