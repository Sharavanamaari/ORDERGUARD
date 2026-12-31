
document.addEventListener("DOMContentLoaded", () => {

    // Smooth scrolling navigation
    document.querySelectorAll('a[href^="#"]').forEach(link => {
        link.addEventListener("click", event => {
            const target = document.querySelector(link.getAttribute("href"));

            if (target) {
                event.preventDefault();
                target.scrollIntoView({ behavior: "smooth" });
            }
        });
    });

    // Scroll reveal animation
    const elements = document.querySelectorAll(
        ".stat-card, .info-card, .workflow-step, .dashboard-card, .insight-card, .tech-card, .team-card"
    );

    elements.forEach(element => element.classList.add("reveal"));

    const observer = new IntersectionObserver(entries => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add("visible");
                observer.unobserve(entry.target);
            }
        });
    }, { threshold: 0.12 });

    elements.forEach(element => observer.observe(element));

    // Footer year
    const footer = document.querySelector("footer small");

    if (footer) {
        footer.textContent =
            `© ${new Date().getFullYear()} ORDERGUARD | Team Project`;
    }
});
