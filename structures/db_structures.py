class AuthData:

    def __init__(self, authed, message, user):
        self.auth = authed
        self.info = message
        self.user = user


class SessionData:

    def __init__(self, authed, session=None, expired=None, user=None, tg_id=None):
        self.auth = authed
        self.session = session
        self.expired = expired
        self.user = user
        self.tg_id = tg_id


class UserData:

    def __init__(self, name, role, linked_tg, tg_id, login):
        self.name = name
        self.role = role
        self.linked_tg = linked_tg
        self.tg_id = tg_id
        self.login = login
