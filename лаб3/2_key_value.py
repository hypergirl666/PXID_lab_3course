import json


class KVStore:
    def __init__(self):
        self.data = {}

    def put(self, key, value):
        self.data[str(key)] = value

    def get(self, key):
        return self.data.get(str(key))

    def delete(self, key):
        return self.data.pop(str(key), None)

    def save_to_file(self, path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

    def load_from_file(self, path):
        with open(path, encoding="utf-8") as f:
            self.data = json.load(f)


kv = KVStore()

movies = [
    (1, {"title": "Побег из Шоушенка", "director": "Фрэнк Дарабонт", "year": 1994}),
    (2, {"title": "Крёстный отец", "director": "Фрэнсис Форд Коппола", "year": 1972}),
    (3, {"title": "Тёмный рыцарь", "director": "Кристофер Нолан", "year": 2008}),
    (4, {"title": "Психо", "director": "Альфред Хичкок", "year": 1960}),
    (5, {"title": "Сияние", "director": "Стэнли Кубрик", "year": 1980}),
]

for movie_id, rec in movies:
    kv.put(movie_id, rec)

kv.save_to_file("kv_movies.json")
print("Сохранено в файл. Содержимое:", json.dumps(kv.data, ensure_ascii=False, indent=2))

# Новый экземпляр — загрузка из файла
kv2 = KVStore()
kv2.load_from_file("kv_movies.json")

print("\nЗагружено из файла:", json.dumps(kv2.data, ensure_ascii=False, indent=2))

print("\nПоиск по ключу 3:")
print(kv2.get(3))

print("\nУдаление ключа 2, затем поиск:")
kv2.delete(2)
print(kv2.get(2))
print("Оставшиеся ключи:", sorted(kv2.data.keys()))