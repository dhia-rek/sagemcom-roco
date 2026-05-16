let submit_btn = document.getElementById("submit");
let avatar_in = document.getElementById("new_avatar");
let load_btn = document.getElementById("load_btn");

avatar_in.addEventListener("input", () => {
    load_btn.style.setProperty("display", "none");
    submit_btn.style.removeProperty("display");
});

submit_btn.addEventListener('click', () => {
    submit_btn.style.setProperty("display", "none");
    load_btn.style.removeProperty("display");
});
