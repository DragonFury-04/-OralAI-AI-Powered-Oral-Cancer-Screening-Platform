
// =====================================
// MOBILE NAVIGATION
// =====================================

const menuToggle = document.getElementById("menuToggle");
const navLinks = document.getElementById("navLinks");

if (menuToggle && navLinks) {

    menuToggle.addEventListener("click", function () {

        const isOpen = navLinks.classList.toggle("open");

        menuToggle.setAttribute("aria-expanded", String(isOpen));

        menuToggle.textContent = isOpen ? "✕" : "☰";

    });

    // Close mobile menu after selecting a link
    navLinks.querySelectorAll("a").forEach(function (link) {

        link.addEventListener("click", function () {

            navLinks.classList.remove("open");

            menuToggle.setAttribute("aria-expanded", "false");

            menuToggle.textContent = "☰";

        });

    });

}


// =====================================
// DARK / LIGHT MODE
// =====================================

const themeToggle = document.getElementById("themeToggle");

if (themeToggle) {

    // Load saved theme preference
    const savedTheme = localStorage.getItem("oralai-theme");

    if (savedTheme === "dark") {
        document.body.classList.add("dark-mode");
        themeToggle.textContent = "☾";
    }

    themeToggle.addEventListener("click", function () {

        document.body.classList.toggle("dark-mode");

        const isDark =
            document.body.classList.contains("dark-mode");

        themeToggle.textContent = isDark ? "☾" : "☼";

        localStorage.setItem(
            "oralai-theme",
            isDark ? "dark" : "light"
        );

    });

}
