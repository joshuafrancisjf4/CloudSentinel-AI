
import secrets


def generate_external_id():
    """
    Generate a unique, unpredictable External ID
    for a CloudSentinel customer connection.
    """

    return "CS-" + secrets.token_urlsafe(32)
