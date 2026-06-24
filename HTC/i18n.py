"""
Tiny i18n layer for the console dashboard. English + Chinese.
Switch live with the [L] key, or set LANGUAGE in config.py.
"""

_LANG = "en"

STRINGS = {
    "en": {
        "subtitle": "  HTC Sense Revival  -  Weather + Stocks",
        "running": "RUNNING",
        "stopped": "STOPPED",
        "addr_title": "Server address for the phone's registry URLs:",
        "addr_exact": "(use this EXACT ip:port in every URL)",
        "addr_press_g": "Press [g] for the exact Weather/Stocks strings to paste.",
        "services": "Services:",
        "Weather": "Weather",
        "Stocks": "Stocks",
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
        "guide_title": "Setup guide — Weather & Stocks",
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
            "Note: YouTube/Twitter/Facebook are NOT included — on stock-ROM HTC",
            "WM devices they require custom-ROM / deep modification and don't work.",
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
        "subtitle": "  HTC Sense 复活工具  -  天气 + 股票",
        "running": "运行中",
        "stopped": "已停止",
        "addr_title": "填进手机注册表 URL 的服务器地址：",
        "addr_exact": "（每条 URL 都用这个一模一样的 ip:端口）",
        "addr_press_g": "按 [g] 查看可直接抄的天气/股票注册表字符串。",
        "services": "服务状态：",
        "Weather": "天气",
        "Stocks": "股票",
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
        "guide_title": "设置指南 — 天气和股票",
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
            "注意：不含 YouTube/Twitter/Facebook——HTC WM 原厂 ROM 上它们需要",
            "刷自定义 ROM / 深度改机，实测无法工作，已移除。",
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
