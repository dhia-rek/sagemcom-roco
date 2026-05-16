const inputs = document.querySelectorAll(".input");


function addcl() {
    let parent = this.parentNode.parentNode;
    parent.classList.add("focus");
}

function remcl() {
    let parent = this.parentNode.parentNode;
    if (this.value === "") {
        parent.classList.remove("focus");
    }
}


inputs.forEach(input => {
    input.addEventListener("focus", addcl);
    input.addEventListener("blur", remcl);
});

function check(input) {
    if (input.value !== document.getElementById('password').value) {
        input.setCustomValidity('Password must be identical.');
    } else {
        // input is valid -- reset the error message
        input.setCustomValidity('');
    }
}