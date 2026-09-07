"""统计分析与可视化数据组装。"""

from __future__ import annotations

import math

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import case, func

from ..extensions import db
from ..models import EmploymentRecord
from .data_processor import normalize_province


class InvalidFilter(ValueError):
    """查询筛选条件不合法。"""


def apply_filters(query, filters: dict | None):
    filters = filters or {}
    if filters.get("major"):
        query = query.filter(EmploymentRecord.major == filters["major"])
    if filters.get("education"):
        query = query.filter(EmploymentRecord.education == filters["education"])
    if filters.get("province"):
        query = query.filter(EmploymentRecord.province == filters["province"])
    if filters.get("gender"):
        query = query.filter(EmploymentRecord.gender == filters["gender"])
    if filters.get("graduation_year"):
        try:
            query = query.filter(
                EmploymentRecord.graduation_year == int(filters["graduation_year"])
            )
        except (TypeError, ValueError) as exc:
            raise InvalidFilter("毕业年份必须是整数。") from exc
    if filters.get("keyword"):
        keyword = f"%{filters['keyword']}%"
        query = query.filter(
            db.or_(
                EmploymentRecord.name.like(keyword),
                EmploymentRecord.major.like(keyword),
                EmploymentRecord.job_title.like(keyword),
            )
        )
    return query


def build_filters(args) -> dict:
    """从 request.args 中提取合法筛选条件。"""
    return {
        key: args.get(key, "").strip()
        for key in ("major", "education", "province", "gender", "graduation_year", "keyword")
        if args.get(key, "").strip()
    }


def get_options() -> dict:
    return {
        "majors": sorted({row[0] for row in db.session.query(EmploymentRecord.major).distinct()}),
        "educations": sorted({row[0] for row in db.session.query(EmploymentRecord.education).distinct()}),
        "provinces": sorted({row[0] for row in db.session.query(EmploymentRecord.province).distinct()}),
        "genders": ["男", "女"],
        "years": sorted(
            {row[0] for row in db.session.query(EmploymentRecord.graduation_year).distinct()}
        ),
    }


def overview(filters: dict | None = None) -> dict:
    query = apply_filters(EmploymentRecord.query, filters)
    total = query.count()
    employed = query.filter(EmploymentRecord.employment_status == "已就业").count()
    avg_salary = (
        query.filter(EmploymentRecord.employment_status == "已就业")
        .with_entities(func.coalesce(func.avg(EmploymentRecord.salary), 0))
        .scalar()
    )
    max_salary = (
        query.filter(EmploymentRecord.employment_status == "已就业")
        .with_entities(func.coalesce(func.max(EmploymentRecord.salary), 0))
        .scalar()
    )
    related = query.filter(
        EmploymentRecord.employment_status == "已就业",
        EmploymentRecord.is_related == "是",
    ).count()
    employment_rate = round(employed * 100 / total, 1) if total else 0
    related_rate = round(related * 100 / employed, 1) if employed else 0
    provinces = query.with_entities(EmploymentRecord.province).distinct().count()
    majors = query.with_entities(EmploymentRecord.major).distinct().count()
    return {
        "totalCount": total,
        "employedCount": employed,
        "employmentRate": employment_rate,
        "averageSalary": int(round(float(avg_salary or 0))),
        "maxSalary": int(max_salary or 0),
        "relatedRate": related_rate,
        "provinceCount": provinces,
        "majorCount": majors,
    }


def employment_by_major(filters: dict | None = None) -> dict:
    query = apply_filters(EmploymentRecord.query, filters)
    rows = (
        query.with_entities(
            EmploymentRecord.major,
            func.count(EmploymentRecord.id),
            func.sum(case((EmploymentRecord.employment_status == "已就业", 1), else_=0)),
        )
        .group_by(EmploymentRecord.major)
        .order_by(EmploymentRecord.major)
        .all()
    )
    return {
        "majors": [row[0] for row in rows],
        "rates": [round(row[2] * 100 / row[1], 1) if row[1] else 0 for row in rows],
    }


