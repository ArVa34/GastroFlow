// The dark mode button: switches the theme and remembers the choice in this browser
const themeToggle = document.querySelector("[data-theme-toggle]");

if (themeToggle) {
  const root = document.documentElement;

  // The button says what it will switch TO
  function updateButton() {
    const isDark = root.getAttribute("data-bs-theme") === "dark";
    themeToggle.textContent = isDark ? "Light mode" : "Dark mode";
  }

  themeToggle.addEventListener("click", () => {
    const next = root.getAttribute("data-bs-theme") === "dark" ? "light" : "dark";
    root.setAttribute("data-bs-theme", next);
    try {
      localStorage.setItem("gf-theme", next);
    } catch (error) {
      // Storage blocked: the theme still changes for this page
    }
    updateButton();
  });

  updateButton();
}