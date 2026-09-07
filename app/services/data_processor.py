"""数据导入、校验与自动清洗。"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import pandas as pd
from flask_sqlalchemy import SQLAlchemy

from ..extensions import db
from ..models import EmploymentRecord


REQUIRED_COLUMNS = {
    "学号": "student_no",
    "姓名": "name",
    "性别": "gender",
    "专业": "major",
    "学历": "education",
    "毕业年份": "graduation_year",
    "就业状态": "employment_status",
    "月薪": "salary",
    "就业省份": "province",
    "就业城市": "city",
    "企业类型": "company_type",
    "岗位名称": "job_title",
    "岗位对口": "is_related",
    "对口率": "relevance_rate",
    "数据来源": "data_source",
}

VALID_GENDERS = {"男", "女"}
VALID_EDUCATIONS = {"专科", "本科", "硕士", "博士"}
VALID_STATUSES = {"已就业", "待就业"}

PROVINCE_SUFFIXES = (
    "维吾尔自治区", "壮族自治区", "回族自治区", "自治区", "特别行政区", "省", "市",
)


def normalize_province(value: object) -> str:
    """将省级行政区全称转换为 ECharts 中国地图使用的简称。"""
    name = str(value or "").strip()
    if not name:
        return ""
    if name == "内蒙古自治区":
        return "内蒙古"
    if name == "广西壮族自治区":
        return "广西"
    if name == "宁夏回族自治区":
        return "宁夏"
    if name == "新疆维吾尔自治区":
        return "新疆"
    if name == "西藏自治区":
        return "西藏"
    for suffix in PROVINCE_SUFFIXES:
        if name.endswith(suffix) and len(name) > len(suffix):
            return name[: -len(suffix)]
    return name


@dataclass
class CleanReport:
    total_rows: int = 0
    valid_rows: int = 0
    invalid_rows: int = 0
    duplicates_removed: int = 0
    missing_removed: int = 0
    salary_outliers: int = 0
    errors: list[str] | None = None
    dropped_rows: list[dict] | None = None

    def to_dict(self) -> dict:
        return {
            "totalRows": self.total_rows,
            "validRows": self.valid_rows,
            "invalidRows": self.invalid_rows,
            "duplicatesRemoved": self.duplicates_removed,
            "missingRemoved": self.missing_removed,
            "salaryOutliers": self.salary_outliers,
            "errors": self.errors or [],
            "droppedRows": self.dropped_rows or [],
        }


def read_table(path: Path) -> pd.DataFrame:
    suffix = path.suffix.lower()
    if suffix == ".csv":
        for encoding in ("utf-8-sig", "gbk", "gb18030"):
            try:
                return pd.read_csv(path, encoding=encoding)
            except UnicodeDecodeError:
                continue
        raise ValueError("无法识别 CSV 文件编码，请保存为 UTF-8 或 GBK 编码。")
    if suffix in {".xlsx", ".xls"}:
        return pd.read_excel(path)
    raise ValueError("仅支持 CSV、XLSX 或 XLS 格式。")


def clean_dataframe(frame: pd.DataFrame) -> tuple[pd.DataFrame, CleanReport]:
    """清洗原始表：规范化字段、删除缺失/重复和异常值。"""
    report = CleanReport(dropped_rows=[])
    missing_columns = [column for column in REQUIRED_COLUMNS if column not in frame.columns]
    if missing_columns:
        raise ValueError("缺少必填字段：" + "、".join(missing_columns))

    frame = frame[list(REQUIRED_COLUMNS.keys())].copy()
    frame = frame.replace(r"^\s*|\s*$", "", regex=True)
    report.total_rows = len(frame)
    report.missing_removed = int(frame.isna().any(axis=1).sum())
    missing_mask = frame.isna().any(axis=1)
    frame = frame.dropna(subset=list(REQUIRED_COLUMNS.keys()))
    empty_mask = frame[list(REQUIRED_COLUMNS.keys())].astype(str).eq("")
    report.missing_removed += int(empty_mask.any(axis=1).sum())
    missing_ids = frame.loc[empty_mask.any(axis=1), "学号"].astype(str)
    report.dropped_rows.extend(
        {"studentNo": value or "未知", "reason": "关键字段缺失或为空"} for value in missing_ids
    )
    frame = frame[~empty_mask.any(axis=1)]

    duplicate_mask = frame.duplicated(subset=["学号"], keep="first")
    duplicate_ids = frame.loc[duplicate_mask, "学号"].astype(str)
    report.duplicates_removed = int(duplicate_mask.sum())
    report.dropped_rows.extend(
        {"studentNo": value, "reason": "重复学号"} for value in duplicate_ids
    )
    frame = frame[~duplicate_mask]

    frame["毕业年份"] = pd.to_numeric(frame["毕业年份"], errors="coerce")
    frame["月薪"] = pd.to_numeric(frame["月薪"], errors="coerce")
    frame["对口率"] = pd.to_numeric(frame["对口率"], errors="coerce")

    frame["对口率"] = frame["对口率"].clip(lower=0, upper=100).fillna(0)
    frame["对口率"] = frame["对口率"].round().astype(int)

    valid_gender = frame["性别"].isin(VALID_GENDERS)
    valid_education = frame["学历"].isin(VALID_EDUCATIONS)
    valid_status = frame["就业状态"].isin(VALID_STATUSES)
    valid_year = frame["毕业年份"].between(2015, 2030)
    valid_salary = frame["月薪"].notna() & frame["月薪"].ge(0) & (
        frame["就业状态"].eq("待就业")
        | ((frame["月薪"] > 0) & (frame["月薪"] <= 50000))
    )
    report.salary_outliers = int((frame["就业状态"].eq("已就业") & ~valid_salary).sum())
    valid = valid_gender & valid_education & valid_status & valid_year & valid_salary
    report.invalid_rows = int((~valid).sum())
    invalid_ids = frame.loc[~valid, "学号"].astype(str)
    invalid_reasons = []
    for index, value in frame.loc[~valid].iterrows():
        if not valid_gender.loc[index]:
            invalid_reasons.append({"studentNo": str(value["学号"]), "reason": "性别必须为男或女"})
        elif not valid_education.loc[index]:
            invalid_reasons.append({"studentNo": str(value["学号"]), "reason": "学历不在允许范围内"})
        elif not valid_status.loc[index]:
            invalid_reasons.append({"studentNo": str(value["学号"]), "reason": "就业状态必须为已就业或待就业"})
        elif not valid_year.loc[index]:
            invalid_reasons.append({"studentNo": str(value["学号"]), "reason": "毕业年份必须在2015-2030年"})
        elif not valid_salary.loc[index]:
            invalid_reasons.append({"studentNo": str(value["学号"]), "reason": "月薪数值不合法"})
    report.dropped_rows.extend(invalid_reasons)
    frame = frame[valid]

    frame = frame.rename(columns=REQUIRED_COLUMNS)
    frame["graduation_year"] = frame["graduation_year"].astype(int)
    frame["salary"] = frame["salary"].astype(int)
    frame.loc[frame["employment_status"].eq("待就业"), "salary"] = 0
    report.valid_rows = len(frame)
    return frame, report


def import_records(frame: pd.DataFrame, source_name: str = "手动导入") -> tuple[int, CleanReport]:
    """清洗并批量入库；使用逐条合并保证重复学号幂等。"""
    cleaned, report = clean_dataframe(frame)
    errors: list[str] = []
    imported = 0

    for row in cleaned.to_dict("records"):
        try:
            existing = EmploymentRecord.query.filter_by(student_no=row["student_no"]).first()
            if existing:
                _update_existing(existing, row, source_name)
            else:
                db.session.add(
                    EmploymentRecord(
                        student_no=row["student_no"],
                        name=row["name"],
                        gender=row["gender"],
                        major=row["major"],
                        education=row["education"],
                        graduation_year=row["graduation_year"],
                        employment_status=row["employment_status"],
                        salary=row["salary"],
                        province=row["province"],
                        city=row["city"],
                        company_type=row["company_type"],
                        job_title=row["job_title"],
                        is_related=row["is_related"],
                        relevance_rate=row["relevance_rate"],
                        data_source=row["data_source"] if row["data_source"] else source_name,
                    )
                )
            imported += 1
        except Exception as exc:  # noqa: BLE001 - 导入过程需要记录异常行
            errors.append(f"学号 {row.get('student_no', '未知')} 导入失败：{exc}")
            db.session.rollback()

    db.session.commit()
    report.errors = errors
    report.valid_rows = imported
    return imported, report


def _update_existing(record: EmploymentRecord, row: dict, source_name: str) -> None:
    for field in (
        "name", "gender", "major", "education", "graduation_year", "employment_status",
        "salary", "province", "city", "company_type", "job_title", "is_related",
        "relevance_rate", "data_source",
    ):
        value = row.get(field)
        if field != "data_source" or value:
            setattr(record, field, value)
    if not record.data_source:
        record.data_source = source_name
