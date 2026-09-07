from __future__ import annotations

import pandas as pd
import pytest

from app import create_app
from app.config import Config
from app.extensions import db


class TestConfig(Config):
    TESTING = True
    DB_TYPE = "sqlite"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"


@pytest.fixture()
def app():
    application = create_app(TestConfig)
    with application.app_context():
        db.create_all()
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def sample_frame() -> pd.DataFrame:
    return pd.DataFrame([
        {
            "学号": "T2025001", "姓名": "张一", "性别": "女", "专业": "软件工程",
            "学历": "本科", "毕业年份": 2025, "就业状态": "已就业", "月薪": 9000,
            "就业省份": "广东省", "就业城市": "深圳", "企业类型": "民营企业",
            "岗位名称": "后端开发工程师", "岗位对口": "是", "对口率": 100,
            "数据来源": "测试数据",
        },
        {
            "学号": "T2025002", "姓名": "李二", "性别": "男", "专业": "软件工程",
            "学历": "本科", "毕业年份": 2025, "就业状态": "待就业", "月薪": 0,
            "就业省份": "广东省", "就业城市": "深圳", "企业类型": "未填写",
            "岗位名称": "未填写", "岗位对口": "否", "对口率": 0,
            "数据来源": "测试数据",
        },
    ])
