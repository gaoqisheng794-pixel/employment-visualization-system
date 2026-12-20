# 基于Python的高校就业数据可视化分析系统

**[在线筛选模拟数据](https://xiao-ye.ccwu.cc/#demo) · [观看操作演示（1 分 53 秒）](https://xiao-ye.ccwu.cc/#features) · [下载完整视频](demo/assets/walkthrough.mp4)**

演示使用 12,000 条合成记录，按届别、专业和就业省份展示汇总结果。视频配有普通话解说和中文字幕，可按章节查看就业概览、导入与异常修正、专业聚类、就业预警、就业帮扶和统计报表。

演示录制自新版系统。下方说明对应本仓库原有的系统源码。要在本地预览[演示网页](demo/)，在仓库根目录运行 `python -m http.server 8765 --bind 127.0.0.1 --directory demo`，然后打开 [本地演示](http://127.0.0.1:8765/)。

## 项目简介

本项目是一个完整可运行的高校就业数据可视化分析系统，面向毕业设计演示、就业数据分析教学和小型数据治理场景。系统使用 Python + Flask + SQLAlchemy + Pandas + ECharts + HTML + CSS + JavaScript 实现，默认使用 SQLite，避免安装数据库服务；同时预留切换 MySQL 的方式。

系统内置 1500 条模拟高校就业数据，覆盖专业、学历、毕业年份、就业状态、月薪、就业省份、就业城市、企业类型、岗位名称、岗位对口率等字段，支持数据导入、自动清洗、数据查询、多维筛选、统计分析、可视化大屏和导出功能。

## 功能清单

- 可视化数据大屏：毕业生总数、就业率、平均月薪、岗位对口率、覆盖省份、覆盖专业。
- 核心图表：各专业就业率柱状图、各专业薪资分布图、就业地区分布地图、企业类型占比饼图、对口率趋势图、男女就业差异对比图。
- 数据导入：支持 CSV / XLSX / XLS 文件上传。
- 自动数据清洗：处理缺失值、重复学号、非法学历、非法性别、非法年份、异常薪资、待就业薪资归零。
- 数据查询与筛选：关键词 + 专业 + 学历 + 省份 + 性别 + 毕业年份。
- 数据管理：就业明细分页浏览，支持界面新增、修改、删除记录。
- 数据导出：按当前筛选条件导出 CSV 或 Excel。

## 目录结构

```text
employment-visualization-system/
├─ app/                     # Flask应用：模型、路由、服务层
├─ data/                    # 模拟数据与SQLite数据库
├─ static/                  # CSS、JavaScript、ECharts、中国地图
├─ templates/               # HTML模板
├─ tests/                   # pytest接口测试与清洗测试
├─ tools/                   # 数据集生成、论文/PPT生成脚本
├─ docs/thesis.md           # 论文Markdown源稿
├─ docs/deliverables/       # 论文docx与答辩PPT
├─ seed.py                  # 初始化数据库并导入默认数据
├─ run.py                   # 启动入口
└─ requirements.txt         # 依赖清单
```

## 环境要求

- Python 3.10 或以上版本
- Windows / macOS / Linux 均可
- 默认无需安装 MySQL，SQLite 自动创建
- 浏览器建议使用 Chrome 或 Edge

## 环境配置教程

### 1. 创建虚拟环境

进入项目根目录 `employment-visualization-system`。

Windows PowerShell：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Windows CMD：

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

macOS / Linux：

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 初始化数据

```bash
python seed.py --recreate
```

该命令会重建数据表并导入 `data/employment_records.csv` 中的 1500 条模拟数据。控制台会显示清洗报告。

### 4. 启动系统

```bash
python run.py
```

浏览器打开：

```text
http://127.0.0.1:5000/
```

数据管理页面：

```text
http://127.0.0.1:5000/records
```

## 使用教程

### 数据大屏

1. 打开首页，等待指标卡片和图表渲染完成。
2. 在筛选栏选择专业、学历、省份或毕业年份。
3. 系统会自动刷新指标卡片和全部图表。
4. 点击“重置”恢复展示全部数据。

### 数据导入与清洗

1. 进入“数据管理”页面。
2. 点击“选择文件”，选择符合模板的 CSV / XLSX / XLS 文件。
3. 点击“导入并清洗”。
4. 系统显示原始行数、有效行数、重复删除数量、薪资异常数量和错误条数。
5. 导入成功后，明细表自动刷新。

导入文件必须包含以下中文列名：

```text
学号, 姓名, 性别, 专业, 学历, 毕业年份, 就业状态, 月薪, 就业省份, 就业城市, 企业类型, 岗位名称, 岗位对口, 对口率, 数据来源
```

其中：

- 性别只能是：男、女。
- 学历只能是：专科、本科、硕士、博士。
- 就业状态只能是：已就业、待就业。
- 月薪应为 0 到 50000；待就业记录系统会自动归零。
- 对口率应为 0 到 100。
- 学号重复时，系统保留首条清洗记录并在入库时更新相同记录。
- 导入报告会展示被剔除记录的学号和原因，最多显示前 8 条，便于逐行复核。

### 新增、修改和删除记录

1. 在数据管理页点击“新增记录”，填写就业信息后保存。
2. 点击明细表任意记录右侧的“编辑”，可修改该条记录。
3. 点击“删除”并确认后，该条记录会从数据库移除。
4. 新增时学号不能重复；修改时学号保持只读。
5. 系统会校验性别、学历、就业状态、毕业年份、月薪和对口率取值范围。

### 数据查询与筛选

数据管理页支持以下条件组合查询：

- 关键词：匹配姓名、专业、岗位名称。
- 专业、学历、省份、性别、毕业年份。
- 查询后点击“导出 CSV”或“导出 Excel”，导出的就是当前筛选结果。

## 模拟数据集

默认数据文件为：

```text
data/employment_records.csv
```

字段包括：学号、姓名、性别、专业、学历、毕业年份、就业状态、月薪、就业省份、就业城市、企业类型、岗位名称、岗位对口、对口率、数据来源。

如需重新生成数据：

```bash
python tools/generate_dataset.py
```

然后重新初始化：

```bash
python seed.py --recreate
```

## MySQL 配置

当前版本默认使用 SQLite，开箱即用。若需要切换 MySQL，可修改 `app/config.py`：

```python
SQLALCHEMY_DATABASE_URI = "mysql+pymysql://root:your-password@127.0.0.1:3306/employment_visualization?charset=utf8mb4"
```

需要安装：

```bash
pip install pymysql
```

然后创建数据库：

```sql
CREATE DATABASE employment_visualization DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

再运行初始化命令：

```bash
python seed.py --recreate
```

## 测试命令

```bash
pytest -q
```

当前测试覆盖数据清洗、总览分析、分页查询、关键词筛选、导出接口、记录校验和favicon访问。

## 毕设成品位置

论文 Markdown 源稿：

```text
docs/thesis.md
```

Word 论文：

```text
docs/deliverables/基于Python的高校就业数据可视化分析系统毕业论文.docx
```

答辩 PPT：

```text
docs/deliverables/高校就业数据可视化分析系统答辩PPT.pptx
```

答辩问答文档：

```text
docs/deliverables/答辩常见问题及标准答案.md
```

## 运行常见问题

### 端口被占用

修改 `run.py`：

```python
app.run(host="127.0.0.1", port=5001, debug=True)
```

或先停止占用 5000 端口的程序。

### 页面图表不显示

确认浏览器已访问 `http://127.0.0.1:5000/`，不要直接双击 HTML 文件；确认先运行了 `python seed.py --recreate`。

### CSV导入乱码

系统已尝试 UTF-8 BOM、GBK、GB18030。若仍乱码，建议在 Excel 中另存为 CSV UTF-8 后重新导入。

### 数据库切换

删除 `data/employment.sqlite3` 后重新运行 `python seed.py --recreate` 即可重置演示数据。
