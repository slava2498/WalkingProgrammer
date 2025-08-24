import requests

from skyfly_airlines_6.config import DEEPSEEK_TOKEN
from skyfly_airlines_6.db.ask_redis import get_faq_answer, get_full_faq_from_redis, get_faq_from_redis_keys, save_answer

fEkhox-fufqi5-hebneb
def ask_deepseek(message):
    if answer := get_faq_answer(message):
        return answer

    url = "https://api.deepseek.com/chat/completions"
    headers = {"Authorization": f"Bearer {DEEPSEEK_TOKEN}"}

    messages = get_full_faq_from_redis()
    messages.extend(get_faq_from_redis_keys())
    messages.append({"role": "user", "content": message})

    data = {
        "model": "deepseek-chat",
        "messages": messages,
        "temperature": 0.7
    }
    response = requests.post(url, headers=headers, json=data)
    data = response.json()
    answer = data["choices"][0]["message"]["content"]

    save_answer(answer, message)
    return answer
