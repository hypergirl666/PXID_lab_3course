import redis

r = redis.Redis(host="localhost", port=6379, decode_responses=True)
lock_key = "lock:film:1001"

def acquire(key: str, owner: str, ttl: int = 30) -> bool:
    return bool(r.set(key, owner, nx=True, ex=ttl))

print("user1:", acquire(lock_key, "user1"))
print("user2:", acquire(lock_key, "user2"))
print("Владелец:", r.get(lock_key))

r.delete(lock_key)
print("user2 после снятия:", acquire(lock_key, "user2"))