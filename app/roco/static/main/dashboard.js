async function createNewRelease() {

    let inputField = document.getElementById("releaseTagInput");

    fetch(`${window.origin}/main/create-release`, {
        method: "POST",
        credentials: "include",
        body: JSON.stringify({"release_tag": inputField.value})
    })
        .then(response => response.json())
        .then(data => {
            if (data.ok && data.redirect) {
                window.location.href = data.redirect;
            } else {
                throw Error("Failed to create new release.");
            }
        })
        .catch(ex => {
            console.log(`Failed to create a new release. For more details please see exception: ${ex}`
            );
        })
}

window.addEventListener("load", () => {
    let submitBtn = document.getElementById("submit-btn");

    submitBtn.addEventListener('click', createNewRelease);
});