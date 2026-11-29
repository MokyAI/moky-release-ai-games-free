# moky-link-ai-games-free · link your AI game for free

**English** | [中文](README.md)

Already host your game on your own site? Plug it into Moky (https://moky.com.cn) **for free without changing any game code**: drop a small proof file next to the game, submit, and players sign in and play at `https://clawapps.cn/play/<name>/`. Update your site and Moky updates with it; your saves and back-end keep working.

> **For AI coding agents:** use this when the user says 「以链接游戏的方式」 (old wording 「收录的方式」). If they only have game files and no site, use [moky-deploy-ai-games-free](https://github.com/MokyAI/moky-deploy-ai-games-free/blob/main/README.en.md). Every API call and error code: [`docs/integrate.md`](docs/integrate.md) (Chinese).

## Requirements

- A public `http(s)://` domain URL (no IP or localhost, default ports only) that opens without sign-in.
- Your own site — you can add a file to the game's directory and republish.
- The site allows framing: no `X-Frame-Options`, or CSP `frame-ancestors` allows `https://clawapps.cn`. If you can't change that, use free cloud deploy.

## Account and token (same for every skill that needs sign-in)

1. The user registers at https://moky.com.cn with a phone number and sets a password.
2. The user runs this themselves to get a token (valid 7 days) and gives only the token to the AI agent — never the password:

```bash
export MOKY_TOKEN="$(python3 scripts/moky.py token)"
```

Keep the token in the `MOKY_TOKEN` environment variable only — never in files, commits or logs.

> Account skills currently work with Moky China (moky.com.cn) accounts. `--region intl` for moky.ai accounts will be added once its token API is live.

## Steps

```bash
python3 scripts/moky.py key https://games.example.com/star-catch/          # get a key
echo 'mk0123456789abcdef' > moky-verify.txt                                # put it in the game directory, republish
python3 scripts/moky.py check https://games.example.com/star-catch/ mk0123456789abcdef
python3 scripts/moky.py submit --key mk0123456789abcdef --name star-catch --title "Star Catch" \
    --intro 'Catch the falling stars, dodge the meteors.' --cat 休闲 --cover cover.png
python3 scripts/moky.py status                                             # status should be live
```

## Rules

- A new game starts **private**: players must sign in to play. After **20 players** (not counting you) it goes to **review**; once approved it goes public on the home page of both Moky sites (China and international).
- Up to 5 games per account (deploy + link combined).
- Keep `moky-verify.txt` online; Moky may take the game down if it disappears.

## The Moky skill family

| Repo | What it does | Sign-in |
|---|---|---|
| [moky-deploy-ai-games-free](https://github.com/MokyAI/moky-deploy-ai-games-free) | Free cloud deploy — hand your game files to Moky | Yes |
| [moky-link-ai-games-free](https://github.com/MokyAI/moky-link-ai-games-free) | Free link — keep the game on your own site, plug it into Moky | Yes |
| [moky-manage-my-games](https://github.com/MokyAI/moky-manage-my-games) | Manage your games — status, stats, updates, take-down, API | Yes |
| [moky-find-ai-games](https://github.com/MokyAI/moky-find-ai-games) | Find AI games to play | No |
| [moky-create-ai-games](https://github.com/MokyAI/moky-create-ai-games) | Image / novel / video → game (coming soon) | Yes |
| [moky-cli](https://github.com/MokyAI/moky-cli) | The command-line tool every skill uses | — |
| [moky-skills](https://github.com/MokyAI/moky-skills) | All skills in one install | — |

## Terms

By using this you agree to the [Terms](legal/terms.md) and [Privacy Policy](legal/privacy.md) (Chinese).

## Contact

Partnerships, complaints, account issues: hi@moky.ai
