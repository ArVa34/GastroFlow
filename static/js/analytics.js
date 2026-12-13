// Reads the filters, fetches the JSON from the server and draws the four charts
const form = document.querySelector("[data-analytics-form]");

if (form) {
  const message = document.querySelector("[data-analytics-message]");
  const charts = {};
  const NAVY = "#0A2342";
  const CORAL = "#FF6F61";
  const PALETTE = [NAVY, CORAL, "#2E86AB", "#F2A541", "#5C946E", "#8E7DBE"];
  
  Chart.defaults.color = getComputedStyle(document.body).color;

  // Creates a chart the first time; afterwards only swaps its data
  function drawChart(key, type, data, label) {
    if (charts[key]) {
      charts[key].data.labels = data.labels;
      charts[key].data.datasets[0].data = data.values;
      charts[key].update();
      return;
    }
    const canvas = document.querySelector(`[data-chart="${key}"]`);
    charts[key] = new Chart(canvas, {
      type: type,
      data: {
        labels: data.labels,
        datasets: [{
          label: label,
          data: data.values,
          backgroundColor: type === "doughnut" ? PALETTE : type === "line" ? CORAL : NAVY,
          borderColor: type === "line" ? CORAL : NAVY,
          tension: 0.3,
        }],
      },
      options: {
        maintainAspectRatio: false,
        plugins: { legend: { display: type === "doughnut" } },
      },
    });
  }

  async function loadData() {
    // The form's fields become ?start=...&end=...&category=...
    const params = new URLSearchParams(new FormData(form));
    try {
      const response = await fetch(`${form.dataset.url}?${params}`, {
        headers: { Accept: "application/json" },
      });
      const result = await response.json();

      if (!response.ok) {
        message.textContent = result.error;
        return;
      }
      message.textContent = "";

      // textContent writes plain text, never HTML
      document.querySelector('[data-kpi="revenue"]').textContent = result.kpis.revenue;
      document.querySelector('[data-kpi="orders"]').textContent = result.kpis.orders;
      document.querySelector('[data-kpi="average_order"]').textContent = result.kpis.average_order;

      drawChart("revenue_by_day", "line", result.revenue_by_day, "Revenue (€)");
      drawChart("best_sellers", "bar", result.best_sellers, "Units sold");
      drawChart("top_rated", "bar", result.top_rated, "Average stars");
      drawChart("views_by_category", "doughnut", result.views_by_category, "Views");
    } catch (error) {
      message.textContent = "Could not load the analytics. Please try again.";
    }
  }

  // Apply redraws the charts without reloading the page
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    loadData();
  });

  // Draw the default 30 days when the page opens
  loadData();
}