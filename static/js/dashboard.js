(function () {
  "use strict";

  const charts = new Map();
  const colorPalette = ["#5FD9D0", "#61A4FF", "#67E0A3", "#F2C66D", "#F98A94", "#B58CFF", "#7EE0FF", "#8FE388"];
  let chinaMapReady = false;
  let chinaProvinceNames = [];

  function getFilters() {
    return {
      major: document.getElementById("major").value,
      education: document.getElementById("education").value,
      province: document.getElementById("province").value,
      graduation_year: document.getElementById("graduationYear").value
    };
  }

  function buildQuery(filters) {
    const params = new URLSearchParams();
    Object.entries(filters).forEach(([key, value]) => {
      if (value) params.set(key, value);
    });
    return params.toString();
  }

  function fillSelect(id, values) {
    const select = document.getElementById(id);
    if (!select) return;
    const current = select.value || initialFilters[id === "graduationYear" ? "graduation_year" : id] || "";
    values.forEach((value) => {
      const option = document.createElement("option");
      option.value = value;
      option.textContent = value;
      select.appendChild(option);
    });
    select.value = current;
  }

  function createChart(id) {
    const element = document.getElementById(id);
    if (!element) return null;
    const chart = echarts.init(element);
    charts.set(id, chart);
    return chart;
  }

  function baseGrid() {
    return { left: 42, right: 22, top: 44, bottom: 58, containLabel: true };
  }

  function axisStyle(data) {
    return {
      type: "category",
      data,
      axisLine: { lineStyle: { color: "rgba(94,148,164,0.45)" } },
      axisTick: { show: false },
      axisLabel: { color: "#8EA9B4", fontSize: 10, interval: 0, rotate: 30 }
    };
  }

  function renderEmploymentRate(data) {
    createChart("employmentRateChart").setOption({
      color: ["#5FD9D0"],
      grid: baseGrid(),
      tooltip: { trigger: "axis", valueFormatter: (value) => value + "%" },
      xAxis: axisStyle(data.majors),
      yAxis: { type: "value", axisLabel: { color: "#8EA9B4", formatter: "{value}%" }, splitLine: { lineStyle: { color: "rgba(94,148,164,0.12)" } } },
      series: [{
        name: "就业率",
        type: "bar",
        data: data.rates,
        barMaxWidth: 30,
        itemStyle: { borderRadius: [2, 2, 0, 0], color: "#5FD9D0" },
        label: { show: true, position: "top", color: "#E9F6F8", fontSize: 10, formatter: "{c}%" }
      }]
    });
  }

  function renderSalaryDistribution(data) {
    createChart("salaryDistributionChart").setOption({
      color: ["#61A4FF", "#5FD9D0", "#F2C66D"],
      grid: baseGrid(),
      tooltip: { trigger: "axis" },
      legend: { right: 8, top: 6, textStyle: { color: "#8EA9B4" }, itemWidth: 10, itemHeight: 10 },
      xAxis: axisStyle(data.majors),
      yAxis: { type: "value", axisLabel: { color: "#8EA9B4" }, splitLine: { lineStyle: { color: "rgba(94,148,164,0.12)" } } },
      series: [
        { name: "平均月薪", type: "bar", data: data.average, barMaxWidth: 16, itemStyle: { color: "#61A4FF" } },
        { name: "最低月薪", type: "line", data: data.minimum, symbolSize: 5, lineStyle: { width: 2, color: "#F98A94" }, itemStyle: { color: "#F98A94" } },
        { name: "最高月薪", type: "line", data: data.maximum, symbolSize: 5, lineStyle: { width: 2, color: "#67E0A3" }, itemStyle: { color: "#67E0A3" } }
      ]
    });
  }

  function renderRegionDistribution(data) {
    const valueMap = new Map(data.map((item) => [item.name, item]));
    const mapData = chinaProvinceNames.map((name) => valueMap.get(name) || {
      name,
      fullName: name,
      value: 0
    });

    createChart("regionDistributionChart").setOption({
      tooltip: {
        trigger: "item",
        formatter: (params) => {
          const name = params.data?.fullName || params.name;
          return `${name}<br/>毕业生人数：${params.value}`;
        }
      },
      visualMap: {
        min: 0,
        max: Math.max(...data.map((item) => item.value), 10),
        left: 12,
        bottom: 16,
        text: ["高", "低"],
        calculable: true,
        textStyle: { color: "#8EA9B4" },
        inRange: { color: ["#0F3A48", "#3F9EA4", "#67E0A3", "#F2C66D"] }
      },
      series: [{
        type: "map",
        map: "china",
        roam: false,
        zoom: 1.16,
        center: [104.5, 36.5],
        selectedMode: false,
        itemStyle: { areaColor: "rgba(15,58,72,0.55)", borderColor: "rgba(151,208,211,0.4)" },
        emphasis: { label: { color: "#E9F6F8" }, itemStyle: { areaColor: "#5FD9D0" } },
        data: mapData
      }]
    });
  }

  function renderCompanyType(data) {
    createChart("companyTypeChart").setOption({
      color: colorPalette,
      tooltip: { trigger: "item", formatter: "{b}<br/>人数：{c} ({d}%)" },
      legend: { bottom: 4, left: 8, type: "scroll", textStyle: { color: "#8EA9B4", fontSize: 10 }, itemWidth: 10, itemHeight: 10 },
      series: [{
        name: "企业类型",
        type: "pie",
        radius: ["42%", "66%"],
        center: ["50%", "46%"],
        avoidLabelOverlap: true,
        itemStyle: { borderColor: "#0F2029", borderWidth: 2 },
        label: { color: "#E9F6F8", fontSize: 10, formatter: "{b}\n{d}%" },
        labelLine: { lineStyle: { color: "rgba(142,169,180,0.5)" } },
        data
      }]
    });
  }

  function renderRelevanceTrend(data) {
    createChart("relevanceTrendChart").setOption({
      color: ["#67E0A3"],
      grid: baseGrid(),
      tooltip: { trigger: "axis", valueFormatter: (value) => value + "%" },
      xAxis: { ...axisStyle(data.years), axisLabel: { color: "#8EA9B4" } },
      yAxis: { type: "value", min: 0, max: 100, axisLabel: { color: "#8EA9B4", formatter: "{value}%" }, splitLine: { lineStyle: { color: "rgba(94,148,164,0.12)" } } },
      series: [{
        name: "对口率",
        type: "line",
        data: data.rates,
        smooth: true,
        symbolSize: 7,
        lineStyle: { width: 3, color: "#67E0A3" },
        itemStyle: { color: "#67E0A3" },
        areaStyle: { color: "rgba(103,224,163,0.14)" }
      }]
    });
  }

  function renderGenderComparison(data) {
    createChart("genderComparisonChart").setOption({
      color: ["#61A4FF", "#F98A94"],
      grid: baseGrid(),
      tooltip: { trigger: "axis" },
      legend: { right: 8, top: 4, textStyle: { color: "#8EA9B4" }, itemWidth: 10, itemHeight: 10 },
      xAxis: { ...axisStyle(data.genders), axisLabel: { color: "#E9F6F8", fontSize: 12 } },
      yAxis: [
        { type: "value", name: "就业率", min: 0, max: 100, axisLabel: { color: "#8EA9B4", formatter: "{value}%" }, splitLine: { lineStyle: { color: "rgba(94,148,164,0.12)" } } },
        { type: "value", name: "平均月薪", axisLabel: { color: "#8EA9B4" }, splitLine: { show: false } }
      ],
      series: [
        { name: "就业率", type: "bar", data: data.employmentRates, barWidth: 38, itemStyle: { borderRadius: [2, 2, 0, 0], color: "#61A4FF" } },
        { name: "平均月薪", type: "line", yAxisIndex: 1, data: data.averageSalaries, symbolSize: 7, lineStyle: { width: 3, color: "#F98A94" }, itemStyle: { color: "#F98A94" } }
      ]
    });
  }

  function renderOverview(data) {
    const overview = data.overview;
    document.getElementById("totalCount").textContent = overview.totalCount.toLocaleString();
    document.getElementById("employmentRate").textContent = overview.employmentRate.toFixed(1) + "%";
    document.getElementById("averageSalary").textContent = "¥" + overview.averageSalary.toLocaleString();
    document.getElementById("relatedRate").textContent = overview.relatedRate.toFixed(1) + "%";
    document.getElementById("provinceCount").textContent = overview.provinceCount;
    document.getElementById("majorCount").textContent = overview.majorCount;
  }

  async function loadChinaMap() {
    if (chinaMapReady) return;
    const response = await fetch(`/static/map/china.json?v=${window.MAP_VERSION || "20260906"}`);
    if (!response.ok) throw new Error("地图数据加载失败");
    const geoJson = await response.json();
    echarts.registerMap("china", geoJson);
    chinaProvinceNames = geoJson.features
      .map((feature) => feature.properties?.name)
      .filter(Boolean);
    chinaMapReady = true;
  }

  async function loadDashboard() {
    const query = buildQuery(getFilters());
    const panels = document.querySelectorAll(".chart-panel");
    panels.forEach((panel) => panel.classList.add("loading"));
    try {
      await loadChinaMap();
      const response = await fetch("/api/dashboard?" + query);
      if (!response.ok) throw new Error("数据接口请求失败");
      const data = await response.json();
      renderOverview(data);
      renderEmploymentRate(data.employmentByMajor);
      renderSalaryDistribution(data.salaryByMajor);
      renderRegionDistribution(data.regionDistribution);
      renderCompanyType(data.companyTypes);
      renderRelevanceTrend(data.relevanceTrend);
      renderGenderComparison(data.genderComparison);
    } catch (error) {
      console.error(error);
      alert(error.message || "数据加载失败");
    } finally {
      panels.forEach((panel) => panel.classList.remove("loading"));
    }
  }

  function initControls() {
    fillSelect("major", filterOptions.majors || []);
    fillSelect("education", filterOptions.educations || []);
    fillSelect("province", filterOptions.provinces || []);
    fillSelect("graduationYear", filterOptions.years || []);
    document.getElementById("refreshButton").addEventListener("click", loadDashboard);
    document.getElementById("resetButton").addEventListener("click", () => {
      document.getElementById("major").value = "";
      document.getElementById("education").value = "";
      document.getElementById("province").value = "";
      document.getElementById("graduationYear").value = "";
      loadDashboard();
    });
    ["major", "education", "province", "graduationYear"].forEach((id) => {
      document.getElementById(id).addEventListener("change", loadDashboard);
    });
    window.addEventListener("resize", () => charts.forEach((chart) => chart.resize()));
  }

  initControls();
  loadDashboard();
})();
