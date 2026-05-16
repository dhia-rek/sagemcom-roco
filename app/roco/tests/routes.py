##################################################
## Module representing routes for the tests blueprint
##################################################



import datetime
import json
import os
from pathlib import Path

from flask import (render_template, url_for, redirect, request, Blueprint, current_app, jsonify, send_file,
                   Response)
from flask_login import login_required, current_user
from rq.job import Job

from ..decorators import admin_required

from . import test_logger
from .utils import (clear_dest_directory, create_output_archive,
                    list_uploaded_files, user_workspace_is_empty, normalize_name)
from .. import r, q
from ..model.models import ExecutionStatus, ExecutionMode, Environment, Execution
from ..model.queries import Queries
from ..robot_executor.consumer_processor import Processor as CProcessor
from ..robot_executor.executor import Executor
from ..robot_executor.landing_processor import Processor as LProcessor
from ..users.utils import get_profile_image

tests = Blueprint('tests', __name__)
# TODO: Load these extension from outer configuration
ALLOWED_FILE_EXTENSION = ['.py', '.txt', '.robot', '.json', '.jsonl', '.xml', '.csv', '.xslx', '.tab', '.yaml', '.zip',
                          '.rst', '.rest']
lp = LProcessor()
cp = CProcessor()


@tests.route("/tests/execution-lab", methods=['POST', 'GET'])
@login_required
@admin_required
def execution_lab():
    """
    This function represents the endpoint/view for the Execution Lab page which
    allows user to upload their test scripts.
    """
    if request.method == 'POST':
        if request.files:
            for file in request.files:
                if Path(file).suffix not in ALLOWED_FILE_EXTENSION:
                    return jsonify(
                        {"body": "Files was not send", "ok": False, "redirect": url_for('tests.execution_lab')})

                clear_dest_directory(Path(current_app.config['LANDING_DIRECTORY']).joinpath(
                    f"{current_user.id}_{current_user.username}"))

                q.enqueue(clear_dest_directory,
                          Path(current_app.config['CONSUMER_DIRECTORY']).joinpath(
                              f"{current_user.id}_{current_user.username}"))
                q.enqueue(clear_dest_directory,
                          Path(current_app.config['OUTPUT_DIRECTORY']).joinpath(
                              f"{current_user.id}_{current_user.username}"))
                request.files[file].save(os.path.join(current_app.config["LANDING_DIRECTORY"],
                                                      f"{current_user.id}_{current_user.username}", file))
                test_logger.info(f"File: {file} has been successfully uploaded to the server. ")
                lp.process_raw_data(current_user.id, current_user.username)

            return jsonify({"body": "Files was send", "ok": True, "redirect": url_for('tests.execution_configuration')})
        return jsonify({"body": "Files was not send", "ok": False, "redirect": url_for('tests.execution_lab')})
    else:
        return render_template('tests/execution_lab.html',
                               title='Execution Lab',
                               profile_image=get_profile_image(),
                               workspace_is_empty=user_workspace_is_empty(current_user.id, current_user.username))


@tests.route("/tests/execution-configuration", methods=['POST', 'GET'])
@login_required
@admin_required
def execution_configuration():
    """
    This function represents the view/endpoint of the Configuration Panel dedicated for the execution configuration.
    """
    queries = Queries()
    res = Path(current_app.config.get("RESOURCE_DIRECTORY")).joinpath("robot_executor", "robot_arguments.json")

    # TODO: Move to the utils.py as a service
    with open(res, 'rt') as f:
        data = json.load(f)

    return render_template('tests/configuration_panel.html',
                           title='Execution Lab',
                           profile_image=get_profile_image(), data=data,callback=normalize_name,
                           releases=queries.get_all_releases_associated_with_user(current_user.id),
                           files=cp.list_executable_test_scripts(current_user.id, current_user.username),
                           #files=list_uploaded_files(current_user.id, current_user.username),
                           environments=[name for name in Environment],
                           modes=[name for name in ExecutionMode])


