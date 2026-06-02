from pyngrok import ngrok
import uvicorn
import os
from dotenv import load_dotenv

load_dotenv()

PORT = int(os.getenv("PORT", 8001))

# 🔐 Token ngrok (solo una vez por máquina)
ngrok.set_auth_token("39Gkm5mtQ3a13EAHmZGzTGB1hAf_4qBPYcnD1DL5iGmYZSLwV")

def main():
    # 🚀 Arranca FastAPI primero
    public_url = ngrok.connect(PORT, "http")
    print("🌍 URL pública:", public_url)

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=PORT,
        reload=False  # IMPORTANTE
    )

if __name__ == "__main__":
    main()
