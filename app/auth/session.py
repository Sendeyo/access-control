from itsdangerous import URLSafeSerializer
from fastapi import Request

SECRET_KEY = "super-long-secret-change-this"
serializer = URLSafeSerializer(SECRET_KEY)

SESSION_COOKIE = "jastap_session"

def set_session(response, username: str):
    token = serializer.dumps({"user": username})
    response.set_cookie(SESSION_COOKIE, token, httponly=True)

def get_session(request: Request):
    token = request.cookies.get(SESSION_COOKIE)
    if not token:
        return None

    try:
        data = serializer.loads(token)
        return data.get("user")
    except:
        return None

def clear_session(response):
    response.delete_cookie(SESSION_COOKIE)
