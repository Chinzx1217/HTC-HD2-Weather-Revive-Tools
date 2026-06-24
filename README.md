[README.md](https://github.com/user-attachments/files/29300460/README.md)
# SenseRevive

> 在自己电脑上跑一个小服务器，让 **Windows Mobile 的 HTC 手机**（HD2 等）上
> 已经"死掉"的 **天气**和**股票** Sense 小工具重新出数据。带一个在 **cmd 里操作的
> 中英文菜单界面**，简单易用。
>
> A tiny PC server that revives the dead **Weather** and **Stocks** HTC Sense
> widgets on **Windows Mobile** HTC phones (HD2 & friends), with an easy
> **bilingual (EN/中文) console menu**.

---

## 致谢 / Credits — 这是一个魔改版 / this is a derivative

本项目是对 **[htc-remanila](https://github.com/htc-remanila)** 项目的**魔改 /
再实现**。原项目作者整理了 HTC 老机各服务的接口规范、注册表方案和设备资料，没有他们
的研究就没有这个工具。

This project is a **derivative / re-implementation** ("魔改") of the
**[htc-remanila](https://github.com/htc-remanila)** project. All the protocol
details, registry methods and device research come from their work — full credit
to the original authors.

原项目 / Original project:
- 指南与资料 / Guides & resources: https://github.com/htc-remanila/resources
- 后端 / Backend: https://github.com/htc-remanila/backend

> 本魔改版的不同 / What this fork does differently:
> - 只保留**实测能用**的天气 + 股票，去掉装不上/用不了的部分（见下）。
> - 加了一个**中英文命令行界面**（实时状态、设置指南、改端口、切换语言）。
> - 第一次运行**自动装依赖**，附 Windows 一键脚本。

---

## 哪些能用、哪些不行（诚实说明）/ What works — honestly

依据 htc-remanila 官方
[设备支持表](https://github.com/htc-remanila/resources/blob/main/DEVICESTATUS.md)
和实机测试：

| 服务 / Service | HD2 等原厂 ROM / stock ROM | 本工具 / This tool |
|---|---|---|
| **天气 / Weather** | ✅ 官方 Y，实测可用 | ✅ 包含 |
| **股票 / Stocks** | ✅ 官方 Y，实测可用 | ✅ 包含 |
| YouTube | ⚠️ 官方 "R" = 需深度改机/刷自定义 ROM；原厂实测连不上 | ❌ 已移除 |
| Twitter | ❌ 官方 "N" = 不工作（所有机型） | ❌ 已移除 |
| Facebook | ❌ 官方 "N" = 不工作（所有机型） | ❌ 已移除 |

> 为什么移除 YouTube/Twitter/Facebook：在 HTC WM **原厂 ROM** 上，YouTube 需要刷
> 自定义 ROM 才可能（官方标 R），Twitter/Facebook 官方所有机型都标"不工作"。为了
> "简单、可靠、不误导"，本工具只做确认能用的两个。好处是**不再需要 ffmpeg、
> 不再需要转码**，依赖更少、更稳。
>
> Removed because on stock-ROM HTC WM devices YouTube needs a custom ROM (rated
> "R"), and Twitter/Facebook are rated "N" (not working) everywhere. Keeping only
> the two confirmed-working widgets also means **no ffmpeg, no transcoding** —
> fewer dependencies, more reliable.

---

## 🚀 怎么启动 / How to launch

装好 Python 后，在项目文件夹里开 cmd / 终端，运行：
With Python installed, open a cmd / terminal in the project folder and run:

```bat
:: Windows
py start.py
```
```bash
# macOS / Linux
python3 start.py
```

> 第一次运行会**自动安装依赖**（需要联网，约一两分钟）。
> Windows 也可以双击 `install.bat` 装好，再双击 `run.bat` 启动。
> First run **auto-installs dependencies**. On Windows you can also double-click
> `install.bat`, then `run.bat`.

启动后 cmd 里出现菜单界面：
A menu appears in your terminal:

```
   ___                  ___          _
  / __| ___ _ _  ___ ___| _ \___ __ _(_)_ _____
  \__ \/ -_) ' \(_-</ -_)   / -_) V / |\ V / -_)
  |___/\___|_||_/__/\___|_|_\___|\_/|_| \_/\___|
  HTC Sense Revival  -  Weather + Stocks

  Server : ● RUNNING   http://192.168.1.20:5000

  Server address for the phone's registry URLs:
  192.168.1.20:5000   (use this EXACT ip:port in every URL)
  Press [g] for the exact Weather/Stocks strings to paste.

  Services:
   ● Weather  ready   live data needs internet
   ● Stocks   ready   live data needs internet

  ────────────────────────────────────────────────
  [s] start/stop  [r] refresh  [l] logs  [g] guide  [p] port  [L] 中文  [q] quit
```

### 菜单按键 / Menu keys

| 键 / Key | 作用 / What it does |
|---|---|
| `s` | 启动 / 停止服务器 — start / stop the server |
| `r` | 刷新状态 — refresh status |
| `l` | 看服务器日志（`b` 返回）— view logs (`b` to go back) |
| `g` | 设置指南（含可直接抄的注册表字符串）— setup guide with copy-paste strings |
| `p` | **改端口**（自动重启）— change the port (auto-restarts) |
| `L` | **中文 ⇄ English 切换** — toggle language (capital L) |
| `q` | 退出 — quit |

> 顶部的 `IP:端口` 就是要填进手机注册表的地址，菜单一直显示。所有注册表 URL 的
> ip:端口都必须跟它一致。
> The `IP:port` at the top is what every registry URL must use — it's always shown.

不想要菜单 / headless：`py app.py`。 / For a no-menu server: `py app.py`.

---

## 需要准备 / Requirements

- 和手机**同一个 Wi-Fi / 局域网**的电脑（Windows / macOS / Linux）
  A PC on the **same Wi-Fi / LAN** as the phone.
- **Python 3.9+**
- 手机上一个**注册表编辑器** / a registry editor on the phone:
  - 机上 / on device: [TRE](https://github.com/htc-remanila/resources/raw/refs/heads/main/files/TRE.zip)
  - 经 ActiveSync / via PC: [CeRegEditor](https://github.com/htc-remanila/resources/raw/refs/heads/main/files/CeRegEdit.exe)

> 不需要 ffmpeg，不需要 API key。/ No ffmpeg, no API keys.

---

## 在手机上设置 / Set up the phone

> ⚠️ **端口一定要带上，且跟菜单一致。** 默认端口 **5000**，所以下面每条 IP 后面都要
> `:5000`（或你菜单显示的端口）。只有端口是 80 时才可省略。
> **Always include the port and match the dashboard.** Default is **5000**, so
> every URL needs `:5000` (or whatever the dashboard shows). Only port 80 may omit it.

**1.** 确认菜单显示 `● RUNNING`，先在**电脑浏览器**自测：
Confirm `● RUNNING`, then self-test in a **PC browser**:
```
http://你的IP:5000/getstocks     →  有响应就对了 / should respond
```

**2.** 手机用注册表编辑器进到 / On the phone go to:
```
HKEY_CURRENT_USER\Software\HTC\Manila
```

**3.** 新建以下**字符串值（String / REG_SZ）**，把 `192.168.1.20:5000` 换成你菜单
显示的 ip:端口，**`%ls` / `%s` 占位符和 `?` 后面的参数全部照抄、别删**：
Create these **String values**, replacing `192.168.1.20:5000` with your ip:port,
**keeping `%ls` / `%s` and the whole query string exactly**:

```
StockData.ServerURLOverride      = http://192.168.1.20:5000/getstocks?imei=TEST&apptype=finance&src=HTC01
Weather.ServerURLGeoCodeOverride = http://192.168.1.20:5000/getweather?ac=TR2cra9U&lat=%s&lon=%s
Weather.ServerURLOverride        = http://192.168.1.20:5000/getstaticweather?locCode=%ls&ac=TR2cra9U&version=1&device=innovation
```

**4.** **重启手机**，打开天气和股票小工具。
Reboot the phone, then open the Weather and Stocks widgets.

> 菜单按 `[g]` 会显示**为你当前 IP/端口生成好**的这三条，照抄即可。
> Press `[g]` in the menu to see these three pre-filled with your current ip:port.

---

## 改端口 / Changing the port

三种方式 / three ways:
1. 菜单按 `[p]` 输入新端口（最方便，实时重启）。Press `[p]` and type a new port.
2. 改 `config.py` 里的 `PORT`。Edit `PORT` in `config.py`.
3. 启动时 `SR_PORT=8080 py start.py`。

> 改端口后，**手机注册表里的端口也要跟着改**（用 `[g]` 看新地址）。
> After changing it, update the port in the phone's registry too.

如果你能用 **80** 端口（没被占用），把 `PORT` 设成 80，注册表 URL 就不用写端口了。
If port **80** is free, set `PORT = 80` and the URLs can drop the port.

---

## 常见问题 / Troubleshooting

| 现象 / Symptom | 处理 / Fix |
|---|---|
| **手机全都不亮** | 先在电脑浏览器开 `http://你的IP:端口/getstocks`，有响应才说明服务器 OK。Test in a PC browser first. |
| **连不上 / 不亮** | ① 手机和电脑**同一 Wi-Fi** ② **关掉/放行 Windows 防火墙**（最常见原因）③ 注册表 ip:端口跟菜单**一模一样**。Same Wi-Fi, allow the firewall, exact ip:port. |
| 端口对不上 | 注册表里的端口必须等于菜单显示的端口（默认 5000）。Must match the dashboard. |
| 天气/股票没数据 | 这两个**要联网**（Open-Meteo / yfinance）。Need internet. |
| 80 端口起不来 | 80 被占用 → 用 `[p]` 改成 5000/8080，注册表带上该端口。Port 80 taken → use another. |
| 菜单乱码 | 老终端可能不支持 emoji/方框线；功能不受影响。Cosmetic only on old terminals. |

---

## 项目结构 / Project layout

```
senserevive/
├── start.py        ← 启动这个（带菜单）/ run this (with the menu)
├── app.py          ← headless 模式 / plain server, no menu
├── config.py       ← 设置（IP / 端口 / 语言）/ settings
├── i18n.py         ← 中英文文案 / EN-ZH strings
├── dashboard.py    ← 命令行界面 / the console UI
├── runtime.py      ← 服务器控制 + 日志 + 状态 / server control, logs, status
├── loader.py       ← 加载模块 / loads modules
├── discovery.py    ← 记录请求（调试用）/ request logger
├── bootstrap.py    ← 自动装依赖 / auto-installs deps
├── weather/        ← 天气（Open-Meteo / Nominatim, 免 key）/ from htc-remanila
├── stocks/         ← 股票（yfinance, 免 key）/ from htc-remanila
├── web/ + templates/index.html  ← 状态页 / status page
└── requirements.txt
```

`weather/` 和 `stocks/` 的实现来自 / adapted from the
[htc-remanila backend](https://github.com/htc-remanila/backend)（Open-Meteo /
Nominatim / yfinance，均免 API key）。

---

## 免责 / Disclaimer

仅供个人在自己设备上做复古折腾。请遵守各数据源的服务条款及当地法律。
For personal retro-tinkering on your own devices. Respect each data source's ToS.

## License

MIT — 见 [LICENSE](LICENSE)。本项目魔改自
[htc-remanila](https://github.com/htc-remanila)，特此致谢。
MIT. Derived from [htc-remanila](https://github.com/htc-remanila) with thanks.
