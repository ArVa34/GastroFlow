// Runs in <head> before the page is drawn, so dark-mode users never see a white flash
(function () {
  let theme = null;
  try {
    // The choice the user made last time, saved in this browser
    theme = localStorage.getItem("gf-theme");
  } catch (error) {
    // Some browsers block storage (private mode); the site still works
  }
  if (theme !== "dark" && theme !== "light") {
    // No saved choice: follow the computer's own light/dark setting
    theme = window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }
  document.documentElement.setAttribute("data-bs-theme", theme);
})();