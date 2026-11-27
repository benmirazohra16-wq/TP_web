from fastapi import Header, HTTPException


def verify_token(authorization: str | None = Header(default=None)):
    if authorization != "Bearer ENSEA2026":
        raise HTTPException(
            status_code=401,
            detail="Jeton invalide ou manquant",
        )
