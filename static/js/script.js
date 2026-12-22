
// Welcome splash screen
window.addEventListener("load", () => {
    const splash = document.getElementById("splash");

    if (sessionStorage.getItem("sofVisited")) {
        splash?.classList.add("hide");
        return;
    }

    setTimeout(() => {
        splash?.classList.add("hide");
        sessionStorage.setItem("sofVisited", "yes");
    }, 1800);
});

// Scroll reveal animations
const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            entry.target.classList.add("active");
            observer.unobserve(entry.target);
        }
    });
}, { threshold: 0.12 });

document.querySelectorAll(".reveal").forEach(el => {
    observer.observe(el);
});
