##################################################
## Module representing the endpoints/routes of the users blueprint
##################################################


import json
import os
from pathlib import Path

from flask import (render_template, url_for, flash, redirect, request, Blueprint, current_app,
                   jsonify, make_response)
from flask_login import login_user, current_user, logout_user, login_required

from . import users_logging
from .forms import (RegistrationForm, LoginForm, NewEmailForm,
                    NewPasswordForm, NewUserNameForm, NewAvatarForm,
                    RequestResetForm, ResetPasswordForm)
from .utils import (get_profile_image, save_picture, send_reset_email,
                    rename_user_profile_directory)
from .. import bcr, q
from ..model.models import User
from ..model.queries import Queries

users = Blueprint('users', __name__)


@users.route("/", methods=['GET', 'POST'])
@users.route("/login", methods=['GET', 'POST'])
def login():
    """
    Function providing the view/endpoint for the login into the application.
    """
    form = LoginForm(request.form)
    queries = Queries()
    if form.validate_on_submit():
        user = queries.get_user_by_username(username=form.username.data)
        if user and bcr.check_password_hash(user.password, form.password.data):
            login_user(user, remember=form.remember.data)
            next_page = request.args.get('next')
            form.username.data = ''
            form.password.data = ''
            return redirect(next_page) if next_page else redirect(url_for('main.home'))
        else:
            # Clearing the input values on failure
            form.username.data = ''
            form.password.data = ''
            form.username.errors.append('Your username or password is invalid!')

    response = make_response(render_template("users/login_form.html", form=form, title="Login Page"))
    response.headers["authorized"] = False
    return response


@users.route("/register", methods=['GET', 'POST'])
def register():
    """
    Function representing the endpoint/view for the user registration into the application taken by the regular way.
    """
    form = RegistrationForm(request.form)
    if form.validate_on_submit():
        queries = Queries()
        hashed_password = bcr.generate_password_hash(form.password.data).decode('UTF-8')
        role = queries.get_role_by_name(form.role.data)
        user = User(username=form.username.data, email=form.email.data, password=hashed_password, role=role)
        os.makedirs(
            Path(current_app.config['PROFILE_IMG_STORAGE']).joinpath(f"{user.id}_{user.username}"),
            exist_ok=True,
        )

        output_dir = Path(current_app.config['OUTPUT_DIRECTORY']).joinpath(f"{user.id}_{user.username}")
        landing_dir = Path(current_app.config['LANDING_DIRECTORY']).joinpath(f"{user.id}_{user.username}")
        consumer_dir = Path(current_app.config['CONSUMER_DIRECTORY']).joinpath(f"{user.id}_{user.username}")

        try:
            os.makedirs(output_dir, exist_ok=True)
            os.makedirs(landing_dir, exist_ok=True)
            os.makedirs(consumer_dir, exist_ok=True)
        except OSError as e:
            users_logging.error(f"Failed to create users directories. For more details see the error message:\n{e}\n")

        login_user(user)
        return redirect(url_for('main.home'))

    return render_template("users/registration_form.html", form=form, title="Registration Page")


@users.route("/logout")
def logout():
    """
    Function representing the endpoint for the logging user out of the application.
    """
    logout_user()
    flash("You were logged out", category="info")
    return redirect(url_for('users.login'))


@users.route("/my_profile/new_email", methods=['POST', 'GET'])
@login_required
def new_email():
    """
    Function representing the endpoint/view for the new email setting.
    """
    form = NewEmailForm(request.form)

    if form.validate_on_submit():
        Queries.update_user_email_address(current_user.id, form.new_email.data)
        flash('Email was successfully changed.', 'success')
        form.new_email.data = ''
        return render_template('users/new_email.html', title='My Profile', form=form, profile_image=get_profile_image())

    form.new_email.data = ''
    return render_template('users/new_email.html', title='My Profile', form=form, profile_image=get_profile_image())


@users.route("/my_profile/new_username", methods=['POST', 'GET'])
@login_required
def new_username():
    """
    Function representing the endpoint/view for the new username setting.
    """
    form = NewUserNameForm(request.form)
    if form.validate_on_submit():
        old_username = current_user.username
        Queries.update_user_username(current_user.id, form.new_username.data)
        flash('Username was successfully changed.', 'success')
        q.enqueue(rename_user_profile_directory, old_username, current_user.username)
        form.new_username.data = ''
        return render_template('users/new_username.html', title='My Profile', form=form,
                               profile_image=get_profile_image())

    form.new_username.data = ''  # Cleaning the field after submit
    return render_template('users/new_username.html', title='My Profile', form=form, profile_image=get_profile_image())


@users.route("/my_profile/new_avatar", methods=['POST', 'GET'])
@login_required
def new_avatar():
    """
    Function representing the endpoint/view for the new profile image setting.
    """
    form = NewAvatarForm(request.form)

    if form.validate_on_submit() and request.files:
        avatar = request.files['new_avatar']
        avatar_fn = save_picture(avatar, username=current_user.username, user_id=current_user.id)
        current_user.image_file = avatar_fn
        Queries.update_user_avatar(current_user.id, avatar_fn)
        flash('Avatar was successfully changed.', 'success')
        form.new_avatar.data = None
        return render_template('users/new_avatar.html',
                               title='My Profile',
                               form=form,
                               profile_image=url_for('static',
                                                     filename='profile_images/' + f"{current_user.id}_{current_user.username}" + '/' + current_user.image_file))

    form.new_avatar.data = None
    return render_template('users/new_avatar.html', title='My Profile', form=form, profile_image=get_profile_image())


@users.route("/my_profile/new_password", methods=['POST', 'GET'])
@login_required
def new_password():
    """
     Function representing the endpoint/view for the new password setting.
    """
    form = NewPasswordForm(request.form)

    if form.validate_on_submit():
        Queries.update_user_password(current_user.id, form.new_password.data)
        flash('Password was successfully changed.', 'success')
        form.old_password.data = ''
        form.new_password.data = ''
        form.new_password_confirmation.data = ''
        return render_template('users/new_password.html', title='My Profile', form=form,
                               profile_image=get_profile_image())

    form.old_password.data = ''
    form.new_password.data = ''
    form.new_password_confirmation.data = ''

    return render_template('users/new_password.html', title='My Profile', form=form, profile_image=get_profile_image())


@users.route("/reset_password", methods=['GET', 'POST'])
def reset_request():
    """
    Function representing the view/endpoint for the requesting token for password reset.
    """
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))
    form = RequestResetForm(request.form)

    if request.method == "POST" and form.validate_on_submit():
        user = Queries.get_user_by_email_address(form.email.data)
        q.enqueue(send_reset_email, user)
        flash("An email has been sent with instruction to reset your password", "info")

        return redirect(url_for('users.login'))

    return render_template('users/reset_request.html', title='Reset Password', form=form)


@users.route("/reset-password/<token>", methods=['GET', 'POST'])
def reset_token(token):
    """
    Function representing the endpoint for the password reset token validation.
    :param token: Token to be verified for the password reset request.
    """
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))
    user = User.verify_reset_token(token)

    if not user:
        flash("Invalid or expired token provided", "warning")
        return redirect(url_for('users.reset_request'))

    form = ResetPasswordForm(request.form)
    if form.validate_on_submit():
        Queries.update_user_password(user.id, form.password.data)
        flash(f'Your password has been updated!', 'success')
        return redirect(url_for('main.home', _external=True))

    return render_template('users/reset_token.html', title='Reset Password', form=form)