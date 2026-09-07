from __future__ import annotations


def test_record_dialog_fields_have_unique_ids(client):
    response = client.get("/records")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    for field_id in ("studentId", "studentName", "dialogGender", "dialogMajor", "dialogDegree", "dialogGraduationYear", "dialogSalary", "dialogRelevanceRate"):
        assert f'id="{field_id}"' in html
