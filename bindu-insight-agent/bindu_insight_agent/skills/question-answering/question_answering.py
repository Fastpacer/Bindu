# bindu_insight_agent/skills/question-answering/question_answering.py

import os
import requests

def run(input, context, config):
    """
    Uses OpenRouter to answer the user's query via a free LLM.
    """
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        return {"success": False, "error": {"code": "NO_API_KEY", "message": "Missing OpenRouter API key"}}

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "liquid/lfm-2.5-1.2b-instruct:free",  # Free model
        "messages": [
            {"role": "user", "content": input}
        ]
    }

    try:
        response = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload)
        data = response.json()
        answer = data["choices"][0]["message"]["content"]
        return {
            "success": True,
            "result": {
                "answer": answer
            },
            "metadata": {
                "model": "mistralai/mistral-7b-instruct",
                "provider": "OpenRouter"
            }
        }
    except Exception as e:
        return {
            "success": False,
            "error": {
                "code": "API_ERROR",
                "message": str(e)
            }
        }
