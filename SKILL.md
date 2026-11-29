---
name: moky-release
description: "Link a web game that already lives on the user's own website to Moky (蒙奇大陆) for free, without changing any game code: put a moky-verify.txt proof file next to the game, submit, and players sign in and play it on clawapps.cn. Requires the user's Moky login token (MOKY_TOKEN). Use this whenever the user says 「以链接游戏的方式」 or the old wording 「收录的方式」, wants to list or submit an existing game URL on Moky, or has a playable link on a site they control and wants it on 蒙奇大陆."
compatibility: "Python 3.8+ (standard library only) and network access to clawapps.cn."
---

# Moky free release (game on your own site)

Keep the game on the user's own site and plug it into Moky without touching game code. Players open `https://clawapps.cn/play/NAME/`, sign in, and the game runs embedded; the user's own saves and back-end keep working, and updating their site updates the game on Moky.

## Before you start: sign in (required)

Every Moky skill acts on the user's own Moky account, so it needs their login token.

1. The user registers at https://moky.com.cn (phone number + password) if they haven't.
2. Ask the user to run this themselves and hand you only the token — never ask for, type or store their password:

   ```bash
   export MOKY_TOKEN="$(python3 scripts/moky.py token)"
   ```

3. Tokens last 7 days. Keep the token in the `MOKY_TOKEN` environment variable only: never write it to a file, a commit or a log. If a command answers `login_required` (HTTP 401), the token is missing or expired: ask the user to sign in again instead of retrying.

## When to use this skill

- The game already has a public URL on a site the user controls.
- The user says 「以链接游戏的方式」 (or 「收录的方式」).
- The game needs its own back-end or multiplayer server (cloud deploy can't host that).

When the request is really about something else, hand over to the sibling skill instead (skill name → repo to install):

| The user wants to… | Skill | Repo |
|---|---|---|
| make a web game (or fix one) so it runs on Moky | moky-build | MokyAI/moky-build-ai-games |
| host a finished game's files on Moky | moky-deploy | MokyAI/moky-deploy-ai-games-free |
| plug a game already on their own site into Moky | moky-release | MokyAI/moky-release-ai-games-free |
| check status, review, stats, reports; update or take down | moky-manage | MokyAI/moky-manage-my-games |
| find games to play | moky-find | MokyAI/moky-find-ai-games |

Answer the user in their own language; the tool prints Chinese, so translate what you report when the user writes in another language.

## Steps

1. Check the requirements: a public `http(s)://` domain URL (no IP or localhost, default ports only) that opens without sign-in; the user can add a file to the game's directory and republish; the site allows framing (no `X-Frame-Options`, or CSP `frame-ancestors` allows `https://clawapps.cn`). If framing can't be allowed, switch to moky-deploy.
2. Get a key for that exact URL:

   ```bash
   python3 scripts/moky.py key https://games.example.com/star-catch/
   ```

3. Write the key into `moky-verify.txt` in the game's directory and republish the site, so `https://games.example.com/star-catch/moky-verify.txt` returns the key.
4. Self-check, fix anything it reports:

   ```bash
   python3 scripts/moky.py check https://games.example.com/star-catch/ mk0123456789abcdef
   ```

5. Submit:

   ```bash
   python3 scripts/moky.py submit --key mk0123456789abcdef --name star-catch --title 接星星 \
       --intro '接住落下的星星，别碰到陨石。' --cat 休闲 --cover cover.png
   ```

6. Confirm the result with `python3 scripts/moky.py status` (status `live`) before reporting success.

The full Chinese walk-through with raw `curl` calls is in `docs/integrate.md`.

When the user is not around to answer questions, choose sensible values yourself, finish the job, and list every value you chose in the report.

## Report back to the user

Always tell the user:

- the play URL `https://clawapps.cn/play/NAME/` and the values you used;
- that `moky-verify.txt` must stay on their site (Moky may take the game down if it disappears);
- that the game is live now: share the play URL and anyone with a Moky account can play; after 20 players (not counting the developer) it is reviewed and featured in New Releases (新品推荐) on the home page of both Moky sites. Say it this way — never describe the game as "private" or "not public";
- to change title, intro, category or cover later, submit again with the same key and name.

## If something fails

Look up the error code in `references/errors.md` and follow its fix. Don't loop on the same failing call; if the fix needs the user (sign in again, change their website), stop and tell them exactly what to do. Platform-side errors mean "try again later" — don't resubmit repeatedly.

## Safety

- Never print, store or commit the token or password. The `mk…` key is not a secret — it lives in a public file.
- Don't change the user's website beyond adding `moky-verify.txt` unless they ask.
