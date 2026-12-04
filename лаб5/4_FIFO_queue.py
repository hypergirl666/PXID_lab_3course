import json
import redis

r = redis.Redis(host="localhost", port=6379, decode_responses=True)
queue = "film_requests:queue"

requests = [
    {"viewer_id": 101, "film_id": 1001, "requested_at": "2025-10-01T10:01:00"},
    {"viewer_id": 205, "film_id": 1003, "requested_at": "2025-10-01T10:02:00"},
]

for req in requests:
    r.rpush(queue, json.dumps(req, ensure_ascii=False))

while r.llen(queue) > 0:
    item = r.lpop(queue)
    print("Обработана заявка:", json.loads(item))

print("Длина очереди:", r.llen(queue))