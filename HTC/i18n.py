"""
Tiny i18n layer for the console dashboard. English + Chinese.
Switch live with the [L] key, or set LANGUAGE in config.py.
"""

_LANG = "en"

STRINGS = {
    "en": {
        "subtitle": "  HTC Sense Revival  -  Weather + Stocks + YouTube",
        "running": "RUNNING",
        "stopped": "STOPPED",
        "addr_title": "Server address for the phone's registry URLs:",
        "addr_exact": "(use this EXACT ip:port in every URL)",
        "addr_press_g": "Press [g] for the exact Weather/Stocks strings to paste.",
        "services": "Services:",
        "Weather": "Weather",
        "Stocks": "Stocks",
        "YouTube": "YouTube",
        "yt_api": "API key mode (real trending)",
        "yt_nokey": "no-key mode (yt-dlp)",
        "needs_net": "live data needs internet",
        "disabled": "disabled in config",
        "next_steps": "Next steps:",
        "ns_start": "1. Press [s] to start the server",
        "ns_wifi": "1. Put your phone on the SAME Wi-Fi as this PC",
        "ns_reg": "2. On the phone open a registry editor (TRE / CeRegEditor)",
        "ns_add": "3. Add the Weather/Stocks strings ([g]), reboot the phone",
        "menu": "[s] start/stop  [r] refresh  [l] logs  [g] guide  "
                "[p] port  [L] 中文  [q] quit",
        "prompt": "\n  > ",
        # logs
        "logs_title": "Server logs",
        "logs_sub": "(newest at the bottom)",
        "logs_empty": "(no log output yet — open a widget on the phone)",
        "logs_menu": "[r] refresh   [c] clear   [b] back to home",
        # guide
        "guide_title": "Setup guide — Weather, Stocks & YouTube",
        "guide": [
            "1. This PC and the phone must be on the same Wi-Fi / LAN.",
            "",
            "2. The server must show RUNNING above. Test from THIS PC's browser:",
            "      http://{hp}/getstocks   (should respond)",
            "",
            "3. On the phone open a registry editor (TRE on device, or",
            "   CeRegEditor over ActiveSync) and go to:",
            "      HKEY_CURRENT_USER\\Software\\HTC\\Manila",
            "",
            "4. Create these String values EXACTLY (keep the :port and %ls/%s):",
            "      StockData.ServerURLOverride =",
            "        http://{hp}/getstocks?imei=TEST&apptype=finance&src=HTC01",
            "      Weather.ServerURLGeoCodeOverride =",
            "        http://{hp}/getweather?ac=TR2cra9U&lat=%s&lon=%s",
            "      Weather.ServerURLOverride =",
            "        http://{hp}/getstaticweather?locCode=%ls&ac=TR2cra9U"
            "&version=1&device=innovation",
            "",
            "5. Reboot the phone, then open the Weather and Stocks widgets.",
            "",
            "Note: Twitter/Facebook can't be revived (their old APIs are gone).",
        ],
        "guide_yt": [
            "",
            "--- YouTube (HTC YouTube app) ---",
            "6. The app always calls gdata.youtube.com on port 80, so the server",
            "   also listens on :80 (the YouTube row must say ready).",
            "   Allow Python through the Windows firewall (port 80 too).",
            "",
            "7. Point these names at this PC on the phone: {hosts}",
            "   EASY: phone browser -> http://{hp}/hd2 -> install youtube-on.cab",
            "   BY HAND (TRE): for EACH name create the key",
            "      HKEY_LOCAL_MACHINE\\Comm\\Tcpip\\Hosts\\<name>",
            "      ipaddr     (Binary) = {ipb}",
            "      ExpireTime (Binary) = 99 99 99 99 99 99 99 99",
            "",
            "8. Soft-reset, open YouTube. The first play of each video waits",
            "   while the PC downloads + converts it ([l] shows progress).",
            "   Undo: install youtube-off.cab from the same page.",
        ],
        "guide_mail": [
            "",
            "--- Email (Gmail in Outlook Mobile) ---",
            "9. Gmail: turn on 2-Step Verification, then create an App",
            "   password (myaccount.google.com/apppasswords).",
            "10. Phone: Messaging -> New e-mail account -> Other (POP3/IMAP),",
            "   skip auto-setup, type IMAP4, then:",
            "      Incoming server: {ip}:1143   SSL: OFF",
            "      Outgoing server: {ip}:1025   SSL: OFF, needs auth: ON",
            "      User: you@gmail.com   Password: the App password",
            "   (plain on your Wi-Fi only; PC -> Gmail is TLS)",
        ],
        "guide_menu": "[b] back to home",
        # port
        "port_current": "  Current port: ",
        "port_ask": "  Enter new port (1024-65535, blank to cancel): ",
        "port_bad": "  Not a valid port.",
        "port_ok": "  Server restarted on port {p}.  http://{hp}",
        "port_fail": "  Could not bind port {p}: {err}",
        "port_inuse": "  (it may be in use — pick another)",
        "port_remind": "  Remember: the phone's registry URLs must use this port!",
        "enter": "  [enter] ",
        "bye_stop": "  Shutting down server ...",
        "bye": "  Bye!",
    },
    "zh": {
        "subtitle": "  HTC Sense 复活工具  -  天气 + 股票 + YouTube",
        "running": "运行中",
        "stopped": "已停止",
        "addr_title": "填进手机注册表 URL 的服务器地址：",
        "addr_exact": "（每条 URL 都用这个一模一样的 ip:端口）",
        "addr_press_g": "按 [g] 查看可直接抄的天气/股票注册表字符串。",
        "services": "服务状态：",
        "Weather": "天气",
        "Stocks": "股票",
        "YouTube": "YouTube",
        "yt_api": "API key 模式（真·热门）",
        "yt_nokey": "免 key 模式（yt-dlp）",
        "needs_net": "实时数据需要联网",
        "disabled": "已在 config 关闭",
        "next_steps": "下一步：",
        "ns_start": "1. 按 [s] 启动服务器",
        "ns_wifi": "1. 手机和电脑连同一个 Wi-Fi",
        "ns_reg": "2. 手机上打开注册表编辑器（TRE / CeRegEditor）",
        "ns_add": "3. 加上天气/股票那几条（按 [g] 看），重启手机",
        "menu": "[s] 启停  [r] 刷新  [l] 日志  [g] 指南  "
                "[p] 端口  [L] English  [q] 退出",
        "prompt": "\n  > ",
        "logs_title": "服务器日志",
        "logs_sub": "（最新的在最下面）",
        "logs_empty": "（还没有日志——在手机上打开小工具试试）",
        "logs_menu": "[r] 刷新   [c] 清空   [b] 返回主页",
        "guide_title": "设置指南 — 天气、股票、YouTube",
        "guide": [
            "1. 电脑和手机必须在同一个 Wi-Fi / 局域网。",
            "",
            "2. 上方服务器要显示「运行中」。先在本电脑浏览器测：",
            "      http://{hp}/getstocks  （能有响应即可）",
            "",
            "3. 手机上打开注册表编辑器（机上用 TRE，或用 ActiveSync 接",
            "   CeRegEditor），进到：",
            "      HKEY_CURRENT_USER\\Software\\HTC\\Manila",
            "",
            "4. 新建以下字符串值，照抄（保留 :端口 和 %ls / %s 占位符）：",
            "      StockData.ServerURLOverride =",
            "        http://{hp}/getstocks?imei=TEST&apptype=finance&src=HTC01",
            "      Weather.ServerURLGeoCodeOverride =",
            "        http://{hp}/getweather?ac=TR2cra9U&lat=%s&lon=%s",
            "      Weather.ServerURLOverride =",
            "        http://{hp}/getstaticweather?locCode=%ls&ac=TR2cra9U"
            "&version=1&device=innovation",
            "",
            "5. 重启手机，打开天气和股票小工具。",
            "",
            "注意：Twitter/Facebook 无法复活（官方旧接口已经关闭）。",
        ],
        "guide_yt": [
            "",
            "--- YouTube（HTC YouTube 程序）---",
            "6. 程序写死连 gdata.youtube.com 的 80 端口，所以服务器同时",
            "   监听 :80（上面 YouTube 那行要显示 ready）。",
            "   Windows 防火墙要放行 Python（包括 80 端口）。",
            "",
            "7. 在手机上把这些域名指到这台电脑：{hosts}",
            "   简单：手机浏览器开 http://{hp}/hd2 → 安装 youtube-on.cab",
            "   手动（TRE）：每个域名各建一个键",
            "      HKEY_LOCAL_MACHINE\\Comm\\Tcpip\\Hosts\\<域名>",
            "      ipaddr     （二进制）= {ipb}",
            "      ExpireTime （二进制）= 99 99 99 99 99 99 99 99",
            "",
            "8. 软重启，打开 YouTube。每个视频第一次播放要等电脑下载+转码",
            "   （按 [l] 看进度）。",
            "   还原：同一页面安装 youtube-off.cab。",
        ],
        "guide_mail": [
            "",
            "--- 邮件（Outlook Mobile 收发 Gmail）---",
            "9. Gmail：先开两步验证，再建一个「应用专用密码」",
            "   （myaccount.google.com/apppasswords）。",
            "10. 手机：短信/邮件 → 新建电子邮件帐户 → 其他 (POP3/IMAP)，",
            "   跳过自动设置，类型选 IMAP4，然后：",
            "      收件服务器：{ip}:1143   SSL：关",
            "      发件服务器：{ip}:1025   SSL：关，需要验证：开",
            "      用户名：你的@gmail.com   密码：应用专用密码",
            "   （只在你家 Wi-Fi 里是明文；电脑到 Gmail 是加密的）",
        ],
        "guide_menu": "[b] 返回主页",
        "port_current": "  当前端口：",
        "port_ask": "  输入新端口（1024-65535，留空取消）：",
        "port_bad": "  端口无效。",
        "port_ok": "  服务器已在端口 {p} 重启。  http://{hp}",
        "port_fail": "  无法绑定端口 {p}：{err}",
        "port_inuse": "  （可能被占用，换一个）",
        "port_remind": "  记住：手机注册表 URL 必须用这个端口！",
        "enter": "  [回车] ",
        "bye_stop": "  正在关闭服务器 ...",
        "bye": "  再见！",
    },
}


def set_lang(lang):
    global _LANG
    if lang in STRINGS:
        _LANG = lang


def toggle_lang():
    global _LANG
    _LANG = "zh" if _LANG == "en" else "en"
    return _LANG


def current_lang():
    return _LANG


def t(key):
    return STRINGS.get(_LANG, STRINGS["en"]).get(key, key)
