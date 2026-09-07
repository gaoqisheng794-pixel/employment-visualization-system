from __future__ import annotations

import pandas as pd

from app.services.data_processor import clean_dataframe, normalize_province


def test_normalize_province_converts_full_names_for_china_map():
    assert normalize_province("广东省") == "广东"
    assert normalize_province("北京市") == "北京"
    assert normalize_province("内蒙古自治区") == "内蒙古"
    assert normalize_province("广西壮族自治区") == "广西"
    assert normalize_province("新疆维吾尔自治区") == "新疆"
    assert normalize_province("香港特别行政区") == "香港"
    assert normalize_province("黑龙江") == "黑龙江"
    assert normalize_province("") == ""


def test_clean_dataframe_removes_duplicate_missing_and_invalid_rows():
    frame = pd.DataFrame([
        {
            "学号": "S001", "姓名": "测试一", "性别": "女", "专业": "软件工程",
            "学历": "本科", "毕业年份": 2025, "就业状态": "已就业", "月薪": 10000,
            "就业省份": "广东省", "就业城市": "深圳", "企业类型": "民营企业",
            "岗位名称": "开发工程师", "岗位对口": "是", "对口率": 100,
            "数据来源": "测试",
        },
        {
            "学号": "S001", "姓名": "重复行", "性别": "男", "专业": "软件工程",
            "学历": "本科", "毕业年份": 2025, "就业状态": "已就业", "月薪": 9000,
            "就业省份": "广东省", "就业城市": "深圳", "企业类型": "民营企业",
            "岗位名称": "开发工程师", "岗位对口": "否", "对口率": 0,
            "数据来源": "测试",
        },
        {
            "学号": "S002", "姓名": "异常学历", "性别": "男", "专业": "软件工程",
            "学历": "预科", "毕业年份": 2025, "就业状态": "已就业", "月薪": 9000,
            "就业省份": "广东省", "就业城市": "深圳", "企业类型": "民营企业",
            "岗位名称": "开发工程师", "岗位对口": "否", "对口率": 0,
            "数据来源": "测试",
        },
        {
            "学号": "S003", "姓名": "异常薪资", "性别": "男", "专业": "软件工程",
            "学历": "本科", "毕业年份": 2025, "就业状态": "已就业", "月薪": 999999,
            "就业省份": "广东省", "就业城市": "深圳", "企业类型": "民营企业",
            "岗位名称": "开发工程师", "岗位对口": "否", "对口率": 0,
            "数据来源": "测试",
        },
    ])

    cleaned, report = clean_dataframe(frame)
    assert report.total_rows == 4
    assert report.duplicates_removed == 1
    assert report.salary_outliers == 1
    assert report.invalid_rows == 2
    assert report.valid_rows == 1
    assert cleaned.loc[0, "student_no"] == "S001"


def test_clean_dataframe_reports_dropped_row_details():
    frame = pd.DataFrame([
        {
            "学号": "S101", "姓名": "有效记录", "性别": "女", "专业": "软件工程",
            "学历": "本科", "毕业年份": 2025, "就业状态": "已就业", "月薪": 9000,
            "就业省份": "广东省", "就业城市": "深圳", "企业类型": "民营企业",
            "岗位名称": "开发工程师", "岗位对口": "是", "对口率": 90,
            "数据来源": "测试",
        },
        {
            "学号": "S102", "姓名": "非法性别", "性别": "未知", "专业": "软件工程",
            "学历": "本科", "毕业年份": 2025, "就业状态": "已就业", "月薪": 9000,
            "就业省份": "广东省", "就业城市": "深圳", "企业类型": "民营企业",
            "岗位名称": "开发工程师", "岗位对口": "是", "对口率": 90,
            "数据来源": "测试",
        },
        {
            "学号": "", "姓名": "缺失学号", "性别": "女", "专业": "软件工程",
            "学历": "本科", "毕业年份": 2025, "就业状态": "已就业", "月薪": 9000,
            "就业省份": "广东省", "就业城市": "深圳", "企业类型": "民营企业",
            "岗位名称": "开发工程师", "岗位对口": "是", "对口率": 90,
            "数据来源": "测试",
        },
    ])

    cleaned, report = clean_dataframe(frame)
    dropped_rows = report.to_dict()["droppedRows"]

    assert report.valid_rows == 1
    assert report.invalid_rows == 1
    assert report.missing_removed == 1
    assert len(dropped_rows) == 2
    assert {item["reason"] for item in dropped_rows} == {
        "性别必须为男或女", "关键字段缺失或为空"
    }
