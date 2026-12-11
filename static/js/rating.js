// Sends a star rating with fetch and updates the page without reloading it
const form = document.querySelector("[data-rating-form]");

if (form) {
  const stars = form.querySelectorAll(".star");
  const average = document.querySelector("[data-rating-average]");
  const count = document.querySelector("[data-rating-count]");
  const message = form.querySelector("[data-rating-message]");

  form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const data = new FormData(form, event.submitter);

    try {
      const response = await fetch(form.action, {
        method: "POST",
        body: data,
        headers: { Accept: "application/json" },
      });
      const result = await response.json();

      if (!response.ok) {
        message.textContent = result.error;
        return;
      }

      average.textContent = result.average;
      count.textContent = result.count;
      stars.forEach((star) => {
        const value = Number(star.value);
        star.classList.toggle("filled", value <= result.your_rating);
        star.setAttribute("aria-pressed", value === result.your_rating ? "true" : "false");
      });
      message.textContent = "Thanks, your rating was saved.";
    } catch (error) {
      message.textContent = "Could not save your rating. Please try again.";
    }
  });
}