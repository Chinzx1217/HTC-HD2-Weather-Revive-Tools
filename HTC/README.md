# SenseRevive

> 在自己电脑上跑一个小服务器，让 **Windows Mobile 的 HTC 手机**（HD2 等）上
> 已经"死掉"的 **天气**、**股票** Sense 小工具、**HTC YouTube**、**Peep**（接 Bluesky）、
> **QuickGPS** 和 **Gmail 邮件**重新能用。
> 带一个在 **cmd 里操作的中英文菜单界面**。
>
> A tiny PC server that revives the dead **Weather** and **Stocks** HTC Sense
> widgets and the **HTC YouTube** app on **Windows Mobile** HTC phones (HD2 &
> friends), with an easy **bilingual (EN/中文) console menu**.

---

## 致谢 / Credits — 这是一个魔改版 / this is a derivative

本项目是对 **[htc-remanila](https://github.com/htc-remanila)** 项目的**魔改 /
再实现**。原项目作者整理了 HTC 老机各服务的接口规范、注册表方案和设备资料，没有他们
的研究就没有这个工具。

This project is a **derivative / re-implementation** ("魔改") of the
**[htc-remanila](https://github.com/htc-remanila)** project. All the protocol
details, registry methods and device research come from their work — full credit
to the original authors.

- 指南与资料 / Guides & resources: https://github.com/htc-remanila/resources
- 后端 / Backend: https://github.com/htc-remanila/backend

---

## 哪些能用 / What works

| 服务 / Service | HD2 原厂 ROM / stock ROM | 怎么接上 / How it's hooked up |
|---|---|---|
| **天气 / Weather** | ✅ 实测可用 / tested | 注册表 URL 覆盖 / registry URL override |
| **股票 / Stocks** | ✅ 实测可用 / tested | 注册表 URL 覆盖 / registry URL override |
| **YouTube** | 🧪 新增，**还没在真机上验证** / new, **not yet tested on a real HD2** | 手机 hosts 把 `gdata.youtube.com` 指到电脑 / phone hosts entry → this PC |
| **Peep → Bluesky** | 🧪 新增，电脑端测过 / new, PC side tested | hosts 把 `twitter.com` 指到电脑，内容来自你的 Bluesky 帐号 |
| **QuickGPS** | 🧪 新增 / new | 电脑转发 Qualcomm 的 `xtra.bin`（还在线）/ fresh `xtra.bin` |
| **邮件 Gmail / Email** | 🧪 新增，电脑端测过 / new, PC side tested | 电脑做 TLS 桥 / PC bridges old TLS → modern TLS |
| **上网 / Web browsing** | ➡️ 用现成的 [WebOne](https://github.com/atauenis/webone) | 见 [上网](#上网--web-browsing) |
| Twitter 本身 / Twitter itself | ❌ 做不到 / impossible | API 收费，所以 Peep 改接 Bluesky |
| Facebook | ❌ 做不到 / impossible | 见下面 [Facebook](#facebook) |

其他服务能不能救，见 [还能恢复什么](#还能恢复什么--what-else)。

---

## 🚀 怎么启动 / How to launch

```bat
:: Windows
py start.py
```
```bash
# macOS / Linux
python3 start.py
```

第一次运行**自动安装 Python 依赖**（Flask、requests、yfinance、yt-dlp）。
Windows 也可以双击 `install.bat`，再双击 `run.bat`。
First run **auto-installs the Python packages**. On Windows you can also
double-click `install.bat`, then `run.bat`.

```
  HTC Sense Revival  -  Weather + Stocks + YouTube

  Server : ● RUNNING   http://192.168.1.20:5000

  Services:
   ● Weather  ready   live data needs internet
   ● Stocks   ready   live data needs internet
   ● YouTube  ready   no-key mode (yt-dlp)

  [s] start/stop  [r] refresh  [l] logs  [g] guide  [p] port  [L] 中文  [q] quit
```

| 键 / Key | 作用 / What it does |
|---|---|
| `s` | 启动 / 停止服务器 — start / stop |
| `r` | 刷新状态 — refresh |
| `l` | 服务器日志：**手机请求了什么都会显示在这里** — logs: every request from the phone shows here |
| `g` | 设置指南（含按你的 IP 生成好的注册表值）— setup guide with your IP filled in |
| `p` | 改端口 — change the port |
| `L` | 中文 ⇄ English |
| `q` | 退出 — quit |

不要菜单 / headless：`py app.py`

---

## 需要准备 / Requirements

- 和手机**同一个 Wi-Fi** 的电脑（Windows / macOS / Linux），**Python 3.10+**
- 手机上的**注册表编辑器** / a registry editor on the phone:
  [TRE](https://github.com/htc-remanila/resources/raw/refs/heads/main/files/TRE.zip)（机上 / on device）或
  [CeRegEditor](https://github.com/htc-remanila/resources/raw/refs/heads/main/files/CeRegEdit.exe)（经 ActiveSync）
- **只有 YouTube 需要 / YouTube only:**
  - **ffmpeg**（转码 / transcoding）
    - Windows: `winget install Gyan.FFmpeg`，或下载后在 `config.py` 里把 `FFMPEG` 设成 `ffmpeg.exe` 的完整路径
    - macOS: `brew install ffmpeg` · Linux: `sudo apt install ffmpeg`
  - 电脑的 **80 端口**空着（见下）/ port **80** free on the PC
  - 建议装 **[deno](https://deno.com)**：yt-dlp 现在靠它解 YouTube 的签名，没有它有些视频会下载失败。
    Recommended: yt-dlp now needs a JS runtime (deno) for many YouTube videos.

---

## 天气 + 股票 / Weather + Stocks

1. 菜单显示 `● RUNNING` 后，先在**电脑浏览器**开 `http://你的IP:5000/getstocks`，有响应就对了。
2. 手机注册表进到 `HKEY_CURRENT_USER\Software\HTC\Manila`，新建三个**字符串值**
   （把 `192.168.1.20:5000` 换成菜单显示的 ip:端口，`%s` / `%ls` 照抄）：

```
StockData.ServerURLOverride      = http://192.168.1.20:5000/getstocks?imei=TEST&apptype=finance&src=HTC01
Weather.ServerURLGeoCodeOverride = http://192.168.1.20:5000/getweather?ac=TR2cra9U&lat=%s&lon=%s
Weather.ServerURLOverride        = http://192.168.1.20:5000/getstaticweather?locCode=%ls&ac=TR2cra9U&version=1&device=innovation
```

3. 重启手机。菜单按 `[g]` 会显示按你 IP 生成好的这三条。

---

## YouTube

### 原理 / How it works

HD2 的 HTC YouTube 程序**没有**注册表可以改服务器地址（所以原项目标成"要刷 ROM"）。
它写死去连 `http://gdata.youtube.com`（2009 年的 GData v2 接口，早已关闭）。
但 Windows Mobile 有一个系统级的 **hosts 表**（注册表 `HKLM\Comm\Tcpip\Hosts`），
可以把这个域名指到你的电脑 —— **不用刷 ROM**。

The HD2's HTC YouTube app has **no** registry override for its server (that's
why htc-remanila rates it "needs custom ROM"). It always calls
`http://gdata.youtube.com` (the GData v2 API, shut down years ago). Windows
Mobile has a system **hosts table** (`HKLM\Comm\Tcpip\Hosts`) that can point
that name at your PC — **no ROM flashing**.

```
HD2 YouTube app ──http──> gdata.youtube.com:80  (hosts → your PC)
                           │  SenseRevive answers the old GData v2 feeds
                           │  (most viewed, search, related, channel)
                           ▼
                 yt-dlp downloads the video → ffmpeg converts it to
                 H.264 Baseline + AAC (640×360 .mp4 / 320×240 .3gp)
                           ▼
HD2 plays  http://your-PC:5000/yt/video/<id>.mp4
```

- 列表、搜索、相关视频、频道上传 / lists, search, related, channel uploads ✅
- 缩略图经电脑转成 http（HD2 不支持现在的 HTTPS）/ thumbnails re-served over plain http ✅
- 每个视频**第一次播放要等**电脑下载+转码（3 分钟的视频约 10–30 秒），之后有缓存；
  每个列表前 `YT_PREFETCH` 个视频会提前转好。
  The **first play of each video waits** for download + convert; the first
  `YT_PREFETCH` videos of every list are converted in advance.
- 登录、评论、评分、上传：不支持 / sign-in, comments, rating, upload: not supported

### 设置 / Setup

**1. 电脑：80 端口 + 防火墙 / PC: port 80 + firewall**

`py start.py` 时服务器会**同时**监听 `:5000` 和 `:80`。菜单里 YouTube 那行要显示
`ready`；如果显示 `port 80 busy`，说明 80 被占用了（常见：IIS、Skype 旧版、
"World Wide Web Publishing" 服务），先关掉它。
Windows 第一次运行弹出防火墙提示时选**允许**（专用网络）。

The server listens on `:5000` **and** `:80`. The YouTube row must say
`ready`; `port 80 busy` means something else owns port 80 (IIS etc.) — stop it.
Allow Python through the Windows firewall when asked.

> macOS/Linux 绑定 80 需要 root：`sudo python3 start.py`，或直接把 `PORT` 设为 80。

**2. 手机：hosts 指到电脑 / Phone: hosts entries → PC**

**简单方法 / easy way —** 手机浏览器打开：
```
http://192.168.1.20:5000/hd2        ← 换成你的 ip:端口 / your ip:port
```
点 **youtube-on.cab** 安装（这个 cab 只写注册表的 hosts 键，没有程序）。
还原就装同一页的 **youtube-off.cab**。

Tap **youtube-on.cab** and install it (it only writes the hosts registry keys).
**youtube-off.cab** on the same page removes them.

**手动方法 / by hand (TRE) —** 对 `gdata.youtube.com` 和 `www.google.com`
**各**建一个键：
```
HKEY_LOCAL_MACHINE\Comm\Tcpip\Hosts\gdata.youtube.com
    ipaddr      (Binary) = C0 A8 01 14                ← 你电脑 IP 的 4 个字节（十六进制）
    ExpireTime  (Binary) = 99 99 99 99 99 99 99 99
HKEY_LOCAL_MACHINE\Comm\Tcpip\Hosts\www.google.com
    （同上 / same values）
```
`C0 A8 01 14` = 192.168.1.20。菜单按 `[g]` 会**按你的 IP 算好**这串字节。
Press `[g]` in the menu — it prints the bytes for your IP.

> `www.google.com` 是给程序第一次启动时的"注册设备"请求用的。指过来以后手机浏览器
> 就打不开 Google 首页了；不需要的话可以在 `config.py` 的 `HOSTS_GROUPS["youtube"]` 里删掉它再试。
> `www.google.com` is for the app's first-run "register device" call; while it's
> redirected the phone's browser can't open google.com. Remove it from
> `HOSTS_GROUPS["youtube"]` if YouTube works without it.

**3. 软重启手机，打开 YouTube。/ Soft-reset the phone, open YouTube.**

### 有没有 API key 都行 / API key optional

- **不填 key**（默认）：全部通过 yt-dlp。"最多观看"显示 `YT_HOME_QUERY` 的搜索结果
  （YouTube 已经取消了公开的热门页）。
- **填 key**：在 `config.py` 填 `YOUTUBE_API_KEY`（或环境变量 `SR_YT_KEY`），
  "最多观看"变成真正的 `YT_REGION` 地区热门。key 在
  [Google Cloud Console](https://console.cloud.google.com/) 免费申请（启用 YouTube Data API v3）。
  **不要把 key 提交到 GitHub。**

### 排错 / Troubleshooting YouTube

打开菜单 `[l]` 日志，在手机上开 YouTube，看出现什么：

| 日志 / Log | 意思 / Meaning |
|---|---|
| 什么都没有 / nothing | hosts 没生效：确认装了 cab / 键名拼写，**软重启**；手机和电脑同一 Wi-Fi；防火墙放行 80 |
| `[req] gdata.youtube.com GET /feeds/api/...` | ✅ 接上了 / hooked up |
| `[req] www.google.com POST /youtube/accounts/...` | ✅ 注册请求接上了 / registration reached us |
| 有请求但 404 | 程序请求了一个还没实现的地址 —— 把这行日志发出来，就能补上 / the app asked for an endpoint we don't serve yet — post the log line |
| `[youtube] video ... failed` | 下载/转码失败：装 ffmpeg / deno；`py -m pip install -U yt-dlp` 更新 |
| 只有 `CONNECT` / 443 | 这个程序版本用 HTTPS，hosts 方法不够，需要另外装证书（未做）/ the app uses HTTPS; not handled |

> ⚠️ 诚实说明：YouTube 部分在电脑上全部测过（GData 订阅源、缩略图、下载、转码、
> 断点续传 Range），但**还没在 HD2 真机上验证**。HTC 程序具体请求哪些域名/地址，
> 以日志为准。
> Honest note: everything is tested on the PC side (feeds, thumbnails, download,
> transcode, Range requests), but **not yet on a real HD2**. The logs tell you
> exactly what the app asks for.

---

## Peep（HTC 的 Twitter 程序）→ Bluesky

Twitter/X 的 API 现在收费，旧接口全关了，**Twitter 本身救不回来**。但 Peep 是用
**明文 HTTP** 连 `twitter.com` 的（2011 年的安全公告
[TAD-2011-001](https://seclists.org/bugtraq/2011/Feb/31) 记录了它的请求），所以可以
用 hosts 把它接到电脑，电脑再换成 **Bluesky**（免费、开放、玩法跟以前的 Twitter 几乎一样）。

Twitter's API is paid now, so Twitter itself can't come back. But Peep talks
**plain HTTP** to `twitter.com` (documented in advisory TAD-2011-001), so the
hosts trick sends it to this PC, which serves your **Bluesky** account in the
2010 Twitter API format.

| Peep 里 / In Peep | Bluesky |
|---|---|
| 时间线 / Timeline | 你关注的人（Following） |
| @提到我 / Mentions | 通知里的提及、回复、引用 |
| 发推 / Tweet、回复 / Reply | 发帖、回复（Bluesky 上限 300 字） |
| 收藏 / Favorite | 点赞 Like |
| 转推 / Retweet | 转发 Repost |
| 个人资料、头像 / Profiles, avatars | ✅（头像转成 JPEG 走 http） |
| 图片 / Pictures | 文字后面加 `[pic: http://电脑/tw/pic/…]`，点开用浏览器看 |
| 私信 / DMs | ❌ 空的（Bluesky 私信要另外的权限） |

**设置 / Setup**
1. Bluesky App：设置 → 隐私与安全 → **应用专用密码** → 新建一个。
   Bluesky: Settings → Privacy and security → **App passwords** → add.
2. 手机浏览器开 `http://电脑IP:5000/hd2` → 安装 **peep-on.cab**
   （把 `twitter.com`、`api.twitter.com`、`search.twitter.com` 指到电脑），软重启。
3. 打开 Peep 登录：用户名填 Bluesky 帐号（如 `name.bsky.social`），密码填应用专用密码。

> 🧪 电脑端测过：OAuth 登录流程、密码错误提示、真实 Bluesky 帖子转成 Twitter 格式
> （JSON 和 XML）、头像、未登录返回 401。**登录后的读写（时间线、发帖、点赞）没有用真
> 帐号测过**，也没在 HD2 上试过。Peep 登录页是"抓网页"的方式，如果登录卡住，把 `[l]` 日志
> 和 `cache/unknown.log` 发出来就能对上。

---

## QuickGPS

HD2 的 GPS 芯片（Qualcomm）用 **gpsOneXTRA** 辅助数据 `xtra.bin` 加速定位。
Qualcomm 的服务器**现在还在**用明文 HTTP 提供（`xtra1.gpsonextra.net`、
`xtrapath1.izatcloud.net`），HTC 自己的下载服务器才是死掉的那个。

SenseRevive 对任何 `…/xtra.bin`、`xtra2.bin` 请求都回最新数据（每小时更新）。

- 看 `HKEY_LOCAL_MACHINE\Software\HTC\QuickGPS` 下面的子键（`0`、`1`、`2`），里面是
  QuickGPS 去下载的服务器。改成你电脑的 IP（端口 80），或者如果是域名，就把那个域名
  加进 `config.py` 的 `HOSTS_GROUPS` 用 cab 指过来。
- 然后打开 QuickGPS 点下载，`[l]` 日志里出现 `[gps] served xtra.bin` 就成功了。
- 如果日志里是 `[404]`，`cache/unknown.log` 会记下它要的地址。

> 🧪 电脑端测过（两个文件都能取到），HD2 上的 QuickGPS 注册表格式没有亲眼看过，
> 所以这一步要你在手机上看一下。

---

## 找出还能救的东西 / Finding what else can be revived

- 手机请求了本工具**还不认识**的 HTTP 地址 → 完整记录到 **`cache/unknown.log`**
  （地址、header、内容；不记密码头）。
- 手机试图用 **HTTPS** 连某个域名 → 443 端口的嗅探器记下**域名**（`[https] … tried
  HTTPS to xxx`），说明那个功能需要证书，hosts 方法不够。
- Every unknown HTTP request is saved to `cache/unknown.log`; HTTPS attempts are
  logged by hostname. Send those and the next feature can be added.

---

## 邮件 / Email (Gmail)

WM 6.5 只会 SSL 3.0 / TLS 1.0，Gmail 早就不接受了，所以 Outlook Mobile 收不了信。
SenseRevive 在电脑上开两个端口：手机**不加密**连电脑（只在你家 Wi-Fi 里），
电脑再用现代 TLS 连 Gmail，内容原封不动转过去。只接受局域网地址的连接。

WM 6.5 only speaks TLS 1.0, which Gmail refuses. The phone connects to the PC
**without SSL** (on your LAN only); the PC talks modern TLS to Gmail and passes
everything through. Only private-LAN clients are accepted.

```
phone --IMAP--> PC:1143 ==TLS==> imap.gmail.com:993
phone --SMTP--> PC:1025 ==TLS==> smtp.gmail.com:465
```

1. Gmail 开**两步验证**，再到 <https://myaccount.google.com/apppasswords> 建一个
   **应用专用密码**（16 位）。普通密码不能用。
   Turn on 2-Step Verification and create an **App password**; your normal
   password won't work.
2. 手机：短信/邮件 → 新建电子邮件帐户 → 输入地址 → **跳过自动设置** → 其他 (POP3/IMAP)：

| 项目 / Field | 填 / Value |
|---|---|
| 帐户类型 / Account type | IMAP4 |
| 收件服务器 / Incoming | `192.168.1.20:1143`（你的电脑 IP）·  SSL **关 / off** |
| 发件服务器 / Outgoing | `192.168.1.20:1025` · SSL **关 / off** · 需要验证 **开 / on** |
| 用户名 / User | `你@gmail.com` |
| 密码 / Password | 应用专用密码 / the App password |

3. 菜单里 `IMAP`、`SMTP` 两行显示 `ready` 就对了；按 `[l]` 能看到手机连进来。

> 端口可在 `config.py` 的 `MAIL_BRIDGES` 改；也能加别家（如 `imap.mail.yahoo.com`）。
> Outlook.com / Hotmail **不行**：微软 2024 年起 IMAP 只收 OAuth 登录，老手机不支持。
> 🧪 电脑端测过（Gmail 的 IMAP/SMTP 应答都正常通过），还没在 HD2 真机上收过信。

---

## 上网 / Web browsing

HD2 的 Opera Mobile / IE Mobile 打不开现在的 HTTPS 网站。不用自己写，直接用现成的
**[WebOne](https://github.com/atauenis/webone)**（专门给老浏览器的代理，Windows 可用）：

1. 电脑装 WebOne 并运行（默认端口 8080）。
2. 手机：设置 → 连接 → Wi-Fi → 代理设置，HTTP 代理填 `电脑IP:8080`；
   或者不设代理，直接打开 `http://电脑IP:8080/https://网址`。
3. 它会把 HTTPS 网站转成老浏览器能看的 HTTP，图片也会转格式。

WebOne 的作者提醒有些 Windows Mobile 版本的代理设置有 bug，代理不行就用第二种网址写法。
太复杂的网站（Facebook 等）可以改用 [WRP](https://github.com/tenox7/wrp)（整页渲染成图片）。

---

## 还能恢复什么 / What else?

| HD2 上的东西 / Feature | 能不能 / Possible? | 说明 / Notes |
|---|---|---|
| 天气 / 股票 / YouTube / Gmail | ✅ 本工具 | 见上 |
| Peep | ✅ 本工具，接 Bluesky | Twitter 本身收费，救不了 |
| QuickGPS | ✅ 本工具 | 要在手机上把下载服务器指过来，见上 |
| 浏览器上网 | ✅ WebOne / WRP | 见上 |
| Windows Live Messenger | ❌ | 复活服务器 Escargot 不支持 WM 版 |
| Facebook | ❌ | 见下 |
| Outlook.com / Hotmail / Exchange 同步 | ❌ | 微软只收 OAuth / 新协议 |
| Google 地图 for WM | ❌ | 旧地图接口已关 |
| Windows Marketplace / My Phone | ❌ | 微软服务已关（老 .cab 程序还能装） |

---

## Facebook

**做不到，也不是本工具能补的。/ Not possible.**

- HTC Sense 2.5 的 Facebook 用的是 Facebook **旧 REST API**（`api.facebook.com/restserver.php`），
  早就整个关掉了；
- 现在的 Graph API **不允许**第三方程序读好友动态、也**不能**发状态（`publish_actions` 2018 年取消），
  所以就算做一个假服务器，也拿不到真的 Facebook 内容；
- 登录走的是 HTTPS + 旧 TLS，Facebook 早就不接受了。

**替代 / alternative：** 用"渲染代理"在手机浏览器里看网页版 Facebook（或者 YouTube 网页），例如
[WRP – Web Rendering Proxy](https://github.com/tenox7/wrp)：电脑跑一个真正的 Chrome，
把网页渲染成图片 + 可点击的图片地图发给老浏览器。手机 Opera Mobile / IE Mobile 把 HTTP
代理设成电脑的 ip:端口即可。慢，但能看、能点。（不在本仓库内，未测。）

---

## 改端口 / Changing the port

1. 菜单按 `[p]`；2. 改 `config.py` 的 `PORT`；3. `SR_PORT=8080 py start.py`。
改了以后**天气/股票的注册表 URL 也要改**。YouTube 不受影响（固定 80）。
After changing it, update the Weather/Stocks registry URLs. YouTube always uses 80.

---

## 常见问题 / Troubleshooting

| 现象 / Symptom | 处理 / Fix |
|---|---|
| **手机全都不亮** | 先在电脑浏览器开 `http://你的IP:端口/getstocks` |
| **连不上** | ① 同一 Wi-Fi ② **Windows 防火墙放行 Python** ③ 注册表 ip:端口跟菜单一样 |
| 天气/股票没数据 | 要联网（Open-Meteo / yfinance） |
| YouTube 那行 `missing: ffmpeg` | 装 ffmpeg，或在 `config.py` 填 `FFMPEG` 完整路径 |
| YouTube 那行 `port 80 busy` | 关掉占用 80 的程序（IIS 等） |
| 菜单乱码 | 老终端不支持方框线，不影响功能 |

---

## 项目结构 / Project layout

```
HTC/
├── start.py        ← 启动这个（带菜单）/ run this
├── app.py          ← 无菜单模式 / headless
├── config.py       ← 设置（IP / 端口 / 语言 / YouTube）/ settings
├── i18n.py         ← 中英文 / EN-ZH strings
├── dashboard.py    ← 命令行界面 / console UI
├── runtime.py      ← 服务器控制、80 端口、状态 / server control, port 80, status
├── loader.py       ← 加载模块 / loads modules
├── discovery.py    ← 记录每个请求（排错用）/ request logger
├── mailbridge.py   ← Gmail IMAP/SMTP 的 TLS 桥 / mail TLS bridge
├── hosts.py        ← 生成手机 hosts 的 .cab / builds the hosts .cab files
├── sniff443.py     ← 记录手机想走 HTTPS 的域名 / logs HTTPS hostnames
├── twitter/        ← Peep：2010 Twitter API ← Bluesky
├── gps/            ← QuickGPS 的 xtra.bin
├── bootstrap.py    ← 自动装依赖 / auto-installs deps
├── weather/        ← 天气（Open-Meteo / Nominatim, 免 key）
├── stocks/         ← 股票（yfinance, 免 key）
├── youtube/        ← YouTube GData v2 模拟 + yt-dlp + ffmpeg、/hd2 安装页
├── web/ + templates/  ← 状态页和 XML 模板 / status page, XML templates
└── cache/          ← 视频/缩略图缓存（自动清理，VIDEO_KEEP_DAYS）/ video cache
```

---

## 免责 / Disclaimer

仅供个人在自己设备上做复古折腾。请遵守各数据源（含 YouTube）的服务条款及当地法律。
For personal retro-tinkering on your own devices. Respect each source's ToS.

## License

MIT — 见 [LICENSE](LICENSE)。魔改自 [htc-remanila](https://github.com/htc-remanila)，特此致谢。
