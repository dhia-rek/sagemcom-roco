##################################################
## Module representing the endpoints/routes for the main blueprint package
##################################################


import json
from pathlib import Path

from flask import (render_template, url_for, redirect, request,
                   Blueprint, jsonify, send_file, current_app)
from flask_login import current_user, login_required

from .utils import (list_up_output_workspace, clear_user_workspace,get_success_rate_per_release)
from .. import q
from ..model.queries import Queries
from ..users.utils import get_profile_image

main = Blueprint('main', __name__)


@main.route("/home")
@login_required
def home():
    """
    Function providing the "landing page" view. Hence the welcome page of the application displaying
    version changelog.
    """
    return render_template("main/landing_page.html", title='Home', profile_image=get_profile_image())


@main.route("/dashboard")
@login_required
def dashboard():
    """
    Function providing the "dashboard" view. This view allows to user create release tag and
    aggregate its executions by these tags.
    """
    queries = Queries()
    user_related_releases = queries.get_all_releases_associated_with_user(current_user.id)
    release_related_executions = queries.get_execution_aggregated_by_releases(user_related_releases)
    success_rate_for_release = get_success_rate_per_release(release_related_executions)
    return render_template('main/dashboard.html', title='Dashboard', profile_image=get_profile_image(),
                           releases=user_related_releases, executions=release_related_executions,
                           rates=success_rate_for_release)


@main.route("/create-release", methods=["POST"])
@login_required
def create_release():
    """
    Function providing the endpoint for creating the Release Tag.
    """
    queries = Queries()
    data = json.loads(request.data)
    release = queries.create_new_release(data["release_tag"], current_user.id)

    if release:
        return jsonify({"ok": True, "redirect": url_for("main.dashboard")})
    return jsonify({"ok": False, "redirect": url_for("main.dashboard")})


@main.route("/execution-history")
@login_required
def execution_history():
    """
    Function providing the view for the all user's executions in form of the paginated table.
    """
    page = request.args.get("page", 1, type=int)
    queries = Queries()
    executions = queries.get_all_user_executions_paginated(current_user.id, page)
    return render_template('main/execution_history.html', title='Execution History', profile_image=get_profile_image(),
                           executions=executions)


@main.route("/my-profile")
@login_required
def my_profile():
    """
    Function providing the "profile settings" view.
    """
    return render_template('main/profile_settings.html', title='My Profile', profile_image=get_profile_image())


@main.route("/workspace")
@login_required
def workspace():
    """
    Function providing the "workspace tab" view. Hence the overview of the files, that are currently
    in the user's OUTPUT DIRECTORY.
    """
    return render_template('main/workspace.html', title='Workspace', profile_image=get_profile_image(),
                           files=list_up_output_workspace(current_user.id, current_user.username))


@main.route("/clear-workspace", methods=["POST"])
@login_required
def clear_workspace_endpoint():
    """
    Function providing the endpoint for the workspace erasure.
    """
    status = clear_user_workspace(current_user.id, current_user.username)
    if status:
        return jsonify({"ok": True, "redirect": url_for("main.workspace")})
    return jsonify({"ok": False, "redirect": url_for("main.workspace")})
