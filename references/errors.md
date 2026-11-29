# Error codes — Moky free link

Every API error comes back as JSON with an `error` field (sometimes a `reason` too). Look it up here and do what the last column says.

| `error` | What it means | What to do |
|---|---|---|
| `login_required` | No token, or it expired (HTTP 401) | Ask the user to run `python3 scripts/moky.py token` again |
| `bad_name` / `name_reserved` / `name_taken` | The name isn't valid kebab-case (lowercase letter first, 3–31 chars), is reserved, or is taken | Pick another name |
| `bad_title` / `bad_intro` / `bad_cat` | Title 1–30 chars, intro 2–200 chars, category one of 动作 射击 跑酷 治愈 休闲 策略 解谜 竞速 | Fix the field |
| `cover_required` | First submission without a cover, or the cover token was already used | Upload the cover again |
| `bad_cover` / `cover_size` / `cover_too_large` | Cover must be PNG/JPG/WebP, short side ≥ 480 px, ≤ 2 MB | Use another image |
| `too_many` / `too_many_games` | Too many requests today, or the 5-games-per-account limit | Try tomorrow, or ask the user to remove an unused game |
| `bad_url` | The game URL doesn't meet the requirements | Use a public http(s) domain URL with a default port |
| `url_taken` | Another account already linked this URL | Ask the user to confirm it's theirs; if so, contact hi@moky.ai |
| `key_not_found` | The key doesn't exist or belongs to another account | Get a new key with this account |
| `proof_missing` | `moky-verify.txt` can't be fetched (see `proof_url` in the reply) | Make sure that exact URL opens, then retry |
| `proof_mismatch` | The file doesn't contain this key | Put the key from step 2 in the file and republish |
| `not_embeddable` | The site forbids framing (`x_frame_options` / `frame_ancestors`) | Allow `https://clawapps.cn` as a frame ancestor; if impossible, use moky-deploy |
| `fetch_failed` | DNS, TLS, non-200, private address, non-default port or too many redirects | Fix what the reason says: public, reachable, default port, valid certificate |
| `bad_response` / cannot connect | Network problem or the site is busy | Wait a moment and retry once; don't loop |