def salary_by_major(filters: dict | None = None) -> dict:
    query = apply_filters(EmploymentRecord.query, filters).filter(
        EmploymentRecord.employment_status == "已就业"
    )
    rows = (
        query.with_entities(
            EmploymentRecord.major,
            func.avg(EmploymentRecord.salary),
            func.min(EmploymentRecord.salary),
            func.max(EmploymentRecord.salary),
        )
        .group_by(EmploymentRecord.major)
        .order_by(EmploymentRecord.major)
        .all()
    )
    return {
        "majors": [row[0] for row in rows],
        "average": [round(float(row[1] or 0)) for row in rows],
        "minimum": [row[2] for row in rows],
        "maximum": [row[3] for row in rows],
    }


def region_distribution(filters: dict | None = None) -> dict:
    query = apply_filters(EmploymentRecord.query, filters)
    rows = (
        query.with_entities(EmploymentRecord.province, func.count(EmploymentRecord.id))
        .group_by(EmploymentRecord.province)
        .order_by(func.count(EmploymentRecord.id).desc())
        .all()
    )
    return [
        {"name": normalize_province(row[0]), "fullName": row[0], "value": row[1]}
        for row in rows
    ]


def company_types(filters: dict | None = None) -> dict:
    query = apply_filters(EmploymentRecord.query, filters).filter(
        EmploymentRecord.employment_status == "已就业"
    )
    rows = (
        query.with_entities(EmploymentRecord.company_type, func.count(EmploymentRecord.id))
        .group_by(EmploymentRecord.company_type)
        .order_by(func.count(EmploymentRecord.id).desc())
        .all()
    )
    return [{"name": row[0], "value": row[1]} for row in rows]


def relevance_trend(filters: dict | None = None) -> dict:
    query = apply_filters(EmploymentRecord.query, filters).filter(
        EmploymentRecord.employment_status == "已就业"
    )
    rows = (
        query.with_entities(
            EmploymentRecord.graduation_year,
            func.count(EmploymentRecord.id),
            func.sum(case((EmploymentRecord.is_related == "是", 1), else_=0)),
        )
        .group_by(EmploymentRecord.graduation_year)
        .order_by(EmploymentRecord.graduation_year)
        .all()
    )
    return {
        "years": [str(row[0]) for row in rows],
        "rates": [round(row[2] * 100 / row[1], 1) if row[1] else 0 for row in rows],
    }


def gender_comparison(filters: dict | None = None) -> dict:
    query = apply_filters(EmploymentRecord.query, filters)
    rows = (
        query.with_entities(
            EmploymentRecord.gender,
            func.count(EmploymentRecord.id),
            func.sum(case((EmploymentRecord.employment_status == "已就业", 1), else_=0)),
            func.avg(case(
                (EmploymentRecord.employment_status == "已就业", EmploymentRecord.salary),
                else_=None,
            )),
        )
        .group_by(EmploymentRecord.gender)
        .all()
    )
    result = {row[0]: {"count": row[1], "employed": row[2], "avgSalary": float(row[3] or 0)} for row in rows}
    return {
        "genders": ["男", "女"],
        "employmentRates": [
            round(result.get(gender, {}).get("employed", 0) * 100 / result.get(gender, {}).get("count", 1), 1)
            if result.get(gender, {}).get("count", 0)
            else 0
            for gender in ("男", "女")
        ],
        "averageSalaries": [
            round(result.get(gender, {}).get("avgSalary", 0)) for gender in ("男", "女")
        ],
    }


def dashboard_data(filters: dict | None = None) -> dict:
    return {
        "overview": overview(filters),
        "employmentByMajor": employment_by_major(filters),
        "salaryByMajor": salary_by_major(filters),
        "regionDistribution": region_distribution(filters),
        "companyTypes": company_types(filters),
        "relevanceTrend": relevance_trend(filters),
        "genderComparison": gender_comparison(filters),
        "updatedAt": None,
    }
