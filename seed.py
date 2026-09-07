"""初始化数据库并导入默认模拟数据。"""

from __future__ import annotations

import argparse
from pathlib import Path

from app import create_app
from app.extensions import db
from app.services.data_processor import import_records, read_table


BASE_DIR = Path(__file__).resolve().parent
DEFAULT_FILE = BASE_DIR / "data" / "employment_records.csv"


def seed(file_path: Path = DEFAULT_FILE, recreate: bool = False) -> None:
    app = create_app()
    with app.app_context():
        if recreate:
            db.drop_all()
        db.create_all()
        frame = read_table(file_path)
        imported, report = import_records(frame, "模拟数据")
        print(f"导入完成：{imported} 条记录")
        print(f"清洗报告：{report.to_dict()}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="初始化高校就业数据分析数据库")
    parser.add_argument("--file", default=str(DEFAULT_FILE), help="CSV/XLSX 数据文件路径")
    parser.add_argument("--recreate", action="store_true", help="删除并重建所有数据表")
    args = parser.parse_args()
    seed(Path(args.file), args.recreate)
