"""
Loads the enabled widget modules and registers their routes on the Flask app.
Used by both start.py (console UI) and app.py (headless).
"""
import config

# the friendly landing page
from web import routes as _web  # noqa: F401
import discovery  # noqa: F401  request logger


def load_enabled():
    enabled = []
    if config.WEATHER_ENABLED:
        from weather import routes as _w  # noqa: F401
        enabled.append("Weather")
    if config.STOCKS_ENABLED:
        from stocks import routes as _s  # noqa: F401
        enabled.append("Stocks")
    if getattr(config, "YOUTUBE_ENABLED", False):
        from youtube import routes as _y  # noqa: F401
        enabled.append("YouTube")
    if getattr(config, "TWITTER_ENABLED", False):
        from twitter import routes as _t  # noqa: F401
        enabled.append("Peep")
    if getattr(config, "GPS_ENABLED", False):
        from gps import routes as _g  # noqa: F401
        enabled.append("GPS")
    if getattr(config, "HTTPS_SNIFF", False):
        import sniff443
        sniff443.start()
    if getattr(config, "MAIL_BRIDGE_ENABLED", False):
        import mailbridge
        mailbridge.start()
        enabled.append("Mail")
    return enabled
