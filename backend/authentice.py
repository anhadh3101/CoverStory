import os, requests
from functools import wraps
from flask import request, jsonify
from jose import jwt
from dotenv import find_dotenv, load_dotenv
from os import environ as env

ENV_FILE = find_dotenv()
if ENV_FILE:
    load_dotenv(ENV_FILE)

AUTH0_DOMAIN   = env.get("AUTH0_DOMAIN")        # e.g. 'your-tenant.us.auth0.com'
AUTH0_AUDIENCE = env.get("AUTH0_AUDIENCE")      # e.g. 'https://api.myapp.local'
ALGORITHMS     = ["RS256"]

# Fetch JWKS (public keys) once
JWKS_URL = f"https://{AUTH0_DOMAIN}/.well-known/jwks.json"
print(JWKS_URL)
JWKS = requests.get(JWKS_URL, timeout=5).json()

class AuthError(Exception):
    def __init__(self, error, status_code):
        self.error = error
        self.status_code = status_code

def get_token():
    """Extracts the Bearer token from Authorization header"""
    auth = request.headers.get("Authorization", None)
    if not auth:
        raise AuthError({"message": "Missing Authorization header"}, 401)

    parts = auth.split()
    if parts[0].lower() != "bearer" or len(parts) != 2:
        raise AuthError({"message": "Authorization header must be 'Bearer <token>'"}, 401)

    return parts[1]

def verify_token(token):
    """Validates the JWT using Auth0 JWKS"""
    header = jwt.get_unverified_header(token)
    kid = header.get("kid")
    key = next((k for k in JWKS["keys"] if k["kid"] == kid), None)
    if key is None:
        raise AuthError({"message": "Invalid token key id"}, 401)

    return jwt.decode(
        token,
        key,
        algorithms=ALGORITHMS,
        audience=AUTH0_AUDIENCE,
        issuer=f"https://{AUTH0_DOMAIN}/"
    )

def requires_auth(f):
    """Decorator to protect Flask routes with Auth0"""
    @wraps(f)
    def decorated(*args, **kwargs):
        try:
            token = get_token()
            payload = verify_token(token)
            request.jwt_payload = payload  # attach decoded token
        except AuthError as e:
            return jsonify(e.error), e.status_code
        except Exception as e:
            return jsonify({"message": str(e)}), 401
        return f(*args, **kwargs)
    return decorated