document.addEventListener("DOMContentLoaded", () => {

    const btn = document.getElementById("darkModeBtn");

    btn.addEventListener("click", () => {

        document.body.classList.toggle("dark-mode");

        if(document.body.classList.contains("dark-mode")){
            btn.innerHTML = "☀ Light Mode";
        }
        else{
            btn.innerHTML = "🌙 Dark Mode";
        }

    });

});