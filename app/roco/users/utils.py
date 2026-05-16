##################################################
## Module representing the utils functions
## dedicated to the users blueprint
##################################################


import os
import secrets
from pathlib import Path

from PIL import Image
from flask import url_for, current_app
from flask_login import current_user
from flask_mail import Message

from . import users_logging
from .. import mail
from ..model.models import User


def clear_dest_directory(directory_path: str):
    """
    This function clears the given directory, hence deletes all the files in the given subtree.
    :param directory_path: Path to the directory to be cleaned.
    """
    for file_name in os.listdir(directory_path):
        file_path = os.path.join(directory_path, file_name)
        try:
            if os.path.isfile(file_path) or os.path.islink(file_path):
                os.unlink(file_path)
        except Exception as e:
            users_logging.error(f"Failed to delete {file_path}, due to the following exception: {e}.")
    users_logging.info(f"Directory {directory_path} was successfully cleaned.")


def save_picture(picture, username=None, user_id=None, random_filename=None):
    """
    This function clears the old profile picture if defined and saves the new profile picture to the directory
    dedicated to the specified user.
    :param picture: Picture to be saved.
    :param username: Name of the user for which the picture will be saved.
    :param user_id: Id of the user for which the picture will be saved.
    :param random_filename: Hashed picture name dedicated for the storage.
    :return: Newly saved picture name that is going to be saved into the database.
    """
    if isinstance(picture, bytes):
        user_dir = Path(current_app.config['PROFILE_IMG_STORAGE']).joinpath(f"{user_id}_{username}")
        assert random_filename

        if user_dir.exists() and user_dir.is_dir():
            # We are using already resized image by 3rd party provider
            clear_dest_directory(str(user_dir))
            with open(user_dir.joinpath(random_filename), "wb") as f:
                f.write(picture)
        return random_filename
    else:
        random_hex = secrets.token_hex(8)
        _, f_ext = os.path.splitext(picture.filename)
        picture_fn = random_hex + f_ext
        picture_path = Path(current_app.config['PROFILE_IMG_STORAGE']).joinpath(f"{user_id}_{username}", picture_fn)
        clear_dest_directory(str(picture_path.parent))
        output_size = (125, 125)
        resized_image = Image.open(picture)
        resized_image.thumbnail(output_size)
        resized_image.save(picture_path)
        return os.path.basename(picture_path)


def get_profile_image():
    """
    Function for getting profile picture path of the current user.
    NOTE: This does not collide with the application context since it will be used
    as a callback during template rendering.
    :return: Path to the profile picture of the current user.
    """
    if current_user.image_file == 'avatar.svg':
        return url_for('static',
                       filename='profile_images/' + 'avatar.svg')
    else:
        return url_for('static',
                       filename=f"profile_images{os.sep}{current_user.id}_{current_user.username}{os.sep}{current_user.image_file}")


def send_reset_email(user: User):
    """
    This function sends an email with reset password token to the given user.
    :param user: Addressee of the email.
    """
    token = user.get_reset_token()

    msg = Message('Password Reset Request',
                  sender=current_app.config['MAIL_DEFAULT_SENDER'],
                  recipients=[user.email])

    msg.body = f'''To reset your password, visit the following link:
    {url_for('users.reset_token', token=token, _external=True)}

    If you did not make this request then simply ignore this email. No changes required here.
    '''
    mail.send(msg)


def rename_user_profile_directory(username: str, new_username: str):
    """
    This function renames the directory of the profile images for the given user.
    This is used, when user changes it username in order to correctly resolve the profile picture directory.
    :param username: Old username of the current user.
    :param new_username: New username of the current user.
    """
    try:
        storage = os.getenv('PROFILE_IMG_STORAGE', '')
        os.rename(Path(storage).joinpath(username), Path(storage).joinpath(new_username))
    except OSError as ex:
        users_logging.error(
            f"Renaming of the {username} directory was unsuccessful. For more details please see the error:\n\n {ex}")
