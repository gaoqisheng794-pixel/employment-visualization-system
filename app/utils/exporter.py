"""导出 CSV / Excel。"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from flask import send_file

from ..models import EmploymentRecord


EXPORT_COLUMNS = {
    "student_no": "学号",
    "name": "姓名",
    "gender": "性别",
    "major": "专业",
    "education": "学历",
    "graduation_year": "毕业年份",
    "employment_status": "就业状态",
    "salary": "月薪",
    "province": "就业省份",
    "city": "就业城市",
    "company_type": "企业类型",
    "job_title": "岗位名称",
    "is_related": "岗位对口",
    "relevance_rate": "对口率",
    "data_source": "数据来源",
}


def export_response(export_format: str, records: list[EmploymentRecord]):
    frame = pd.DataFrame([record.as_dict() for record in records])
    if frame.empty:
        frame = pd.DataFrame(columns=EXPORT_COLUMNS.keys())
    frame = frame.rename(columns=EXPORT_COLUMNS)

    temp_dir = Path("exports")
    temp_dir.mkdir(exist_ok=True)
    if export_format == "xlsx":
        filename = "employment_records.xlsx"
        path = temp_dir / filename
        frame.to_excel(path, index=False)
        mimetype = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    else:
        filename = "employment_records.csv"
        path = temp_dir / filename
        frame.to_csv(path, index=False, encoding="utf-8-sig")
        mimetype = "text/csv"

    return send_file(path.resolve(), as_attachment=True, download_name=filename, mimetype=mimetype)
