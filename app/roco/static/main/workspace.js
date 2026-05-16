async function clearWorkSpace() {

    fetch(`${window.origin}/main/clear-workspace`, {
        method: "POST",
        credentials: "include"
    })
        .then(response => response.json())
        .then(data => {
            if (data.ok && data.redirect) {
                window.location.href = data.redirect;
            } else {
                throw new Error("Exception occurred when clearing the user's workspace.");
            }
        })
        .catch(ex => {
            console.log(`Clearing of the workspace was unsuccessful. For more details please see log: ${ex}`);
        })

}


window.addEventListener("load", () => {
    let clearWorkspaceButton = document.getElementById("clear-workspace-button");

    if (clearWorkspaceButton) {
        // If workspace is empty there is no point to add event listener.
        clearWorkspaceButton.addEventListener('click', clearWorkSpace);
    }
});