@tests.route("/tests/execution-lab/configuration_endpoint", methods=['POST', 'GET'])
@login_required
@admin_required
def configure_robot():
    """
    This function serves as an endpoint for configuring and running the robot test script execution.
    """
    data = json.loads(request.data)
    file = [f for f in data if "file" in f.keys()][0]
    release = [rel for rel in data if "release" in rel.keys()][0]
    mode = [rel for rel in data if "mode" in rel.keys()][0]
    env = [rel for rel in data if "env" in rel.keys()][0]
    job = q.enqueue(Executor().execute, Path(file["file"]), current_user.username, current_user.id, release["release"],
                    mode["mode"], env["env"], data[:-4])  # Last 4 payloads violates the structure of the arguments

    return jsonify({'ok': True, "job_id": job.id, 'redirect': url_for('tests.execution_results')})


@tests.route("/tests/execution-results", methods=['GET', 'POST'])
@login_required
@admin_required
def execution_results():
    """
    This function represents the view for the displaying of results for the current test run.
    """
    return render_template('tests/execution_results.html', title="Execution Results", profile_image=get_profile_image())


@tests.route("/static/robot_arguments.json")
@login_required
@admin_required
def get_static_file():
    """
    This function serves as an endpoint for obtaining the option arguments for robot framework configuration.
    """
    resources = Path(current_app.config['RESOURCE_DIRECTORY']).joinpath("robot_executor", "robot_arguments.json")
    return send_file(resources)


@tests.route('/tests/program-structure', methods=['GET', 'POST'])
@login_required
@admin_required
def get_uploaded_program_structure():
    """
    This function represents the endpoint for the uploaded and selected for configuration and execution files.
    """
    return jsonify({"ok": True, "payload": list_uploaded_files(current_user.id, current_user.username)})


@tests.route('/tests/execution-lab/progress/<string:job_id>')
@login_required
@admin_required
def progress(job_id):
    """
    This function represents the endpoint for the job of given id status retrieval
    :param job_id: Id of the job, we are interested in.
    """

    def get_status():
        job = Job.fetch(job_id, connection=r)
        status = job.get_status()
        job.refresh()

        d = {
            "status": status
        }

        if 'progress' in job.meta:
            d['value'] = job.meta['progress']
        else:
            d['value'] = 0

        if job.result:
            d['result'] = job.result

        json_data = json.dumps(d)
        yield f"data:{json_data}\n\n"

    return Response(get_status(), mimetype='text/event-stream')


@tests.route('/tests/display-results', methods=["GET", "POST"])
@login_required
@admin_required
def display_results():
    """
    This function represents the endpoint/view for the results of the current robot framework execution.
    """
    data = json.loads(request.data)

    if request.method == "POST":
        execution = Execution(name=data['result']['name'], env=Environment[data['result']['env']],
                              mode=ExecutionMode[data['result']['mode']],
                              status=ExecutionStatus[data['result']['status']],
                              date=datetime.datetime.strptime(data['result']['date'], "%Y-%m-%d %H:%M:%S.%f"),
                              user_id=current_user.id,
                              release_id=(data['result']['release'] if data['result']['release'] != "None" else None))

        q.enqueue(create_output_archive, current_user.id, current_user.username)

        return jsonify(
            {"ok": True, "execution": execution.to_array(),
             "outputs": ["log.html", "output.xml", "report.html", "archived_output.zip"]})

    return redirect(url_for("main.execution_history"))


@tests.route("/output/<string:filename>")
@login_required
@admin_required
def get_output_file(filename):
    """
    This function represents endpoint for the storage of the robot framework execution output files.
    :param filename: Name of the file to be retrieved.
    """
    resource = Path(current_app.config['OUTPUT_DIRECTORY']).joinpath(f"{current_user.id}_{current_user.username}",
                                                                     filename)
    return send_file(resource)


@tests.route("/tests/releases")
@login_required
def get_releases():
    """
    This function serves as an endpoint for listing out the Releases associated with current user.
    """
    return jsonify({"ok": True, "payload": Queries().get_all_releases_associated_with_user(current_user.id)})
