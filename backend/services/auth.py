def register_user(email: str, password: str) -> dict:
    # Перевірка, що обов'язкові поля заповнені
    if not email or not password:
        raise ValueError("Email and password are required")
    return {"status": "created", "email": email}