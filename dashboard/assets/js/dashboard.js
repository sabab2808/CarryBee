const initialData = window.CARRYBEE_DATA;
let orders = initialData.orders;
let deliveryMen = initialData.deliveryMen;
Chart.defaults.color = "#91a9b9";
Chart.defaults.borderColor = "rgba(255,255,255,.10)";
Chart.defaults.font.family = "Inter, Segoe UI, sans-serif";
Chart.defaults.animation = { duration: 1100, easing: "easeOutQuart" };
let byId = new Map(
  deliveryMen.map((person) => [String(person.delivery_man_id), person]),
);
const dateOf = (order) => String(order.order_delivery_date).slice(0, 10);
let dates = orders.map(dateOf).sort();
const dateLabel = (iso) =>
  new Date(iso + "T00:00:00").toLocaleDateString("en-GB", {
    day: "numeric",
    month: "short",
    year: "numeric",
  });
let cities = [
  ...new Set(
    orders.flatMap((order) => [order.pickup_city, order.delivery_city]),
  ),
].sort((a, b) => a.localeCompare(b));
const statusColors = {
  Delivery: "#32d6a0",
  Return: "#ffbd59",
  Lost: "#ff7187",
};
const extraColors = ["#579fff", "#af8bff", "#53c6e8", "#ff8e63"];
let activeOrders = [],
  currentTopMen = [],
  detailSelection = null,
  detailPage = 0;
const detailPageSize = 25;
function fillCitySelect(id, label) {
  const select = document.getElementById(id);
  while (select.options.length > 1) select.remove(1);
  cities.forEach((city) => {
    const option = document.createElement("option");
    option.value = city;
    option.textContent = city;
    select.append(option);
  });
  select.setAttribute("aria-label", label);
}
const dateFrom = document.getElementById("dateFrom"),
  dateTo = document.getElementById("dateTo");
function refreshFilterOptions() {
  cities = [
    ...new Set(
      orders
        .flatMap((order) => [order.pickup_city, order.delivery_city])
        .filter(Boolean),
    ),
  ].sort((a, b) => a.localeCompare(b));
  fillCitySelect("deliveryCityFilter", "Filter by delivery city");
  fillCitySelect("pickupCityFilter", "Filter by pickup city");
  dates = orders.map(dateOf).filter(Boolean).sort();
  dateFrom.min = dateTo.min = dates[0] || "";
  dateFrom.max = dateTo.max = dates[dates.length - 1] || "";
  dateFrom.value = dates[0] || "";
  dateTo.value = dates[dates.length - 1] || "";
}
refreshFilterOptions();
const number = (value, digits = 0) =>
  Number(value).toLocaleString("en-US", {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  });
