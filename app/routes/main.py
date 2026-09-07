from flask import Blueprint, render_template, request

from ..services.analytics import build_filters, get_options


main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def dashboard():
    filters = build_filters(request.args)
    options = get_options()
    return render_template("dashboard.html", filters=filters, options=options)


@main_bp.route("/records")
def records():
    filters = build_filters(request.args)
    options = get_options()
    return render_template("records.html", filters=filters, options=options)
