##################################################
## Module representing the forms dedicated to the
## users blueprint
##################################################


from pathlib import Path

from flask_login import current_user
from flask_wtf import FlaskForm
from flask_wtf.file import FileRequired
from werkzeug.utils import secure_filename
from wtforms import StringField, PasswordField, SubmitField, BooleanField, FileField, SelectField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError

from .. import bcr
from ..model.queries import Queries


class RegistrationForm(FlaskForm):
    """
    Class representing the form field mapping for the Registration Form.
    """
    username = StringField('Username',
                           validators=[DataRequired(), Length(min=4, max=20)])
    email = StringField('Email',
                        validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    confirm_password = PasswordField('Confirm Password',
                                     validators=[DataRequired(), EqualTo('password')])
    role = SelectField("Role", choices=[("Admin", "Admin")])
    submit = SubmitField('Sign Up')

    # Validation implementation follows pattern validate + '_' + field_name, i.e. username
    def validate_username(self, username):
        """
        Validation method verifying that the given username is not taken.
        :param username: User's username to be verified.
        """
        tester = Queries.get_user_by_username(username.data)
        if tester:
            raise ValidationError(f'User {username.data} already exists!')

    def validate_email(self, email):
        """
        Validation method verifying that the given email is not taken.
        :param email: User's username to be verified.
        """
        tester = Queries.get_user_by_email_address(email=email.data)
        if tester:
            raise ValidationError(f'Email {email.data} is already in use!')


class LoginForm(FlaskForm):
    """
    Class representing the form field mapping for the the form used for Logging in.
    """
    username = StringField('Username',
                           validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember = BooleanField('Remember Me')
    submit = SubmitField('Login')


class NewPasswordForm(FlaskForm):
    """
    Class representing the form field mapping for new password setting.
    """
    old_password = PasswordField('Old Password', validators=[DataRequired()])
    new_password = PasswordField('New Password', validators=[DataRequired()])
    new_password_confirmation = PasswordField('Repeat New Password',
                                              validators=[DataRequired(), EqualTo('new_password')])
    submit = SubmitField('Confirm Changes')

    def validate_new_password(self, new_password):
        """
        Validation method checking that the given password is different to the old one.
        :param new_password: New password to be set.
        """
        if self.old_password.data == new_password.data:
            raise ValidationError('Please provide a new password.')

    def validate_old_password(self, old_password):
        """
        Validation method verifying that the old password matches current user's password.
        :param old_password: Old password to be verified.
        """
        tester = Queries.get_user_by_id(current_user.id)
        if not bcr.check_password_hash(tester.password, old_password.data):
            raise ValidationError('Password provided is incorrect.')


class NewEmailForm(FlaskForm):
    """
    Class representing the form field mapping for new email setting.
    """
    new_email = StringField('New Email', validators=[DataRequired(), Email()])
    submit = SubmitField('Confirm Changes')

    def validate_new_email(self, new_email):
        """
        Validation method checking that the new email is not used.
        :param new_email: New email address to be verified on uniqueness.
        """
        email_used = Queries.get_user_by_email_address(new_email.data)

        if email_used:
            raise ValidationError(f'Email {new_email.data} is already used. Please choose different one.')


class NewUserNameForm(FlaskForm):
    """
    Class representing the form field mapping for new username setting.
    """
    new_username = StringField('New User Name', validators=[DataRequired(), Length(min=4, max=20)])
    submit = SubmitField('Confirm Changes')

    def validate_new_username(self, new_username):
        """
        Validation method checking that the username the current user willing to use is not taken.
        :param new_username: New username to be checked on uniqueness.
        """
        username_used = Queries.get_user_by_username(username=new_username.data)

        if username_used:
            raise ValidationError(f"Username: {new_username.data} is already taken. Please choose different one.")


class NewAvatarForm(FlaskForm):
    """
    Class representing the form field mapping for new avatar setting.
    """
    new_avatar = FileField('Change Avatar', validators=[FileRequired()])
    submit = SubmitField('Confirm Changes')

    def validate_new_avatar(self, new_avatar):
        """
        Validation method checking tha the new avatar has allowed extension and it is named somehow.
        :param new_avatar: New profile picture to be checked.
        """
        f = new_avatar.data
        file_name = secure_filename(f.filename)

        if file_name == "":
            raise ValidationError("Filename needs have a name.")
        if Path(file_name).suffix.lower() not in ['.png', '.jpg', '.jpeg', '.svg']:
            raise ValidationError("Forbidden image extension. Allowed extensions: '.png', '.jpg','.jpeg'")


class RequestResetForm(FlaskForm):
    """
    Class representing the form field mapping for requesting password reset.
    """
    email = StringField('New Email', validators=[DataRequired(), Email()])
    submit = SubmitField('Request Password Reset')

    def validate_email(self, email):
        """
        Validation method checking that the email attribute exists in the users database.
        :param email: Email to be verified.
        """
        user = Queries.get_user_by_email_address(email.data)
        if user is None:
            raise ValidationError(f"There is no account with email: '{email.data}'. Please Sign-Up!")


class ResetPasswordForm(FlaskForm):
    """
    Class representing the form field mapping for resetting the password.
    """
    password = PasswordField('Password', validators=[DataRequired()])
    confirm_password = PasswordField('Confirm Password',
                                     validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Reset password')