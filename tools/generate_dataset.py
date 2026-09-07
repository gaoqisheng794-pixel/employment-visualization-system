from __future__ import annotations

import random
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[1]
OUTPUT_PATH = BASE_DIR / "data" / "employment_records.csv"

MAJORS = [
    "计算机科学与技术",
    "软件工程",
    "数据科学与大数据技术",
    "人工智能",
    "网络工程",
    "电子信息工程",
    "通信工程",
    "机械设计制造及其自动化",
    "会计学",
    "市场营销",
    "英语",
    "工商管理",
]

EDUCATIONS = ["专科", "本科", "硕士", "博士"]

PROVINCES = {
    "广东省": ["广州", "深圳", "东莞", "佛山"],
    "北京市": ["北京"],
    "上海市": ["上海"],
    "江苏省": ["南京", "苏州", "无锡", "常州"],
    "浙江省": ["杭州", "宁波", "温州"],
    "四川省": ["成都", "绵阳", "宜宾"],
    "湖北省": ["武汉", "宜昌", "襄阳"],
    "山东省": ["济南", "青岛", "烟台"],
    "陕西省": ["西安", "咸阳"],
    "福建省": ["福州", "厦门", "泉州"],
    "河南省": ["郑州", "洛阳"],
    "湖南省": ["长沙", "株洲"],
    "安徽省": ["合肥", "芜湖"],
    "重庆市": ["重庆"],
}

COMPANY_TYPES = [
    "民营企业",
    "国有企业",
    "外资企业",
    "合资企业",
    "事业单位",
    "政府机关",
    "自主创业",
]

JOB_TITLES = {
    "计算机科学与技术": ["软件开发工程师", "测试工程师", "运维工程师", "算法工程师"],
    "软件工程": ["前端开发工程师", "后端开发工程师", "全栈工程师", "DevOps工程师"],
    "数据科学与大数据技术": ["数据分析专员", "数据分析师", "大数据开发工程师", "BI工程师"],
    "人工智能": ["机器学习工程师", "算法工程师", "数据挖掘工程师", "AI产品助理"],
    "网络工程": ["网络工程师", "网络安全工程师", "系统工程师", "网络运维专员"],
    "电子信息工程": ["硬件工程师", "嵌入式工程师", "电子工程师", "测试工程师"],
    "通信工程": ["通信工程师", "网络优化工程师", "基站工程师", "售前技术支持"],
    "机械设计制造及其自动化": ["机械设计工程师", "工艺工程师", "自动化工程师", "设备工程师"],
    "会计学": ["会计专员", "审计助理", "财务助理", "税务专员"],
    "市场营销": ["市场专员", "品牌运营", "营销策划", "销售代表"],
    "英语": ["英语翻译", "外贸业务员", "教学助理", "海外运营"],
    "工商管理": ["人力资源专员", "行政专员", "管理培训生", "运营专员"],
}

MAJOR_SALARY = {
    "计算机科学与技术": 8600,
    "软件工程": 9000,
    "数据科学与大数据技术": 9300,
    "人工智能": 10400,
    "网络工程": 7800,
    "电子信息工程": 7600,
    "通信工程": 7900,
    "机械设计制造及其自动化": 6800,
    "会计学": 6200,
    "市场营销": 6000,
    "英语": 6100,
    "工商管理": 6300,
}

EDUCATION_BONUS = {
    "专科": 0.90,
    "本科": 1.00,
    "硕士": 1.28,
    "博士": 1.60,
}

CITY_BONUS = {
    "北京": 1.22,
    "上海": 1.24,
    "深圳": 1.18,
    "杭州": 1.12,
    "广州": 1.08,
    "苏州": 1.05,
    "南京": 1.04,
    "成都": 0.96,
    "武汉": 0.95,
    "西安": 0.90,
}


def rounded(value: float, step: int = 50) -> int:
    return int(round(value / step) * step)


def generate_row(index: int) -> dict:
    major = random.choice(MAJORS)
    education = random.choices(EDUCATIONS, weights=[10, 72, 16, 2], k=1)[0]
    province = random.choices(
        list(PROVINCES.keys()),
        weights=[16, 11, 10, 10, 9, 7, 7, 6, 6, 5, 5, 4, 4, 4],
        k=1,
    )[0]
    city = random.choice(PROVINCES[province])
    graduation_year = random.choices(
        [2021, 2022, 2023, 2024, 2025],
        weights=[13, 16, 21, 24, 26],
        k=1,
    )[0]
    employment_status = random.choices(
        ["已就业", "待就业"],
        weights=[93, 7],
        k=1,
    )[0]

    if employment_status == "待就业":
        return {
            "学号": f"S{graduation_year}{index:05d}",
            "姓名": f"毕业生{index:04d}",
            "性别": random.choices(["男", "女"], weights=[53, 47], k=1)[0],
            "专业": major,
            "学历": education,
            "毕业年份": graduation_year,
            "就业状态": employment_status,
            "月薪": 0,
            "就业省份": province,
            "就业城市": city,
            "企业类型": "未填写",
            "岗位名称": "未填写",
            "岗位对口": "否",
            "对口率": 0,
            "数据来源": "模拟数据",
        }

    base = MAJOR_SALARY[major] * EDUCATION_BONUS[education]
    base *= CITY_BONUS.get(city, 0.92)
    base *= random.uniform(0.80, 1.35)
    if graduation_year >= 2024:
        base *= random.uniform(1.03, 1.08)
    company_type = random.choices(
        COMPANY_TYPES,
        weights=[38, 17, 12, 10, 11, 7, 5],
        k=1,
    )[0]
    is_related = random.choices(["是", "否"], weights=[78, 22], k=1)[0]
    relevance_rate = 100 if is_related == "是" else random.randint(20, 60)

    return {
        "学号": f"S{graduation_year}{index:05d}",
        "姓名": f"毕业生{index:04d}",
        "性别": random.choices(["男", "女"], weights=[52, 48], k=1)[0],
        "专业": major,
        "学历": education,
        "毕业年份": graduation_year,
        "就业状态": employment_status,
        "月薪": rounded(base),
        "就业省份": province,
        "就业城市": city,
        "企业类型": company_type,
        "岗位名称": random.choice(JOB_TITLES[major]),
        "岗位对口": is_related,
        "对口率": relevance_rate,
        "数据来源": "模拟数据",
    }


def generate_dataset(count: int = 1500) -> pd.DataFrame:
    random.seed(2026)
    data = [generate_row(index) for index in range(1, count + 1)]
    frame = pd.DataFrame(data)
    return frame


def main() -> None:
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    frame = generate_dataset()
    frame.to_csv(OUTPUT_PATH, index=False, encoding="utf-8-sig")
    print(f"已生成 {len(frame)} 条记录：{OUTPUT_PATH}")


if __name__ == "__main__":
    main()
