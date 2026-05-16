window.addEventListener("load", () => {

    let uri = new URL(window.location.href);
    let job_id = uri.searchParams.get("job_id");
    window.history.pushState({}, document.title, "/tests/execution-lab/execution-results");


    if (job_id) {

        const source = new EventSource(`/tests/execution-lab/progress/${job_id}`);

        source.onmessage = function (event) {
            const task = JSON.parse(event.data);

            if (task['status'] === "finished") {

                source.close();
                document.getElementById('loader').style.display = "none";

                fetch(`${window.origin}/tests/display-results`, {
                    method: 'POST',
                    body: event.data
                }).then(response => response.json())
                    .then(data => {
                        if (data.ok) {
                            let tableBody = document.getElementById('table-body');

                            let tr = document.createElement("tr");

                            for (let info of data.execution) {
                                let td = document.createElement("td");
                                td.innerText = info;
                                tr.appendChild(td);
                            }

                            let td = document.createElement("td");
                            for (let file of data.outputs) {
                                let fileLink = document.createElement("a");
                                fileLink.href = `${window.origin}/output/${file}`;
                                fileLink.innerHTML = file;
                                fileLink.target = "_blank";
                                td.appendChild(fileLink);
                                td.appendChild(document.createElement("br"));
                            }
                            tr.appendChild(td);
                            tableBody.appendChild(tr);
                            document.getElementById("table").style.removeProperty("display");

                        }
                    })
                    .catch(error => {
                        console.log(`An error occurred during the results post-processing. For more details see: ${error}`);
                    });
            }
        }
    } else {
        window.location.href = `${window.origin}/main/execution-history`;
    }

})
