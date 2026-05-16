window.addEventListener("load", () => {


    let options = document.getElementById("options-div");
    let addBtn = document.getElementById("add-file-btn");
    let inputs = Array.from(options.getElementsByTagName("input"));
    let fileList = document.getElementById("file-list");

    async function getValues() {

        const keys = await fetch("/static/robot_arguments.json")
            .then(response => response.json())
            .then(data => {
                return Object.keys(data);
            })
            .catch(ex => {
                console.log("Fetching the configuration options FAILED. Please see:");
                console.log(ex);
            });

        let val = [];

        /* Get values of the input associated to the certain key. */
        keys.forEach(key => {
            let curr_inp = inputs.filter(inp => inp.id === key)[0];

            if (curr_inp.type === 'checkbox') {
                val.push({
                    key: key,
                    value: curr_inp.checked
                });

            } else if (curr_inp.type === 'text') {
                val.push({
                    key: key,
                    value: curr_inp.value
                });
            } else {
                console.log("ERROR")
                console.log("Unrecognized input type.")
            }
        });
        return val;
    }

    let configure_run_btn = document.getElementById("configure-run-btn");
    let run_btn = document.getElementById("run-btn")

    let values;

    configure_run_btn.addEventListener('click', () => {
        values = getValues();

        document.getElementById("uploaded-robot-files").removeAttribute("disabled");

        if (inputs.some(isDisabled)) {
            enable_fields(inputs);
            run_btn.setAttribute('disabled', '');
        } else {
            disable_fields(inputs);
            run_btn.removeAttribute('disabled');
        }
    });

    function disable_fields(inpts) {

        document.getElementById("uploaded-robot-files").setAttribute("disabled", "");
        document.getElementById("release-picker").setAttribute("disabled", "");
        document.getElementById("mode-picker").setAttribute("disabled", "");
        document.getElementById("environment-picker").setAttribute("disabled", "");

        inpts.forEach(inp => {
            if (inp.type === 'checkbox') {
                inp.setAttribute('disabled', '');
            } else if (inp.type === 'text') {
                inp.setAttribute('readonly', '');
            }
        })
    }

    const isDisabled = (element) => element.getAttribute('disabled') !== null
        || element.getAttribute('readonly') !== null;


    function enable_fields(inpt) {
        document.getElementById("release-picker").removeAttribute("disabled");
        document.getElementById("environment-picker").removeAttribute("disabled");
        document.getElementById("mode-picker").removeAttribute("disabled");
        inpt.forEach(inp => {
            if (inp.type === 'checkbox') {
                inp.removeAttribute('disabled');
            } else if (inp.type === 'text') {
                inp.removeAttribute('readonly');
            }
        })
    }

    function clear_fields(inpts, wrappers) {
        inpts.forEach(inp => {
            if (inp.type === 'checkbox') {
                inp.checked = false;
            } else if (inp.type === 'text') {
                inp.value = '';
            }
        });

        wrappers.forEach(item => item.remove());
    }

    function getSelectedRelease() {
        return {"release": document.getElementById("release-picker").value};
    }

    function getSelectedFile() {
        return {"file": document.getElementById("uploaded-robot-files").value};
    }

    function getSelectedExecutionMode() {
        return {"mode": document.getElementById("mode-picker").value};
    }

    function getSelectedEnvironment() {
        return {"env": document.getElementById("environment-picker").value};
    }

    run_btn.addEventListener('click', () => {
        values.then(value => {
            value.push(getSelectedFile());
            value.push(getSelectedRelease());
            value.push(getSelectedEnvironment());
            value.push(getSelectedExecutionMode());
            fetch(`${window.origin}/tests/execution-lab/configuration_endpoint`, {
                method: 'POST',
                body: JSON.stringify(value)
            }).then(data => data.json())
                .then(data => {
                    if (data.ok) {
                        console.log("Robot configured successfully.");
                    }
                    if (data.redirect) {
                        window.location.href = data.redirect + `?job_id=${data.job_id}`;
                    }
                })
                .catch(ex => {
                    console.log("Robot configuration FAILED.");
                    console.log(ex);
                });
            run_btn.setAttribute('disabled', '');
            clear_fields(inputs,
                Array.from(document.getElementsByClassName('file-select-wrapper')));
        });
    });

})