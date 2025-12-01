// Load saved theme
if (localStorage.getItem("theme") === "dark") {
    document.body.classList.add("dark");
}

// Toggle theme
function toggleTheme() {
    document.body.classList.toggle("dark");

    if (document.body.classList.contains("dark")) {
        localStorage.setItem("theme", "dark");
        document.querySelector(".theme-toggle").innerHTML = "🔆";
    } else {
        localStorage.setItem("theme", "light");
        document.querySelector(".theme-toggle").innerHTML = "🌙";
    }
}

// Set correct icon on page load
window.onload = () => {
    if (document.body.classList.contains("dark")) {
        document.querySelector(".theme-toggle").innerHTML = "🔆";
    } else {
        document.querySelector(".theme-toggle").innerHTML = "🌙";
    }
};
