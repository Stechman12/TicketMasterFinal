(function () {
    const root = document.documentElement;
    const toggle = document.getElementById("dark-switch");

    function applyTheme(theme) {
        root.setAttribute("data-bs-theme", theme);
        toggle.checked = theme === "dark";
        try {
            localStorage.setItem("theme", theme);
        } catch (e) {
        }
    }

    applyTheme(root.getAttribute("data-bs-theme") === "dark" ? "dark" : "light");

    toggle.addEventListener("change", function () {
        applyTheme(toggle.checked ? "dark" : "light");
    });
})();
