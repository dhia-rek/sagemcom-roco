##################################################
## Module representing the API for comunication with the database model
##################################################


from . import model_logger
from .models import User, Execution, Role, Release
from .. import db, bcr


class Queries(object):
    """
    Class representing the API for communicating with the database within the application's context.
    """

    def __init__(self):
        """
        Initialization method.
        """
        super().__init__()

    @staticmethod
    def get_all_users_emails() -> list:
        """
        :return: List of all registered-users emails
        """
        return [row[0] for row in db.session.query(User.email).all()]

    @staticmethod
    def get_all_user_executions_paginated(user_id: int, page: int, rows_per_page=15) -> dict:
        """
        Function that paginates and gets all user's executions.
        :param user_id: Id of the user for which the Execution will be listed.
        :param page: Page of the pagination to be retrieved.
        :param rows_per_page: Number of records to be retrieved.
        :return: Dictionary of the paginated executions limited by the rows_per_page_parameter.
        """
        result_set = Execution.query.filter_by(user_id=user_id).paginate(page=page, per_page=rows_per_page)
        release_ids = [run.release for run in result_set.items]
        releases = Release.query.filter(Release.id.in_(release_ids)).all()
        out_dict = {}

        for release in releases:
            out_dict[release] = []

            for run in result_set.items:
                if run.release == release.id:
                    out_dict[release].append(run)

        out_dict["None"] = [run for run in result_set.items if not run.release]

        return out_dict

    @staticmethod
    def get_all_user_executions(user_id: int) -> list:
        """
        Function that gets all executions of the queried user.
        :param user_id: Id of the user, for who the executions will be retrieved.
        :return: List of the Executions for the given user.
        """
        return Execution.query.filter_by(user_id=user_id).all()

    def get_all_releases_associated_with_user(self, user_id: int) -> list:
        """
        Function that gets all Releases of the queried user and his groups.
        :param user_id: Id of the user, for who the Releases will be retrieved.
        :return: List of the Releases for the given user and his organizations.
        """
        return [release for release in Release.query.filter_by(creator=user_id).all()]

    @staticmethod
    def get_execution_aggregated_by_releases(releases: list) -> dict:
        """
        Function that gets all Execution instances aggregated by release tags.
        :param releases: Releases for aggregation.
        :return: Dictionary, where keys are the releases and values are lists of Execution instances.
        """
        fks = [release.id for release in releases]
        executions = Execution.query.filter(Execution.release.in_(fks)).all()

        out_dict = {}

        for release in releases:
            out_dict[release] = []
            for execution in executions:
                if release.id == execution.release:
                    out_dict[release].append(execution)

        return out_dict

    @staticmethod
    def get_all_users_paginated(page: int, rows_per_page: int = 25) -> list:
        """
        Function that gets all Execution instances paginated and limited by the given parameters.
        :param page: Page number of the pagination to be displayed.
        :param rows_per_page: Limit of the records to be displayed.
        :return: Paginated list of user's executions.
        """
        return User.query.paginate(page=page, per_page=rows_per_page)

    @staticmethod
    def change_role_for_user(user_id: int, role: Role):
        """
        Function that changes the role for the given user.
        :param user_id: Id of the user whose role is going to be changed.
        :param role: New Role instance.
        """
        user = User.query.filter_by(id=user_id).first()
        user.roles = [role, ]
        db.session.add(user)
        db.session.commit()

    @staticmethod
    def create_new_release(release_tag, creator_id: int) -> Release:
        """
        Function that creates a new release and links it to its creator.
        :param release_tag: Tag for the release about to be created.
        :param creator_id: Id of the user, that will be linked as creator of this release.
        :return: New Release instance.
        """
        return Release(release_tag, creator_id)

    @staticmethod
    def get_all_roles() -> list:
        """
        :return: All currently supported roles.
        """
        return db.session.query(Role).all()

    @staticmethod
    def get_role_by_name(role_name: str) -> [Role]:
        """
        Function that gets the Role instance by its name.
        :param role_name: Name of the Role.
        :return: Role instance if the name matches the defined roles, else None.
        """
        return Role.query.filter_by(name=role_name).first()

    @staticmethod
    def get_user_by_username(username: str) -> [User]:
        """
        Function that gets the User instance by its username.
        :param username: Name of the User.
        :return: User instance if the username matches, else None.
        """
        return User.query.filter_by(username=username).first()

    @staticmethod
    def get_user_by_email_address(email: str) -> [User]:
        """
        Function that gets the User instance by its email.
        :param email: Email of the User.
        :return: User instance if the email matches, else None.
        """
        return User.query.filter_by(email=email).first()

    @staticmethod
    def get_user_by_id(user_id: int) -> [User]:
        """
        Function that gets the User instance by its xid.
        :param user_id: ID of the User.
        :return: User instance if the id matches, else None.
        """
        return User.query.filter_by(id=user_id).first()

    @staticmethod
    def get_users_by_ids(ids: list) -> [User]:
        """
        Function that gets the list of  User instances by their ids.
        :param ids: IDs of the User instances.
        :return: List of User instances if any of the ids match, else None.
        """
        return User.query.filter(User.id.in_(ids)).all()

    @staticmethod
    def update_user_email_address(user_id: int, new_email: str):
        """
        Updates the email address for the given user.
        :param user_id: ID of the user whose email address to be changed.
        :param new_email: New email address to be set.
        """
        db.session.query(User).filter(User.id == user_id).update({User.email: new_email})
        db.session.commit()

    @staticmethod
    def update_user_username(user_id: int, new_username: str):
        """
        Updates the username for the given user.
        :param user_id: ID of the user whose username to be changed.
        :param new_username: New username to be set.
        """
        db.session.query(User).filter(User.id == user_id).update({User.username: new_username})
        db.session.commit()

    @staticmethod
    def update_user_avatar(user_id: int, new_avatar: str):
        """
        Updates the avatar for the given user.
        :param user_id: ID of the user whose avatar to be changed.
        :param new_avatar: New avatar to be set.
        """
        db.session.query(User).filter(User.id == user_id).update({User.image_file: new_avatar})
        db.session.commit()

    @staticmethod
    def update_user_password(user_id: int, new_password: str):
        """
        Updates the password for the given user.
        :param user_id: ID of the user whose password to be changed.
        :param new_password: New password to be set.
        """
        hashed_password = bcr.generate_password_hash(new_password).decode('UTF-8')
        db.session.query(User).filter(User.id == user_id).update({User.password: hashed_password})
        db.session.commit()
