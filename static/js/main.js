document.addEventListener("DOMContentLoaded", () => {
  const toggle = document.querySelector(".menu-toggle");
  const nav = document.querySelector(".main-nav");
  if (toggle && nav) {
    toggle.addEventListener("click", () => {
      const isOpen = nav.classList.toggle("nav-open");
      toggle.setAttribute("aria-expanded", String(isOpen));
    });
  }

  document.querySelectorAll(".flash-close").forEach((button) => {
    button.addEventListener("click", () => button.closest(".flash")?.remove());
  });

  document.querySelectorAll("[data-confirm]").forEach((button) => {
    button.addEventListener("click", (event) => {
      if (!window.confirm(button.dataset.confirm || "Are you sure?")) event.preventDefault();
    });
  });

  const statusData = document.getElementById("status-data");
  const canvas = document.getElementById("statusChart");
  if (statusData && canvas && window.Chart) {
    let counts = {};
    try { counts = JSON.parse(statusData.textContent || "{}"); } catch (_) {}
    const labels = Object.keys(counts);
    const values = Object.values(counts);
    new Chart(canvas, {
      type: "doughnut",
      data: {
        labels,
        datasets: [{ data: values, backgroundColor: ["#f3a65a", "#4d8d78", "#8bb8a8", "#6c86bd", "#5d9c68", "#d66a62"], borderWidth: 0, hoverOffset: 6 }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        cutout: "68%",
        plugins: {
          legend: { position: "bottom", labels: { usePointStyle: true, boxWidth: 8, padding: 16, font: { family: "DM Sans" } } }
        }
      }
    });
  }
});
