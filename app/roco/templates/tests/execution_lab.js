let selDiv = "";
let formData = new FormData();
let validationStates = {};
let filesSelected = document.getElementById('rf-files');
let uploadButton = document.getElementById("file-form-submit");
let fileEnum = document.getElementById("file-enum");
let form = document.getElementById("drag-box");
uploadButton.onclick = function (event) {

    /* Prevents browser to submit the form,
 AJAX will be used instead */
    event.preventDefault();

    uploadButton.innerHTML = "Uploading...";

    fetch(`${window.origin}/tests/execution-lab`, {
        method: "POST",
        credentials: "include",
        body: formData
    })
        .then((response) => response.json())
        .then((data) => {
            if (data.ok) {
                uploadButton.innerHTML = 'Upload';
                if (data.redirect) {
                    console.log(data.job_id)
                    window.location.href = data.redirect;
                }
            } else {
                console.log("Error on file submit");
                throw "FILE LOADING FAILED";
            }
        })
        .catch(ex => {
            console.log(ex);
        })

}

let uploadingAllowed = false;
document.addEventListener("DOMContentLoaded", init, false);

function init() {
    if (isAdvancedUpload()) {
        let droppedFiles = false;
        form.addEventListener('drag', drag_init);
        form.addEventListener('dragstart', drag_init);
        form.addEventListener('dragend', drag_init);
        form.addEventListener('dragover', drag_init);
        form.addEventListener('dragenter', drag_init);
        form.addEventListener('dragleave', drag_init);
        form.addEventListener('drop', drag_init);
        form.addEventListener('drop', function (e) {
            droppedFiles = e.target.files || (e.dataTransfer && e.dataTransfer.files);
            create_file_table(droppedFiles);
        });
    }
    filesSelected.addEventListener('change', listUpFiles, false);
    selDiv = document.querySelector("#file-enum");
    allowSubmission();
}

function drag_init(e) {
    e.preventDefault();
    e.stopPropagation();
}

function listUpFiles() {
    create_file_table(filesSelected.files);
}

function create_file_table(file_list) {
    document.getElementById("uploads").style.removeProperty('display');
    for (let i = 0; i < file_list.length; i++) {
        let file_name = file_list.item(i).name;
        formData.append(file_name, file_list[i]);
        let file_size = file_list.item(i).size;
        selDiv.innerHTML += "<tr>"
            + "<td>" + determineState(file_name, "../static/pictures/check.svg", "../static/pictures/cancel.svg") + "</td>"
            + "<td>" + file_name + "</td>"
            + "<td>" + calculateFileSize(file_size) + "</td>"
            + "<td>" + "<input type='image' src='{{ url_for('static', filename='pictures/delete.svg') }}' style='width:12px; height:12px' onclick='deleteFile(this)'>" + "</td>"
            + "</tr>";
    }
}

function deleteFile(node) {
    let parentRow = node.parentNode.parentNode;
    let siblingsAndSelf = parentRow.childNodes;
    formData.delete(siblingsAndSelf[1].textContent);
    delete validationStates[siblingsAndSelf[1].textContent];
    let theadElm = parentRow.parentNode;
    theadElm.removeChild(parentRow);
    allowSubmission();

    if (Array.from(formData.entries()).length === 0) {
        document.getElementById('uploads').style.setProperty("display", "none");
    }
}

function allowSubmission() {
    uploadButton.disabled = getUploadState(validationStates);
}

function resetForm() {
    clear_listed_data();
    selDiv.innerHTML = "";
    validationStates = {};
    uploadButton.innerHTML = "Submit";
}

function clear_listed_data() {
    formData = new FormData();
    document.getElementById("uploads").style.setProperty("display", "none");
}

function calculateFileSize(file_size) {
    const k = 1024
    const units = ['B', 'KiB', 'MiB', 'GiB']
    const i = Math.floor(Math.log2(file_size) / Math.log2(k))
    return parseFloat((file_size / Math.pow(k, i)).toFixed(2)) + ' ' + units[i]
}

function determineState(filename, pass_picture_path, fail_picture_path) {
    const allowed_extensions = ['py', 'txt', 'robot', 'json', 'jsonl', 'xml', 'csv', 'xslx', 'tab', 'yaml', 'md', 'rst', 'zip']
    let extension = filename.split('.').pop()
    if (allowed_extensions.includes(extension)) {
        validationStates[filename] = true
        allowSubmission();
        return "<img src=\"" + pass_picture_path + "\" " + "width=12 height=12 alt='check'>"
    }
    validationStates[filename] = false
    allowSubmission()
    return "<img src=\"" + fail_picture_path + "\" " + "width=12 height=12>"
}

function getUploadState(validationStates) {
    for (let key in validationStates) {
        if (validationStates[key] === false) {
            return true;
        }
    }
    return Object.keys(validationStates).length === 0;
}

function isAdvancedUpload() {
    const div = document.createElement("div");
    return (('draggable' in div) || ('ondragstart' in div && 'ondrop' in div)) && 'FormData' in window && 'FileReader' in window;
}
