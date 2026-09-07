"""高校就业数据可视化分析系统."""

from flask import Flask
from flask import send_file

from .config import Config
from .extensions import db


def create_app(config_object: type[Config] = Config) -> Flask:
    """Flask 应用工厂，便于测试与生产环境使用不同配置。"""
    app = Flask(
        __name__,
        template_folder=str(Config.BASE_DIR / "templates"),
        static_folder=str(Config.BASE_DIR / "static"),
    )
    app.config.from_object(config_object)
    db.init_app(app)

    from .routes.main import main_bp
    from .routes.api import api_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp, url_prefix="/api")

    @app.context_processor
    def inject_globals() -> dict:
        return {"system_name": "基于Python的高校就业数据可视化分析系统"}

    @app.route("/favicon.ico")
    def favicon():
        return send_file(Config.BASE_DIR / "static" / "favicon.svg", mimetype="image/svg+xml")

    return app
