const path = require("node:path");
const { chromium } = require("C:/Users/叶老/AppData/Local/npm-cache/_npx/e41f203b7505f1fb/node_modules/playwright");

const BASE_URL = process.env.QA_BASE_URL || "http://127.0.0.1:5000";
const STAMP = process.env.QA_STAMP || String(Date.now());
const results = [];

function check(name, passed, detail = "") {
  results.push({ name, passed, detail });
  console.log(`${passed ? "PASS" : "FAIL"} ${name}${detail ? ` - ${detail}` : ""}`);
}

async function waitForResponse(page, method, urlPart) {
  return page.waitForResponse(
    (response) => response.request().method() === method && response.url().includes(urlPart),
    { timeout: 10000 }
  );
}

async function fillNewRecord(page, stamp) {
  await page.getByRole("button", { name: "新增记录" }).click();
  await page.fill("#studentId", `QA-${stamp}`);
  await page.fill("#studentName", "回归测试学生");
  await page.selectOption("#dialogGender", "男");
  await page.fill("#dialogMajor", "计算机科学与技术");
  await page.selectOption("#dialogDegree", "本科");
  await page.fill("#dialogProvince", "北京");
  await page.fill("#dialogCity", "北京市");
  await page.fill("#dialogCompanyType", "国有企业");
  await page.fill("#dialogJobTitle", "软件开发");
  await page.fill("#dialogGraduationYear", "2026");
  await page.fill("#dialogSalary", "12345");
  await page.selectOption("#dialogIsRelated", "是");
  await page.fill("#dialogRelevanceRate", "85");
}

async function testDesktop(context) {
  const page = await context.newPage();
  const consoleErrors = [];
  page.on("pageerror", (error) => consoleErrors.push(error.message));
  page.on("console", (message) => {
    if (message.type() === "error") consoleErrors.push(message.text());
  });

  await page.goto(`${BASE_URL}/records`, { waitUntil: "networkidle" });
  const initialRows = await page.locator("#recordTableBody tr").count();
  check("记录页面加载", initialRows > 0, `${initialRows} rows`);

  await fillNewRecord(page, STAMP);
  const createResponse = await Promise.all([
    waitForResponse(page, "POST", "/api/records"),
    page.click("#saveRecord"),
  ]).then((items) => items[0]);
  check("新增记录接口", createResponse.status() === 201, `HTTP ${createResponse.status()}`);
  await page.waitForTimeout(500);

  const createRow = page.locator("#recordTableBody tr", { hasText: `QA-${STAMP}` });
  const createVisible = await createRow.count() > 0;
  const createText = createVisible ? await createRow.first().textContent() : "";
  check("新增记录展示", createVisible && createText.includes("¥12,345"), "界面表格已刷新");

  if (createVisible) {
    await createRow.first().locator(".record-edit").click();
    await page.fill("#dialogSalary", "23456");
    const updateResponse = await Promise.all([
      waitForResponse(page, "PUT", "/api/records"),
      page.click("#saveRecord"),
    ]).then((items) => items[0]);
    check("编辑记录接口", updateResponse.status() === 200, `HTTP ${updateResponse.status()}`);
    await page.waitForTimeout(500);
  const updatedText = await page.locator("#recordTableBody tr", { hasText: `QA-${STAMP}` }).first().textContent();
    check("编辑记录展示", updatedText.includes("¥23,456"), "薪资已更新");

    page.once("dialog", (dialog) => dialog.accept());
    const deleteResponse = await Promise.all([
      waitForResponse(page, "DELETE", "/api/records"),
      page.locator("#recordTableBody tr", { hasText: `QA-${STAMP}` }).first().locator(".record-delete").click(),
    ]).then((items) => items[0]);
    check("删除记录接口", deleteResponse.status() === 200, `HTTP ${deleteResponse.status()}`);
    await page.waitForTimeout(500);
    check("删除记录展示", await page.locator("#recordTableBody tr", { hasText: `QA-${STAMP}` }).count() === 0, "记录已移除");
  }

  check("桌面端无 JS 错误", consoleErrors.length === 0, consoleErrors.join("; "));
  await page.screenshot({ path: "docs/deliverables/qa-records-crud.png", fullPage: true });
  await page.close();
}

async function testImport(context) {
  const page = await context.newPage();
  await page.goto(`${BASE_URL}/records`, { waitUntil: "networkidle" });
  await page.locator("#fileInput").setInputFiles({
    name: `qa-dirty-${STAMP}.csv`,
    mimeType: "text/csv",
    buffer: Buffer.from(
      [
        "学号,姓名,性别,专业,学历,毕业年份,就业状态,月薪,就业省份,就业城市,企业类型,岗位名称,岗位对口,对口率,数据来源",
        `QA-DIRTY-${STAMP},测试有效,男,计算机科学与技术,本科,2026,已就业,9000,北京,北京市,国有企业,软件开发,是,90,回归测试`,
        `QA-DIRTY-${STAMP},测试重复,女,计算机科学与技术,本科,2026,已就业,8000,北京,北京市,民营企业,软件开发,是,80,回归测试`,
        `QA-BAD-${STAMP},测试异常,其他,计算机科学与技术,本科,2026,已就业,8000,北京,北京市,民营企业,软件开发,是,80,回归测试`,
        `QA-BAD2-${STAMP},测试薪资,女,计算机科学与技术,本科,2026,已就业,60000,北京,北京市,民营企业,软件开发,是,80,回归测试`,
      ].join("\n"),
      "utf-8"
    ),
  });
  const importResponse = await Promise.all([
    waitForResponse(page, "POST", "/api/import"),
    page.click("form#importForm button[type=submit]"),
  ]).then((items) => items[0]);
  const report = await importResponse.json();
  const droppedText = (report.droppedRows || []).map((item) => `${item.studentNo}:${item.reason}`).join(" | ");
  check(
    "导入清洗明细",
    droppedText.includes("重复学号") && droppedText.includes("性别必须为男或女") && droppedText.includes("月薪数值不合法"),
    droppedText
  );
  await page.waitForTimeout(500);
  await page.screenshot({ path: "docs/deliverables/qa-import-report.png", fullPage: true });
  await page.close();
}

async function testMobile(context) {
  const page = await context.newPage();
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(`${BASE_URL}/records`, { waitUntil: "networkidle" });
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
  await page.getByRole("button", { name: "新增记录" }).click();
  const dialogMetrics = await page.evaluate(() => {
    const dialog = document.querySelector("#recordDialog");
    const grid = dialog.querySelector(".form-grid");
    return {
      open: dialog.open,
      width: dialog.getBoundingClientRect().width,
      gridColumns: getComputedStyle(grid).gridTemplateColumns.split(" ").length,
      overflow: dialog.scrollWidth - dialog.clientWidth,
    };
  });
  check("移动端无横向溢出", overflow <= 0, `${overflow}px`);
  check("移动端弹窗可用", dialogMetrics.open && dialogMetrics.gridColumns === 1 && dialogMetrics.overflow <= 0, JSON.stringify(dialogMetrics));
  await page.screenshot({ path: "docs/deliverables/qa-mobile-dialog.png", fullPage: true });
  await page.close();
}

async function run() {
  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({ viewport: { width: 1600, height: 1000 } });
  try {
    await testDesktop(context);
    await testImport(context);
    await testMobile(context);
  } finally {
    await browser.close();
  }
  const failed = results.filter((item) => !item.passed);
  process.exitCode = failed.length ? 1 : 0;
}

run().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
