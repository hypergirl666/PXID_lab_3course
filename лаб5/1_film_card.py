import json
import redis

r = redis.Redis(host="localhost", port=6379, decode_responses=True)

film_id = "1001"
key = f"film:{film_id}"

film = {
    "title": "Интерстеллар",
    "director": "Нолан К.",
    "year": 2014,
    "available": True,
    "location": "A-12",
}

r.set(key, json.dumps(film, ensure_ascii=False))
print("GET:", r.get(key))

film["available"] = False
r.set(key, json.dumps(film, ensure_ascii=False))

test_key = "film:9001"
r.set(test_key, json.dumps({"title": "Тестовый фильм"}, ensure_ascii=False), ex=3600)
print("TTL:", r.ttl(test_key))

r.delete(test_key)
print("EXISTS после DEL:", r.exists(test_key))