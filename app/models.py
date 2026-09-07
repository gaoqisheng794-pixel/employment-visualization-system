from datetime import datetime

from .extensions import db


class EmploymentRecord(db.Model):
    """毕业生就业记录表。"""

    __tablename__ = "employment_records"

    id = db.Column(db.Integer, primary_key=True)
    student_no = db.Column(db.String(32), unique=True, nullable=False, index=True)
    name = db.Column(db.String(64), nullable=False)
    gender = db.Column(db.String(8), nullable=False, index=True)
    major = db.Column(db.String(100), nullable=False, index=True)
    education = db.Column(db.String(20), nullable=False, index=True)
    graduation_year = db.Column(db.Integer, nullable=False, index=True)
    employment_status = db.Column(db.String(20), nullable=False, index=True)
    salary = db.Column(db.Integer, nullable=False, default=0)
    province = db.Column(db.String(50), nullable=False, index=True)
    city = db.Column(db.String(50), nullable=False)
    company_type = db.Column(db.String(50), nullable=False)
    job_title = db.Column(db.String(100), nullable=False)
    is_related = db.Column(db.String(8), nullable=False, default="否")
    relevance_rate = db.Column(db.Integer, nullable=False, default=0)
    data_source = db.Column(db.String(50), nullable=False, default="模拟数据")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "studentNo": self.student_no,
            "name": self.name,
            "gender": self.gender,
            "major": self.major,
            "education": self.education,
            "graduationYear": self.graduation_year,
            "employmentStatus": self.employment_status,
            "salary": self.salary,
            "province": self.province,
            "city": self.city,
            "companyType": self.company_type,
            "jobTitle": self.job_title,
            "isRelated": self.is_related,
            "relevanceRate": self.relevance_rate,
            "dataSource": self.data_source,
        }
