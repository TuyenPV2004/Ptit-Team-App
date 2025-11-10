# app/services/ai_service.py

import os
import requests
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

def generate_ai_response(prompt: str):
    """
    Gửi yêu cầu đến Groq API (model miễn phí) để tạo phản hồi cho chatbot.
    """
    try:
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": "llama-3.3-70b-versatile", 
            "messages": [
                {"role": "system", "content": "Bạn là trợ lý AI tiếng Việt giúp sinh viên PTIT quản lý nhóm TeamWork Env."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7
        }

        response = requests.post(url, headers=headers, json=payload)

        if response.status_code != 200:
            return f"Lỗi gọi Groq API: {response.status_code} - {response.text}"

        data = response.json()
        return data["choices"][0]["message"]["content"]

    except Exception as e:
        return f"Lỗi khi xử lý AI: {e}"
