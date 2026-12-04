import json
import time
import redis

r = redis.Redis(host="localhost", port=6379, decode_responses=True)

def create_session(token: str, viewer: dict, ttl: int = 1800):
    r.set(f"session:{token}", json.dumps(viewer, ensure_ascii=False), ex=ttl)

def get_session(token: str):
    data = r.get(f"session:{token}")
    return json.loads(data) if data is not None else None

viewer = {
    "viewer_id": 101,
    "name": "Иванов И.И.",
    "role": "viewer",
    "login_time": "2025-10-01T10:00:00",
}

create_session("abc123", viewer)
print("Сессия:", get_session("abc123"))
print("TTL:", r.ttl("session:abc123"))

# демонстрация истечения TTL на коротком примере
create_session("short", viewer, ttl=2)
time.sleep(3)
print("После TTL:", get_session("short"))

print("Несуществующая сессия:", get_session("xyz"))