function animateValue(element, value, digits = 0, suffix = "") {
  if (element._counterFrame) cancelAnimationFrame(element._counterFrame);
  const from = Number(element.dataset.current || 0),
    start = performance.now(),
    duration = 420;
  function step(now) {
    const t = Math.min((now - start) / duration, 1),
      eased = 1 - Math.pow(1 - t, 3);
    element.textContent =
      number(from + (value - from) * eased, digits) + suffix;
    if (t < 1) element._counterFrame = requestAnimationFrame(step);
    else {
      element.dataset.current = value;
      element._counterFrame = null;
    }
  }
  element._counterFrame = requestAnimationFrame(step);
}
const chartText = "#91a9b9";
const statusChart = new Chart(document.getElementById("status"), {
  type: "doughnut",
  data: {
    labels: [],
    datasets: [
      { data: [], backgroundColor: [], borderWidth: 0, hoverOffset: 8 },
    ],
  },
  options: {
    maintainAspectRatio: false,
    cutout: "67%",
    plugins: {
      legend: {
        position: "bottom",
        labels: {
          color: chartText,
          padding: 18,
          usePointStyle: true,
          pointStyle: "circle",
        },
      },
    },
  },
});
const cityChart = new Chart(document.getElementById("city"), {
  type: "bar",
  data: {
    labels: [],
    datasets: [
      {
        label: "Total orders",
        data: [],
        backgroundColor: "rgba(69,145,255,.68)",
        borderRadius: 5,
        yAxisID: "y",
      },
      {
        label: "Delivery success",
        data: [],
        type: "line",
        borderColor: "#32d6a0",
        backgroundColor: "#32d6a0",
        pointRadius: 3,
        tension: 0.32,
        yAxisID: "y1",
      },
    ],
  },
  options: {
    maintainAspectRatio: false,
    interaction: { mode: "index", intersect: false },
    plugins: {
      legend: {
        labels: { color: chartText, usePointStyle: true, boxWidth: 8 },
      },
      tooltip: {
        callbacks: {
          label: (context) =>
            context.dataset.yAxisID === "y1"
              ? ` ${context.dataset.label}: ${number(context.raw, 1)}%`
              : ` ${context.dataset.label}: ${number(context.raw)}`,
        },
      },
    },
    scales: {
      x: {
        grid: { display: false },
        ticks: {
          color: chartText,
          maxRotation: 0,
          autoSkip: true,
          maxTicksLimit: 9,
        },
      },
      y: {
        beginAtZero: true,
        grid: { color: "rgba(255,255,255,.07)" },
        ticks: { color: chartText, precision: 0 },
      },
      y1: {
        position: "right",
        beginAtZero: true,
        max: 100,
        grid: { display: false },
        ticks: { color: chartText, callback: (value) => value + "%" },
      },
    },
  },
});
const dailyChart = new Chart(document.getElementById("daily"), {
  type: "line",
  data: {
    labels: [],
    datasets: [
      {
        label: "Return ratio",
        data: [],
        borderColor: "#ffbd59",
        backgroundColor: "rgba(255,189,89,.14)",
        fill: true,
        tension: 0.34,
        pointRadius: 2,
        pointHoverRadius: 5,
      },
    ],
  },
  options: {
    maintainAspectRatio: false,
    interaction: { mode: "index", intersect: false },
    plugins: {
      legend: { display: false },
      tooltip: {
        callbacks: {
          label: (context) => ` Return ratio: ${number(context.raw, 1)}%`,
        },
      },
    },
    scales: {
      x: {
        grid: { display: false },
        ticks: {
          color: chartText,
          maxRotation: 0,
          autoSkip: true,
          maxTicksLimit: 10,
        },
      },
      y: {
        beginAtZero: true,
        max: 100,
        grid: { color: "rgba(255,255,255,.07)" },
        ticks: { color: chartText, callback: (value) => value + "%" },
      },
    },
  },
});
const menChart = new Chart(document.getElementById("men"), {
  type: "bar",
  data: {
    labels: [],
    datasets: [
      {
        label: "Delivered orders",
        data: [],
        backgroundColor: "rgba(50,214,160,.72)",
        borderRadius: 5,
      },
    ],
  },
  options: {
    indexAxis: "y",
    maintainAspectRatio: false,
    plugins: { legend: { display: false } },
    scales: {
      x: {
        beginAtZero: true,
        grid: { color: "rgba(255,255,255,.07)" },
        ticks: { color: chartText, precision: 0 },
      },
      y: { grid: { display: false }, ticks: { color: chartText } },
    },
  },
});
function updateDashboard() {
  const deliveryCity = document.getElementById("deliveryCityFilter").value,
    pickupCity = document.getElementById("pickupCityFilter").value,
    from = dateFrom.value,
    to = dateTo.value;
  const filtered = orders.filter(
    (order) =>
      (!deliveryCity || order.delivery_city === deliveryCity) &&
      (!pickupCity || order.pickup_city === pickupCity) &&
      (!from || dateOf(order) >= from) &&
      (!to || dateOf(order) <= to),
  );
  activeOrders = filtered;
  const total = filtered.length,
    delivered = filtered.filter(
      (order) => order.order_status === "Delivery",
    ).length,
    returned = filtered.filter(
      (order) => order.order_status === "Return",
    ).length,
    lost = filtered.filter((order) => order.order_status === "Lost").length,
    breaches = filtered.filter(
      (order) => String(order.sla_breached).toLowerCase() === "true",
    ).length,
    personnel = new Set(filtered.map((order) => order.delivery_man_id)).size;
  animateValue(document.getElementById("totalOrdersValue"), total);
  animateValue(
    document.getElementById("successValue"),
    total ? (delivered / total) * 100 : 0,
    1,
    "%",
  );
  animateValue(
    document.getElementById("returnValue"),
    total ? (returned / total) * 100 : 0,
    1,
    "%",
  );
  animateValue(document.getElementById("slaValue"), breaches);
  animateValue(document.getElementById("personnelValue"), personnel);
  document.getElementById("totalOrdersHint").textContent =
    `${number(delivered)} delivered · ${number(returned)} returned · ${number(lost)} lost`;
  document.getElementById("successHint").textContent =
    `${number(delivered)} of ${number(total)} orders`;
  document.getElementById("returnHint").textContent =
    `${number(returned)} of ${number(total)} orders`;
  document.getElementById("reportingPeriod").textContent =
    `${dateLabel(from || dates[0])} – ${dateLabel(to || dates[dates.length - 1])}`;
  document.querySelector(".period-pill").innerHTML =
    `${dateLabel(from || dates[0])} to ${dateLabel(to || dates[dates.length - 1])} <b>·</b> ${number(total)} ORDERS`;
  document.getElementById("emptyState").style.display = total
    ? "none"
    : "block";
  document.getElementById("selectionSummary").textContent =
    `${number(total)} orders · ${number(personnel)} delivery men · ${number(breaches)} SLA breaches`;
  const statuses = [
    ...new Set(orders.map((order) => order.order_status).filter(Boolean)),
  ].sort((a, b) => a.localeCompare(b));
  statusChart.data.labels = statuses;
  statusChart.data.datasets[0].data = statuses.map(
    (status) =>
      filtered.filter((order) => order.order_status === status).length,
  );
  statusChart.data.datasets[0].backgroundColor = statuses.map(
    (status, index) =>
      statusColors[status] || extraColors[index % extraColors.length],
  );
  statusChart.update();
  const cityMap = new Map();
  for (const order of filtered) {
    if (!cityMap.has(order.delivery_city))
      cityMap.set(order.delivery_city, { total: 0, delivered: 0 });
    const row = cityMap.get(order.delivery_city);
    row.total++;
    if (order.order_status === "Delivery") row.delivered++;
  }
  const cityRows = [...cityMap.entries()].sort(
    (a, b) => b[1].total - a[1].total,
  );
  cityChart.data.labels = cityRows.map(([city]) => city);
  cityChart.data.datasets[0].data = cityRows.map(([, row]) => row.total);
  cityChart.data.datasets[1].data = cityRows.map(([, row]) =>
    row.total ? (row.delivered / row.total) * 100 : 0,
  );
  cityChart.update();
  const days = new Map();
  for (const order of filtered) {
    const day = dateOf(order);
    if (!days.has(day)) days.set(day, { total: 0, returned: 0 });
    const row = days.get(day);
    row.total++;
    if (order.order_status === "Return") row.returned++;
  }
  const dayRows = [...days.entries()].sort((a, b) => a[0].localeCompare(b[0]));
  dailyChart.data.labels = dayRows.map(([day]) =>
    new Date(day + "T00:00:00").toLocaleDateString("en-GB", {
      day: "2-digit",
      month: "short",
    }),
  );
  dailyChart.data.datasets[0].data = dayRows.map(([, row]) =>
    row.total ? (row.returned / row.total) * 100 : 0,
  );
  dailyChart.update();
  const men = new Map();
  for (const order of filtered) {
    const id = String(order.delivery_man_id);
    if (!men.has(id)) men.set(id, { delivered: 0, total: 0 });
    const row = men.get(id);
    row.total++;
    if (order.order_status === "Delivery") row.delivered++;
  }
  currentTopMen = [...men.entries()]
    .map(([id, row]) => ({ id, ...row, name: byId.get(id)?.name || id }))
    .sort((a, b) => b.delivered - a.delivered || a.name.localeCompare(b.name))
    .slice(0, 10);
  menChart.data.labels = currentTopMen.map((person) => person.name);
  menChart.data.datasets[0].data = currentTopMen.map(
    (person) => person.delivered,
  );
  menChart.update();
  if (detailSelection) renderChartDetails();
}
function escapeDetail(value) {
  return String(value ?? "").replace(
    /[&<>"']/g,
    (ch) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        ch
      ],
  );
}
function selectedDetailOrders() {
  if (!detailSelection) return [];
  const { type, key } = detailSelection;
  return activeOrders
    .filter((order) =>
      type === "status"
        ? order.order_status === key
        : type === "city"
          ? order.delivery_city === key
          : type === "date"
            ? dateOf(order) === key
            : String(order.delivery_man_id) === String(key),
    )
    .sort(
      (a, b) =>
        dateOf(b).localeCompare(dateOf(a)) ||
        String(b.order_id).localeCompare(String(a.order_id)),
    );
}
function renderChartDetails() {
  if (!detailSelection) return;
  const matches = selectedDetailOrders(),
    total = matches.length,
    delivered = matches.filter(
      (order) => order.order_status === "Delivery",
    ).length,
    returned = matches.filter(
      (order) => order.order_status === "Return",
    ).length,
    lost = matches.filter((order) => order.order_status === "Lost").length,
    breaches = matches.filter(
      (order) => String(order.sla_breached).toLowerCase() === "true",
    ).length;
  let title = "",
    description = "";
  if (detailSelection.type === "status") {
    title = `Status: ${detailSelection.key}`;
    description = `Orders with this final outcome in the current filter selection.`;
  } else if (detailSelection.type === "city") {
    title = `Delivery city: ${detailSelection.key}`;
    description = "All currently filtered consignments delivered to this city.";
  } else if (detailSelection.type === "date") {
    title = `Delivery date: ${dateLabel(detailSelection.key)}`;
    description = "All currently filtered consignments delivered on this date.";
  } else {
    const person = currentTopMen.find(
        (item) => String(item.id) === String(detailSelection.key),
      ),
      record = byId.get(String(detailSelection.key));
    title = `Delivery man: ${person?.name || record?.name || detailSelection.key}`;
    description = `Delivery man ID ${detailSelection.key} · ${record?.working_area || "Working area unavailable"}.`;
  }
  document.getElementById("detailTitle").textContent = title;
  document.getElementById("detailDescription").textContent =
    `${description} ${number(total)} matching orders.`;
  document.getElementById("detailMetrics").innerHTML = [
    ["Matching orders", number(total)],
    [
      "Delivered",
      `${number(delivered)} (${number(total ? (delivered / total) * 100 : 0, 1)}%)`,
    ],
    ["Returned", number(returned)],
    ["Lost", number(lost)],
    ["SLA breaches", number(breaches)],
  ]
    .map(
      ([label, value]) =>
        `<div class="detail-metric"><span>${label}</span><strong>${value}</strong></div>`,
    )
    .join("");
  const benchmarkRows = document.getElementById("benchmarkRows"),
    benchmarkHead = document.getElementById("benchmarkHead"),
    benchmarkTitle = document.getElementById("benchmarkTitle"),
    benchmarkNote = document.getElementById("benchmarkNote");
  if (detailSelection.type === "status") {
    benchmarkTitle.textContent = "Network status mix";
    benchmarkNote.textContent =
      "See how this outcome compares with all orders in the current filtered network.";
    benchmarkHead.innerHTML =
      '<tr><th>Outcome</th><th class="numeric">Selected orders</th><th class="numeric">Network orders</th><th class="numeric">Network share</th></tr>';
    const categories = [
      ...new Set(
        activeOrders.map((order) => order.order_status).filter(Boolean),
      ),
    ].sort((a, b) => a.localeCompare(b));
    benchmarkRows.innerHTML =
      categories
        .map((category) => {
          const segmentCount = matches.filter(
              (order) => order.order_status === category,
            ).length,
            networkCount = activeOrders.filter(
              (order) => order.order_status === category,
            ).length;
          return `<tr><td>${escapeDetail(category)}${category === detailSelection.key ? " · selected" : ""}</td><td class="numeric">${number(segmentCount)}</td><td class="numeric">${number(networkCount)}</td><td class="numeric">${number(activeOrders.length ? (networkCount / activeOrders.length) * 100 : 0, 1)}%</td></tr>`;
        })
        .join("") ||
      '<tr><td colspan="4">No outcomes in this selection.</td></tr>';
  } else {
    benchmarkTitle.textContent = "Selected segment vs network";
    benchmarkNote.textContent =
      "Network baseline is calculated across all orders matching the current filters.";
    benchmarkHead.innerHTML =
      '<tr><th>Rate</th><th class="numeric">Selected segment</th><th class="numeric">Network baseline</th><th class="numeric">Difference</th></tr>';
    const rateStats = (rows) => {
        const count = rows.length;
        return {
          success: count
            ? (rows.filter((order) => order.order_status === "Delivery")
                .length /
                count) *
              100
            : 0,
          returns: count
            ? (rows.filter((order) => order.order_status === "Return").length /
                count) *
              100
            : 0,
          sla: count
            ? (rows.filter(
                (order) => String(order.sla_breached).toLowerCase() === "true",
              ).length /
                count) *
              100
            : 0,
        };
      },
      segmentRates = rateStats(matches),
      networkRates = rateStats(activeOrders),
      metrics = [
        ["Delivery success", segmentRates.success, networkRates.success, 1],
        ["Return rate", segmentRates.returns, networkRates.returns, -1],
        ["SLA breach rate", segmentRates.sla, networkRates.sla, -1],
      ];
    benchmarkRows.innerHTML = metrics
      .map(([label, value, baseline, direction]) => {
        const delta = value - baseline,
          cls =
            Math.abs(delta) < 0.05
              ? "delta-neutral"
              : delta * direction > 0
                ? "delta-good"
                : "delta-bad",
          sign = delta > 0 ? "+" : "";
        return `<tr><td>${label}</td><td class="numeric">${number(value, 1)}%</td><td class="numeric">${number(baseline, 1)}%</td><td class="numeric ${cls}">${sign}${number(delta, 1)} pp</td></tr>`;
      })
      .join("");
  }
  const pages = Math.max(1, Math.ceil(total / detailPageSize));
  detailPage = Math.min(detailPage, pages - 1);
  const start = detailPage * detailPageSize,
    shown = matches.slice(start, start + detailPageSize);
  document.getElementById("detailRows").innerHTML = shown.length
    ? shown
        .map((order) => {
          const person = byId.get(String(order.delivery_man_id)),
            breached = String(order.sla_breached).toLowerCase() === "true";
          return `<tr><td>${escapeDetail(order.order_id)}</td><td>${escapeDetail(order.order_status)}</td><td>${escapeDetail(order.pickup_city)}</td><td>${escapeDetail(order.delivery_city)}</td><td title="ID ${escapeDetail(order.delivery_man_id)}">${escapeDetail(person?.name || order.delivery_man_id)}</td><td>${dateLabel(dateOf(order))}</td><td title="${breached ? `Exceeded ${order.sla_hours} hour SLA` : `Within ${order.sla_hours} hour SLA`}">${breached ? "Breach" : "On time"}</td></tr>`;
        })
        .join("")
    : '<tr><td colspan="7">No matching orders under the current filters.</td></tr>';
  document.getElementById("detailPageSummary").textContent = total
    ? `Showing ${start + 1}–${Math.min(start + detailPageSize, total)} of ${number(total)} matching orders`
    : "No matching orders";
  document.getElementById("detailPrevious").disabled = detailPage === 0;
  document.getElementById("detailNext").disabled = detailPage >= pages - 1;
}
function openChartDetails(type, key) {
  detailSelection = { type, key };
  detailPage = 0;
  document.getElementById("chartDetails").hidden = false;
  renderChartDetails();
  document
    .getElementById("chartDetails")
    .scrollIntoView({
      behavior: matchMedia("(prefers-reduced-motion: reduce)").matches
        ? "auto"
        : "smooth",
      block: "start",
    });
}
function wireChartClick(chart, type) {
  chart.canvas.addEventListener("click", (event) => {
    const hits = chart.getElementsAtEventForMode(
      event,
      "nearest",
      { intersect: true },
      true,
    );
    if (!hits.length) return;
    const index = hits[0].index;
    let key;
    if (type === "status") key = chart.data.labels[index];
    else if (type === "city") key = chart.data.labels[index];
    else if (type === "date")
      key = [...new Set(activeOrders.map(dateOf))].sort()[index];
    else key = currentTopMen[index]?.id;
    if (key !== undefined) openChartDetails(type, key);
  });
}
wireChartClick(statusChart, "status");
wireChartClick(cityChart, "city");
wireChartClick(dailyChart, "date");
wireChartClick(menChart, "men");
document.getElementById("closeDetails").addEventListener("click", () => {
  detailSelection = null;
  document.getElementById("chartDetails").hidden = true;
});
document.getElementById("detailPrevious").addEventListener("click", () => {
  if (detailPage > 0) {
    detailPage--;
    renderChartDetails();
  }
});
document.getElementById("detailNext").addEventListener("click", () => {
  detailPage++;
  renderChartDetails();
});
["deliveryCityFilter", "pickupCityFilter", "dateFrom", "dateTo"].forEach((id) =>
  document.getElementById(id).addEventListener("input", updateDashboard),
);
document.getElementById("resetFilters").addEventListener("click", () => {
  document.getElementById("deliveryCityFilter").value = "";
  document.getElementById("pickupCityFilter").value = "";
  dateFrom.value = dates[0];
  dateTo.value = dates[dates.length - 1];
  updateDashboard();
});
function parseCsv(text) {
  const rows = [];
  let row = [],
    cell = "",
    quoted = false;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (quoted) {
      if (ch === '"' && text[i + 1] === '"') {
        cell += '"';
        i++;
      } else if (ch === '"') quoted = false;
      else cell += ch;
    } else if (ch === '"') quoted = true;
    else if (ch === ",") {
      row.push(cell);
      cell = "";
    } else if (ch === "\n" || ch === "\r") {
      if (ch === "\r" && text[i + 1] === "\n") i++;
      row.push(cell);
      if (row.some((value) => value.trim())) rows.push(row);
      row = [];
      cell = "";
    } else cell += ch;
  }
  if (cell.length || row.length) {
    row.push(cell);
    if (row.some((value) => value.trim())) rows.push(row);
  }
  if (!rows.length) return [];
  const headers = rows
    .shift()
    .map((value) => value.trim().replace(/^\uFEFF/, ""));
  return rows.map((values) =>
    Object.fromEntries(
      headers.map((header, index) => [header, (values[index] || "").trim()]),
    ),
  );
}
document
  .getElementById("datasetFiles")
  .addEventListener("change", async (event) => {
    const message = document.getElementById("sourceMessage"),
      files = [...event.target.files];
    if (!files.length) return;
    try {
      let updatedOrders = null,
        updatedMen = null;
      for (const file of files) {
        const rows = parseCsv(await file.text());
        if (
          rows.length &&
          [
            "order_id",
            "order_status",
            "delivery_man_id",
            "pickup_city",
            "delivery_city",
            "order_delivery_date",
            "sla_breached",
          ].every((key) => key in rows[0])
        )
          updatedOrders = rows;
        else if (
          rows.length &&
          rows.some(
            (row) =>
              (row.delivery_man_id || row.id) && row.name && row.working_area,
          )
        )
          updatedMen = rows.map((row) => ({
            delivery_man_id: row.delivery_man_id || row.id,
            name: row.name,
            working_area: row.working_area || "",
          }));
      }
      if (!updatedOrders)
        throw new Error(
          "Select an orders CSV with order ID, status, route, delivery date, and SLA fields.",
        );
      if (
        !updatedOrders.every(
          (order) =>
            order.order_id && order.order_status && order.order_delivery_date,
        )
      )
        throw new Error("The orders CSV has incomplete required values.");
      orders = updatedOrders;
      if (updatedMen?.length) deliveryMen = updatedMen;
      byId = new Map(
        deliveryMen.map((person) => [String(person.delivery_man_id), person]),
      );
      document.getElementById("deliveryCityFilter").value = "";
      document.getElementById("pickupCityFilter").value = "";
      refreshFilterOptions();
      updateDashboard();
      message.textContent = `Loaded ${number(orders.length)} orders${updatedMen?.length ? ` and ${number(updatedMen.length)} delivery men` : ""}. All dashboard views recalculated.`;
    } catch (error) {
      message.textContent = error.message || "Could not load this CSV file.";
    } finally {
      event.target.value = "";
    }
  });
updateDashboard();
