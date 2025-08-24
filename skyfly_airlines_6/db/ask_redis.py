import json

from skyfly_airlines_6.db.init_db import redis_client


def build_context():
    with open("ask.json", "r", encoding="utf-8") as f:
        CONTEXT_DATA = json.load(f)

    messages = [{"role": "system", "content": "Ты - ассистент SkyFlky Airlines. Отвечай короткой и точно."}]
    for faq in CONTEXT_DATA['faq']:
        messages.extend([
            {"role": "user", "content": faq["question"]},
            {"role": "assistant", "content": faq["answer"]},
        ])

    messages.extend(
        [
            {"role": "user", "content": "Документы для перелёта"},
            {"role": "assistant", "content": CONTEXT_DATA["faq_sections"]["faq_documents"]},
            {"role": "user", "content": "Багаж и ручная кладь"},
            {"role": "assistant", "content": CONTEXT_DATA["faq_sections"]["faq_baggage"]},
            {"role": "user", "content": "Перевозка животных"},
            {"role": "assistant", "content": CONTEXT_DATA["faq_sections"]["faq_animals"]},
            {"role": "user", "content": "Питание на борту"},
            {"role": "assistant", "content": CONTEXT_DATA["faq_sections"]["faq_meals"]},
            {"role": "user", "content": "Регистрация и посадка"},
            {"role": "assistant", "content": CONTEXT_DATA["faq_sections"]["faq_checkin"]},
            {"role": "user", "content": "Связь и поддержка"},
            {"role": "assistant", "content": CONTEXT_DATA["faq_sections"]["faq_support"]},
        ],
    )

    for faq in CONTEXT_DATA['travel_tips']:
        messages.extend([
            {"role": "user", "content": f"Что взять с собой в поездку: {faq["topic"]}"},
            {"role": "assistant", "content": faq["advice"]},
        ])

    for faq in CONTEXT_DATA['weather_notes']:
        q = f"Какая погода {faq.get('date', '')} в {faq['city']} {faq.get('month', '')}"
        messages.extend([
            {"role": "user", "content": q.strip()},
            {"role": "assistant", "content": faq["description"]},
        ])

    for faq in CONTEXT_DATA['extra_info']:
        messages.extend([
            {"role": "user", "content": faq["question"]},
            {"role": "assistant", "content": faq["answer"]},
        ])

    return messages


def save_faq_to_redis():
    messages = build_context()

    if not redis_client.exists("cache_faq"):
        redis_client.set("cache_faq", json.dumps(messages, ensure_ascii=False))
        print("Весь FAQ сохранен в Redis по ключу 'cache_faq'")

    for i in range(1, len(messages) - 1):
        if (messages[i]["role"] == "user" and
                messages[i + 1]["role"] == "assistant"):

            question = messages[i]["content"].lower()
            answer = messages[i + 1]["content"]
            redis_key = f"faq:{question}"

            if not redis_client.exists(redis_key):
                redis_client.set(redis_key, answer)
                print(f"Saved to Redis: {redis_key}")


if __name__ == '__main__':
    save_faq_to_redis()


def get_faq_answer(message):
    question = message.lower()
    redis_key = f"faq:{question}"
    if redis_client.exists(redis_key):
        answer = redis_client.get(redis_key)
        return answer

    return None


def save_answer(answer, question):
    redis_key = f"faq:{question.lower()}"
    redis_client.set(redis_key, answer)


def get_full_faq_from_redis():
    if redis_client.exists("cache_faq"):
        faq_data = redis_client.get("cache_faq")
        if faq_data:
            return json.loads(faq_data)
    return None


def get_faq_from_redis_keys():
    messages = []

    faq_keys = redis_client.keys("faq:*")

    if not faq_keys:
        return messages

    for key in faq_keys:
        question = key.replace('faq:', '')

        answer = redis_client.get(key)
        if answer:
            messages.append({"role": "user", "content": question})
            messages.append({"role": "assistant", "content": answer})

    return messages
