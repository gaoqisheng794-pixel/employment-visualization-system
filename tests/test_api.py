from __future__ import annotations

from app.extensions import db
from app.models import EmploymentRecord
from app.services.data_processor import import_records


def test_dashboard_requires_seeded_data(client, sample_frame):
    with client.application.app_context():
        imported, report = import_records(sample_frame)
        assert imported == 2
        assert report.errors == []

    response = client.get("/api/dashboard")
    assert response.status_code == 200
    data = response.get_json()
    assert data["overview"]["totalCount"] == 2
    assert data["overview"]["employmentRate"] == 50.0
    assert data["overview"]["averageSalary"] == 9000

    for chart_key in (
        "employmentByMajor", "salaryByMajor", "regionDistribution",
        "companyTypes", "relevanceTrend", "genderComparison",
    ):
        assert chart_key in data

    assert data["regionDistribution"][0]["name"] == "广东"
    assert data["regionDistribution"][0]["fullName"] == "广东省"
    assert data["regionDistribution"][0]["value"] == 2


def test_records_filter_and_pagination(client, sample_frame):
    with client.application.app_context():
        import_records(sample_frame)

    response = client.get("/api/records?keyword=软件工程")
    assert response.status_code == 200
    data = response.get_json()
    assert data["total"] == 2
    assert data["records"][0]["major"] == "软件工程"

    response = client.get("/api/records?graduation_year=abc")
    assert response.status_code == 400
    assert "毕业年份" in response.get_json()["message"]


def test_import_export_and_cleanup(client, sample_frame):
    with client.application.app_context():
        import_records(sample_frame)

    response = client.get("/api/export?format=csv")
    assert response.status_code == 200
    assert response.data.count(b"\n") >= 2

    response = client.get("/api/export?format=docx")
    assert response.status_code == 400


def test_update_record_rejects_invalid_values(client, sample_frame):
    with client.application.app_context():
        import_records(sample_frame)
        record_id = EmploymentRecord.query.filter_by(student_no="T2025001").one().id

    url = f"/api/records/{record_id}"
    for payload in (
        {"gender": "未知"},
        {"education": "预科"},
        {"employmentStatus": "创业中"},
        {"graduationYear": 1899},
        {"salary": -1},
        {"salary": 60000},
        {"relevanceRate": 101},
    ):
        response = client.put(url, json=payload)
        assert response.status_code == 400
        assert response.get_json()["success"] is False

    response = client.put(url, json={"salary": 12000, "relevanceRate": 90})
    assert response.status_code == 200
    assert response.get_json()["salary"] == 12000
    assert response.get_json()["relevanceRate"] == 90


def test_create_record_validates_and_persists(client, sample_frame):
    with client.application.app_context():
        import_records(sample_frame)

    duplicate = client.post("/api/records", json={"studentNo": "T2025001", "name": "重复"})
    assert duplicate.status_code == 400

    invalid = client.post("/api/records", json={"studentNo": "T2025003"})
    assert invalid.status_code == 400

    payload = {
        "studentNo": "T2025003", "name": "王三", "gender": "女", "major": "软件工程",
        "education": "本科", "graduationYear": 2025, "employmentStatus": "已就业",
        "salary": 11000, "province": "广东省", "city": "深圳",
        "companyType": "民营企业", "jobTitle": "数据分析", "isRelated": "是",
        "relevanceRate": 95, "dataSource": "界面录入",
    }
    created = client.post("/api/records", json=payload)
    assert created.status_code == 201
    assert created.get_json()["studentNo"] == "T2025003"

    listed = client.get("/api/records?keyword=王三")
    assert listed.get_json()["total"] == 1


def test_favicon_is_served(client):
    response = client.get("/favicon.ico")
    assert response.status_code == 200
