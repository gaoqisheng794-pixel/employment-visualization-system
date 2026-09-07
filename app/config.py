from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]


class Config:
    BASE_DIR = BASE_DIR
    SECRET_KEY = "employment-visualization-secret-key"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # 默认使用 SQLite，保证解压后可直接运行；如需 MySQL，
    # 在 .env 或运行环境设置 MYSQL=true 并配置 MySQL 相关变量。
    DB_TYPE = "sqlite"
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{BASE_DIR / 'data' / 'employment.sqlite3'}"

    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
    ALLOWED_EXTENSIONS = {"csv", "xlsx", "xls"}
