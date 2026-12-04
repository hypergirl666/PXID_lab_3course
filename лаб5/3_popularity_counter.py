import redis

r = redis.Redis(host="localhost", port=6379, decode_responses=True)

key = "popular_films:2025-10"
views = {
    "1001": 3,
    "1002": 2,
    "1003": 5,
}

for film_id, cnt in views.items():
    for _ in range(cnt):
        r.zincrby(key, 1, film_id)

top = r.zrange(key, 0, 2, desc=True, withscores=True)
for film_id, score in top:
    print(film_id, int(score))