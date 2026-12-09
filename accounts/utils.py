"""Small helpers shared by the accounts views."""


def home_for(user):
    """Where a user lands after login. Everyone starts on the feed for now.

    Kept in one place so we can send a role somewhere else later without
    touching the login view.
    """
    return "/"
