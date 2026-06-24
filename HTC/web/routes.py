"""Friendly status landing page at /."""
import config
from config import app
from flask import render_template


@app.route("/")
def index():
    return render_template("index.html", hostport=config.HOSTPORT)
