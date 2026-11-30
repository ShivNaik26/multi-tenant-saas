
import os
import secrets
import hashlib
import base64
from urllib.parse import urlencode

import jwt
import requests

from dotenv import load_dotenv
from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import RedirectResponse
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from jwt import PyJWKClient


# --------------------------------------------------
# 1. ENVIRONMENT CONFIGURATION
# --------------------------------------------------

load_dotenv("backend/.env")

REGION = os.getenv("COGNITO_REGION")
POOL_ID = os.getenv("COGNITO_USER_POOL_ID")
CLIENT_ID = os.getenv("COGNITO_CLIENT_ID")
COGNITO_DOMAIN = os.getenv("COGNITO_DOMAIN", "").rstrip("/")
APP_SECRET_KEY = os.getenv("APP_SECRET_KEY")

required_settings = {
    "COGNITO_REGION": REGION,
    "COGNITO_USER_POOL_ID": POOL_ID,
    "COGNITO_CLIENT_ID": CLIENT_ID,
    "COGNITO_DOMAIN": COGNITO_DOMAIN,
    "APP_SECRET_KEY": APP_SECRET_KEY,
}

missing_settings = [
    name for name, value in required_settings.items() if not value
]

if missing_settings:
    raise RuntimeError(
        "Missing environment settings: " + ", ".join(missing_settings)
    )


# --------------------------------------------------
# 2. COGNITO CONFIGURATION
# --------------------------------------------------

REDIRECT_URI = "http://127.0.0.1:8000/callback"

ISSUER = (
    f"https://cognito-idp.{REGION}.amazonaws.com/{POOL_ID}"
)

TOKEN_URL = f"{COGNITO_DOMAIN}/oauth2/token"

JWKS_URL = f"{ISSUER}/.well-known/jwks.json"

router = APIRouter()

serializer = URLSafeTimedSerializer(
    APP_SECRET_KEY,
    salt="cognito-auth"
)

jwks_client = PyJWKClient(JWKS_URL)


# --------------------------------------------------
# 3. PKCE HELPER FUNCTIONS
# --------------------------------------------------

def generate_code_verifier():
    return secrets.token_urlsafe(64)


def generate_code_challenge(verifier):
    digest = hashlib.sha256(verifier.encode("ascii")).digest()

    return base64.urlsafe_b64encode(
        digest
    ).rstrip(b"=").decode("ascii")


# --------------------------------------------------
# 4. LOGIN ROUTE
# --------------------------------------------------

@router.get("/login")
def login():

    state = secrets.token_urlsafe(32)
    nonce = secrets.token_urlsafe(32)

    verifier = generate_code_verifier()
    challenge = generate_code_challenge(verifier)

    auth_context = serializer.dumps({
        "state": state,
        "nonce": nonce,
        "verifier": verifier
    })

    params = {
        "client_id": CLIENT_ID,
        "response_type": "code",
        "scope": "openid email",
        "redirect_uri": REDIRECT_URI,
        "state": state,
        "nonce": nonce,
        "code_challenge": challenge,
        "code_challenge_method": "S256"
    }

    login_url = (
        f"{COGNITO_DOMAIN}/oauth2/authorize?"
        f"{urlencode(params)}"
    )

    response = RedirectResponse(login_url)

    response.set_cookie(
        key="cognito_auth",
        value=auth_context,
        httponly=True,
        secure=False,  # Local HTTP development only
        samesite="lax",
        max_age=300,
        path="/"
    )

    return response


# --------------------------------------------------
# 5. TOKEN EXCHANGE
# --------------------------------------------------

def exchange_authorization_code(code, verifier):

    try:
        response = requests.post(
            TOKEN_URL,
            data={
                "grant_type": "authorization_code",
                "client_id": CLIENT_ID,
                "code": code,
                "redirect_uri": REDIRECT_URI,
                "code_verifier": verifier
            },
            headers={
                "Content-Type": "application/x-www-form-urlencoded"
            },
            timeout=15
        )

    except requests.RequestException:
        raise HTTPException(
            status_code=502,
            detail="Unable to contact Cognito token endpoint"
        )

    if not response.ok:
        raise HTTPException(
            status_code=401,
            detail="Cognito authorization code exchange failed"
        )

    return response.json()


# --------------------------------------------------
# 6. ID TOKEN VERIFICATION
# --------------------------------------------------

def verify_id_token(id_token, expected_nonce=None):
    try:
        signing_key = jwks_client.get_signing_key_from_jwt(id_token)

        claims = jwt.decode(
            id_token,
            signing_key.key,
            algorithms=["RS256"],
            audience=CLIENT_ID,
            issuer=ISSUER,
            options={
                "require": ["exp", "iat", "sub"]
            }
        )

        if claims.get("token_use") != "id":
            raise ValueError("Incorrect token type")

        if expected_nonce is not None:
            if claims.get("nonce") != expected_nonce:
                raise ValueError("Invalid nonce")

        return claims

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Cognito ID token verification failed"
        )

# --------------------------------------------------
# 7. CALLBACK ROUTE
# --------------------------------------------------

@router.get("/callback")
def callback(
    request: Request,
    code: str,
    state: str
):

    # Retrieve login context
    context_cookie = request.cookies.get("cognito_auth")

    if not context_cookie:
        raise HTTPException(
            status_code=400,
            detail="Login session missing or expired"
        )

    # Verify signed login context and expiry
    try:
        context = serializer.loads(
            context_cookie,
            max_age=300
        )

    except (BadSignature, SignatureExpired):
        raise HTTPException(
            status_code=400,
            detail="Invalid or expired login session"
        )

    # Verify OAuth state
    if not secrets.compare_digest(
        state,
        context["state"]
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid OAuth state"
        )

    # Exchange authorization code
    tokens = exchange_authorization_code(
        code,
        context["verifier"]
    )

    id_token = tokens.get("id_token")

    if not id_token:
        raise HTTPException(
            status_code=401,
            detail="Cognito ID token missing"
        )

    # Verify JWT signature and claims
    claims = verify_id_token(
        id_token,
        context["nonce"]
    )

    # Successful authentication
    response = RedirectResponse(
        url="/",
        status_code=303
    )

    response.delete_cookie(
        key="cognito_auth",
        path="/"
    )

    response.set_cookie(
        key="cognito_id",
        value=id_token,
        httponly=True,
        secure=False,  # Local HTTP development only
        samesite="lax",
        max_age=3600,
        path="/"
    )

    return response
@router.get("/auth/status")
def auth_status(request: Request):

    id_token = request.cookies.get("cognito_id")

    if not id_token:
        return {
            "authenticated": False,
            "message": "User is not logged in"
        }

    claims = verify_id_token(id_token)

    return {
        "authenticated": True,
        "user_id": claims.get("sub"),
        "email": claims.get("email"),
        "message": "Cognito authentication successful"
    }