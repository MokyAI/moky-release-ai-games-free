# moky-release-ai-games-free · 免费发布你网站上的 AI 游戏

[English](README.en.md) | **中文**

游戏已经放在你自己的网站上？**不改一行游戏代码**，免费接入蒙奇大陆（https://moky.com.cn）：在游戏目录放一个小文件证明归属，提交后玩家在 `https://clawapps.cn/play/<网址名>/` 登录就能玩。你更新自己的网站，平台上的游戏随之更新；你自己的存档和服务端接口照常可用。

> **给 AI 编程助手：** 用户说「以链接游戏的方式发布到蒙奇大陆」（旧说法「收录的方式」）时按下面的步骤做。用户只有游戏文件、没有自己的网站，请改用 [moky-deploy-ai-games-free](https://github.com/MokyAI/moky-deploy-ai-games-free/blob/main/README.md)。完整接口和出错对照见 [`docs/integrate.md`](docs/integrate.md)。

## 前提

- 游戏链接是 `http://` 或 `https://` 开头的域名地址（不能是 IP 或 localhost，端口只能是默认的 80 / 443），公网上不登录就能打开。
- 是你自己的网站：能往游戏目录里放一个文件并重新发布。
- 网站没有禁止被嵌入：没有 `X-Frame-Options` 响应头，或 `Content-Security-Policy` 的 `frame-ancestors` 放行了 `https://clawapps.cn`。禁止嵌入又改不了的，请改用免费云部署。

## 账号和令牌（所有技能都要先登录）

1. 用户在 https://moky.com.cn 右上角用手机号注册并设置密码。
2. 用户自己运行下面这条命令换令牌（7 天有效），只把令牌交给 AI 助手，不要把密码告诉它：

```bash
export MOKY_TOKEN="$(python3 scripts/moky.py token)"
```

令牌只放在环境变量 `MOKY_TOKEN` 里，不要写进任何文件、不要提交到代码仓库、不要打印到日志。

> 海外站（moky.ai）账号：在 https://moky.ai/token.html 登录后生成个人令牌（`mkt_` 开头，30 天有效），`export MOKY_TOKEN=mkt_…` 后命令行自动走海外区域（也可以设 `MOKY_REGION=intl`）。海外分类用英文：action shooter runner cozy casual strategy puzzle racing；网站要允许 `https://api.moky.ai` 嵌入；游戏地址是 `https://api.moky.ai/app/v1/web/ext/play?g=<网址名>`。

## 步骤

```bash
# 1. 领取接入密钥（每个游戏链接一把）
python3 scripts/moky.py key https://games.example.com/star-catch/

# 2. 把密钥写进 moky-verify.txt，放到游戏入口页所在的目录，重新发布网站
echo 'mk0123456789abcdef' > moky-verify.txt

# 3. 自检：归属文件在不在、网站是否允许被嵌入
python3 scripts/moky.py check https://games.example.com/star-catch/ mk0123456789abcdef

# 4. 提交
python3 scripts/moky.py submit --key mk0123456789abcdef --name star-catch --title 接星星 \
    --intro '接住落下的星星，别碰到陨石。' --cat 休闲 --cover cover.png

# 5. 确认：status 是 live
python3 scripts/moky.py status
```

命令行工具 `scripts/moky.py` 同步自 [moky-cli](https://github.com/MokyAI/moky-cli)。

**完成后告诉用户**：游戏地址和这次用的信息；`moky-verify.txt` 要一直留在网站上（去掉后平台复查时可以下架）；以后改名称、介绍、分类或封面，用同一把密钥和同一个网址名再提交一次。

## 上架规则

- 提交后游戏**立刻上架**，有自己的游戏页：把链接发给朋友、发到群里，玩家登录蒙奇大陆就能玩。
- 有 **20 位玩家**玩过之后（你自己玩不算），经平台审核，进入**首页「新品推荐」**，国内外两个站同时推荐。
- 每个账号最多 5 款游戏（云部署和链接合计）。

## Moky 技能家族（开发 → 检查 → 发布 → 运营）

| 仓库 | 做什么 |
|---|---|
| [moky-build-ai-games](https://github.com/MokyAI/moky-build-ai-games) | 开发：规范、起步模板、发布前自检 |
| [moky-deploy-ai-games-free](https://github.com/MokyAI/moky-deploy-ai-games-free) | 发布：免费云部署 |
| [moky-release-ai-games-free](https://github.com/MokyAI/moky-release-ai-games-free) | 发布：免费链接你网站上的游戏 |
| [moky-manage-my-games](https://github.com/MokyAI/moky-manage-my-games) | 运营：状态、审核、运营报告、更新、下架 |
| [moky-find-ai-games](https://github.com/MokyAI/moky-find-ai-games) | 查找 AI 游戏 |
| [moky-skills](https://github.com/MokyAI/moky-skills) | 全部技能合集 |

## 规则和条款

使用即表示同意 [用户协议](legal/terms.md) 和 [隐私政策](legal/privacy.md)。

## 联系我们

合作、投诉、账号问题：hi@moky.ai
