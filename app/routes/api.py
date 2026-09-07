from __future__ import annotations

from pathlib import Path

from flask import Blueprint, jsonify, request
from werkzeug.utils import secure_filename

from ..extensions import db
from ..models import EmploymentRecord
from ..services.analytics import (
    InvalidFilter,
    apply_filters,
    build_filters,
    dashboard_data,
    get_options,
)
from ..services.data_processor import import_records, read_table
from ..utils.exporter import export_response


api_bp = Blueprint("api", __name__)


VALID_UPDATE_VALUES = {
    "gender": {"男", "女"},
    "education": {"专科", "本科", "硕士", "博士"},
    "employmentStatus": {"已就业", "待就业"},
    "isRelated": {"是", "否"},
}


@api_bp.errorhandler(404)
def handle_not_found(error):
    return jsonify({"success": False, "message": "资源不存在。"}), 404


def validate_record_payload(payload: dict) -> list[str]:
    errors = []
    if "name" in payload and not str(payload["name"]).strip():
        errors.append("姓名不能为空。")
    for key, allowed in VALID_UPDATE_VALUES.items():
        if key in payload and payload[key] not in allowed:
            errors.append(f"{key} 的取值不合法。")
    if "graduationYear" in payload:
        try:
            year = int(payload["graduationYear"])
        except (TypeError, ValueError):
            errors.append("毕业年份必须是整数。")
        else:
            if year < 2015 or year > 2030:
                errors.append("毕业年份必须在2015-2030年之间。")
    for key in ("salary", "relevanceRate"):
        if key in payload:
            try:
                number = int(payload[key])
            except (TypeError, ValueError):
                errors.append(f"{key} 必须是整数。")
            else:
                upper_limit = 50000 if key == "salary" else 100
                if number < 0 or number > upper_limit:
                    errors.append(f"{key} 必须在0-{upper_limit}之间。")
    return errors


@api_bp.errorhandler(InvalidFilter)
def handle_invalid_filter(error):
    return jsonify({"success": False, "message": str(error)}), 400


@api_bp.route("/dashboard")
def dashboard():
    filters = build_filters(request.args)
    return jsonify(dashboard_data(filters))


@api_bp.route("/options")
def options():
    return jsonify(get_options())


@api_bp.route("/records")
def records():
    filters = build_filters(request.args)
    try:
        page = max(1, int(request.args.get("page", 1)))
    except ValueError:
        page = 1
    try:
        per_page = min(100, max(5, int(request.args.get("pageSize", 10))))
    except ValueError:
        per_page = 10

    pagination = apply_filters(EmploymentRecord.query, filters).order_by(
        EmploymentRecord.graduation_year.desc(), EmploymentRecord.student_no
    ).paginate(page=page, per_page=per_page, error_out=False)

    return jsonify(
        {
            "records": [record.as_dict() for record in pagination.items],
            "total": pagination.total,
            "page": pagination.page,
            "pageSize": pagination.per_page,
            "pages": pagination.pages,
        }
    )


@api_bp.route("/records/<int:record_id>", methods=["PUT"])
def update_record(record_id: int):
    record = db.get_or_404(EmploymentRecord, record_id)
    payload = request.get_json(silent=True) or {}
    errors = validate_record_payload(payload)
    if errors:
        return jsonify({"success": False, "message": "；".join(errors)}), 400
    allowed = {
        "name": "name",
        "gender": "gender",
        "major": "major",
        "education": "education",
        "graduationYear": "graduation_year",
        "employmentStatus": "employment_status",
        "salary": "salary",
        "province": "province",
        "city": "city",
        "companyType": "company_type",
        "jobTitle": "job_title",
        "isRelated": "is_related",
        "relevanceRate": "relevance_rate",
    }
    for json_key, field in allowed.items():
        if json_key in payload:
            setattr(record, field, payload[json_key])
    db.session.commit()
    return jsonify(record.as_dict())


@api_bp.route("/records", methods=["POST"])
def create_record():
    payload = request.get_json(silent=True) or {}
    errors = validate_record_payload(payload)
    if not str(payload.get("studentNo", "")).strip():
        errors.append("学号不能为空。")
    if not str(payload.get("name", "")).strip():
        errors.append("姓名不能为空。")
    if not str(payload.get("major", "")).strip():
        errors.append("专业不能为空。")
    for field in ("province", "city", "companyType", "jobTitle"):
        if not str(payload.get(field, "")).strip():
            errors.append(f"{field} 不能为空。")
    if errors:
        return jsonify({"success": False, "message": "；".join(errors)}), 400

    student_no = str(payload["studentNo"]).strip()
    if EmploymentRecord.query.filter_by(student_no=student_no).first():
        return jsonify({"success": False, "message": "学号已存在。"}), 400

    defaults = {
        "education": "本科", "graduationYear": 2025, "employmentStatus": "待就业",
        "salary": 0, "isRelated": "否", "relevanceRate": 0, "dataSource": "界面录入",
    }
    field_map = {
        "studentNo": "student_no", "name": "name", "gender": "gender",
        "major": "major", "education": "education", "graduationYear": "graduation_year",
        "employmentStatus": "employment_status", "salary": "salary",
        "province": "province", "city": "city", "companyType": "company_type",
        "jobTitle": "job_title", "isRelated": "is_related",
        "relevanceRate": "relevance_rate", "dataSource": "data_source",
    }
    record = EmploymentRecord(student_no=student_no, name=str(payload["name"]).strip())
    for json_key, field in field_map.items():
        if json_key in payload and json_key not in {"studentNo", "name"}:
            value = payload[json_key]
            setattr(record, field, str(value).strip() if isinstance(value, str) else value)
    for json_key, value in defaults.items():
        if json_key not in payload:
            setattr(record, field_map[json_key], value)
    db.session.add(record)
    db.session.commit()
    return jsonify(record.as_dict()), 201


@api_bp.route("/records/<int:record_id>", methods=["DELETE"])
def delete_record(record_id: int):
    record = db.get_or_404(EmploymentRecord, record_id)
    db.session.delete(record)
    db.session.commit()
    return jsonify({"deleted": True})


@api_bp.route("/import", methods=["POST"])
def import_file():
    file = request.files.get("file")
    if not file or not file.filename:
        return jsonify({"success": False, "message": "请选择要导入的文件。"}), 400
    filename = secure_filename(file.filename)
    suffix = Path(filename).suffix.lower()
    if suffix not in {".csv", ".xlsx", ".xls"}:
        return jsonify({"success": False, "message": "仅支持 CSV、XLSX 或 XLS。"}), 400

    upload_dir = Path("uploads")
    upload_dir.mkdir(exist_ok=True)
    path = upload_dir / filename
    file.save(path)
    try:
        frame = read_table(path)
        imported, report = import_records(frame, source_name=filename)
        report_dict = report.to_dict()
        report_dict.update(
            {
                "success": report_dict["errors"] == [] and imported > 0,
                "importedRows": imported,
                "message": f"导入完成：{imported} 条有效记录，{report_dict['invalidRows']} 条异常数据被剔除。",
            }
        )
        return jsonify(report_dict)
    except Exception as exc:  # noqa: BLE001 - 返回可读导入错误
        return jsonify({"success": False, "message": str(exc)}), 400


@api_bp.route("/export")
def export():
    export_format = request.args.get("format", "csv").lower()
    if export_format not in {"csv", "xlsx"}:
        return jsonify({"success": False, "message": "导出格式仅支持 csv 或 xlsx。"}), 400
    records = apply_filters(EmploymentRecord.query, build_filters(request.args)).all()
    return export_response(export_format, records)
