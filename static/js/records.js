(function () {
  "use strict";

  let currentPage = 1;
  let totalPages = 1;
  let editingId = null;
  let lastRecords = [];

  function getFilters() {
    return {
      keyword: document.getElementById("keyword").value.trim(),
      major: document.getElementById("major").value,
      education: document.getElementById("education").value,
      province: document.getElementById("province").value,
      gender: document.getElementById("gender").value,
      graduation_year: document.getElementById("graduationYear").value,
      page: currentPage,
      pageSize: 10
    };
  }

  function buildQuery() {
    const params = new URLSearchParams();
    Object.entries(getFilters()).forEach(([key, value]) => {
      if (value) params.set(key, value);
    });
    return params.toString();
  }

  function fillSelect(id, values) {
    const select = document.getElementById(id);
    const current = select.value || initialFilters[id === "graduationYear" ? "graduation_year" : id] || "";
    values.forEach((value) => {
      const option = document.createElement("option");
      option.value = value;
      option.textContent = value;
      select.appendChild(option);
    });
    select.value = current;
  }

  function statusBadge(status) {
    const className = status === "已就业" ? "employment-status employed" : "employment-status waiting";
    return '<span class="' + className + '">' + status + "</span>";
  }

  function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, (character) => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
    })[character]);
  }

  function recordRow(record) {
    const row = document.createElement("tr");
    const cells = [
      record.studentNo, record.name, record.gender, record.major, record.education,
      record.graduationYear, statusBadge(record.employmentStatus),
      "¥" + Number(record.salary).toLocaleString(), record.province,
      record.companyType, record.jobTitle, record.isRelated
    ];
    cells.forEach((value) => {
      const cell = document.createElement("td");
      cell.innerHTML = value;
      row.appendChild(cell);
    });
    const actionCell = document.createElement("td");
    const editButton = document.createElement("button");
    editButton.type = "button";
    editButton.className = "table-action record-edit";
    editButton.textContent = "编辑";
    editButton.dataset.id = record.id;
    const deleteButton = document.createElement("button");
    deleteButton.type = "button";
    deleteButton.className = "table-action danger record-delete";
    deleteButton.textContent = "删除";
    deleteButton.dataset.id = record.id;
    actionCell.append(editButton, deleteButton);
    row.appendChild(actionCell);
    return row;
  }

  function renderRecords(result) {
    const tbody = document.getElementById("recordTableBody");
    tbody.innerHTML = "";
    if (!result.records.length) {
      tbody.innerHTML = '<tr><td colspan="13" class="loading">暂无匹配数据</td></tr>';
    } else {
      lastRecords = result.records;
      result.records.forEach((record) => tbody.appendChild(recordRow(record)));
    }
    document.getElementById("recordSummary").textContent = "共 " + result.total.toLocaleString() + " 条记录";
    currentPage = result.page;
    totalPages = Math.max(1, result.pages);
    document.getElementById("pageInfo").textContent = result.page + " / " + totalPages;
    document.getElementById("prevPage").disabled = result.page <= 1;
    document.getElementById("nextPage").disabled = result.page >= totalPages;
  }

  function requestJSON(url, method, payload) {
    return fetch(url, {
      method,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    }).then(async (response) => {
      const data = await response.json();
      if (!response.ok) throw new Error(data.message || "请求失败");
      return data;
    });
  }

  function openDialog(record = null) {
    const form = document.getElementById("recordForm");
    const dialog = document.getElementById("recordDialog");
    editingId = record ? record.id : null;
    document.getElementById("dialogTitle").textContent = record ? "编辑就业记录" : "新增就业记录";
    form.reset();
    if (record) {
      Object.entries(record).forEach(([key, value]) => {
        if (form.elements[key]) form.elements[key].value = value;
      });
      form.elements.studentNo.disabled = true;
    } else {
      form.elements.studentNo.disabled = false;
    }
    document.getElementById("dialogError").textContent = "";
    dialog.showModal();
  }

  async function saveRecord(event) {
    event.preventDefault();
    const form = document.getElementById("recordForm");
    const errorBox = document.getElementById("dialogError");
    const payload = Object.fromEntries(new FormData(form).entries());
    ["graduationYear", "salary", "relevanceRate"].forEach((key) => {
      payload[key] = Number(payload[key]);
    });
    const button = document.getElementById("saveRecord");
    button.disabled = true;
    try {
      if (editingId) await requestJSON("/api/records/" + editingId, "PUT", payload);
      else await requestJSON("/api/records", "POST", payload);
      document.getElementById("recordDialog").close();
      currentPage = 1;
      loadRecords();
    } catch (error) {
      errorBox.textContent = error.message;
    } finally {
      button.disabled = false;
    }
  }

  async function deleteRecord(recordId) {
    if (!confirm("确认删除这条就业记录吗？")) return;
    try {
      await requestJSON("/api/records/" + recordId, "DELETE", {});
      loadRecords();
    } catch (error) {
      alert(error.message);
    }
  }

  async function loadRecords() {
    try {
      const response = await fetch("/api/records?" + buildQuery());
      if (!response.ok) throw new Error("记录接口请求失败");
      renderRecords(await response.json());
      const query = buildQuery();
      document.getElementById("exportCsv").href = "/api/export?format=csv&" + query;
      document.getElementById("exportExcel").href = "/api/export?format=xlsx&" + query;
    } catch (error) {
      console.error(error);
      alert(error.message || "数据加载失败");
    }
  }

  async function handleImport(event) {
    event.preventDefault();
    const resultBox = document.getElementById("importResult");
    resultBox.className = "import-result loading";
    resultBox.textContent = "正在导入并清洗数据";
    const formData = new FormData();
    formData.append("file", document.getElementById("fileInput").files[0]);
    try {
      const response = await fetch("/api/import", { method: "POST", body: formData });
      const data = await response.json();
      if (!response.ok || !data.success) throw new Error(data.message || "导入失败");
      resultBox.className = "import-result ok";
      resultBox.innerHTML = [
        "<strong>" + data.message + "</strong><br>",
        "原始行数：" + data.totalRows + "<br>",
        "重复删除：" + data.duplicatesRemoved + "<br>",
        "月薪异常：" + data.salaryOutliers + "<br>",
        "错误条数：" + data.errors.length
      ].join("");
      const droppedRows = data.droppedRows || [];
      if (droppedRows.length || data.errors.length) {
        resultBox.innerHTML += "<br><br>清洗明细：<br>" + [
          ...droppedRows.map((item) => "学号 " + item.studentNo + "：" + item.reason),
          ...data.errors
        ].slice(0, 8).map(escapeHTML).join("<br>");
      }
      currentPage = 1;
      loadRecords();
    } catch (error) {
      resultBox.className = "import-result error";
      resultBox.textContent = error.message;
    }
  }

  function initControls() {
    fillSelect("major", filterOptions.majors || []);
    fillSelect("education", filterOptions.educations || []);
    fillSelect("province", filterOptions.provinces || []);
    fillSelect("gender", filterOptions.genders || []);
    fillSelect("graduationYear", filterOptions.years || []);
    document.getElementById("importForm").addEventListener("submit", handleImport);
    document.getElementById("searchButton").addEventListener("click", () => {
      currentPage = 1;
      loadRecords();
    });
    document.getElementById("keyword").addEventListener("keydown", (event) => {
      if (event.key === "Enter") {
        currentPage = 1;
        loadRecords();
      }
    });
    document.getElementById("addRecordButton").addEventListener("click", () => openDialog());
    document.getElementById("recordForm").addEventListener("submit", saveRecord);
    document.getElementById("closeDialog").addEventListener("click", () => document.getElementById("recordDialog").close());
    document.getElementById("cancelDialog").addEventListener("click", () => document.getElementById("recordDialog").close());
    document.getElementById("recordTableBody").addEventListener("click", (event) => {
      const target = event.target.closest("button");
      if (!target) return;
      if (target.classList.contains("danger")) deleteRecord(target.dataset.id);
      else if (target.classList.contains("table-action")) {
        const record = lastRecords.find((item) => String(item.id) === target.dataset.id);
        if (record) openDialog(record);
      }
    });
    ["major", "education", "province", "gender", "graduationYear"].forEach((id) => {
      document.getElementById(id).addEventListener("change", () => {
        currentPage = 1;
        loadRecords();
      });
    });
    document.getElementById("resetButton").addEventListener("click", () => {
      ["keyword", "major", "education", "province", "gender", "graduationYear"].forEach((id) => {
        document.getElementById(id).value = "";
      });
      currentPage = 1;
      loadRecords();
    });
    document.getElementById("prevPage").addEventListener("click", () => {
      if (currentPage > 1) { currentPage -= 1; loadRecords(); }
    });
    document.getElementById("nextPage").addEventListener("click", () => {
      if (currentPage < totalPages) { currentPage += 1; loadRecords(); }
    });
    loadRecords();
  }

  initControls();
})();
