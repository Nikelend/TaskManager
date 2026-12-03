from app.services.auth import create_access_token, decode_access_token

token = create_access_token({"sub": "1"})

payload = decode_access_token(token)
print(payload)