document.addEventListener("DOMContentLoaded", () => {
  const revealTargets = document.querySelectorAll(
    ".card-metric, .table-responsive, .alert, .row.g-3 > [class*='col-']"
  );

  revealTargets.forEach((target, index) => {
    target.classList.add("reveal-on-scroll");
    target.style.transitionDelay = `${Math.min(index * 45, 220)}ms`;
  });

  if (!("IntersectionObserver" in window)) {
    revealTargets.forEach((target) => target.classList.add("is-visible"));
    return;
  }

  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          observer.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.12 }
  );

  revealTargets.forEach((target) => observer.observe(target));

  document.querySelectorAll("[data-lot-search]").forEach((input) => {
    const grid = document.querySelector(input.dataset.lotSearch);
    if (!grid) {
      return;
    }

    const cards = grid.querySelectorAll(".lot-card");
    input.addEventListener("input", () => {
      const query = input.value.trim().toLowerCase();
      cards.forEach((card) => {
        const text = (card.dataset.searchText || "").toLowerCase();
        card.classList.toggle("is-filtered", query.length > 0 && !text.includes(query));
      });
    });
  });
});
