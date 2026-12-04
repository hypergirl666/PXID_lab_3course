import json
import os

os.makedirs("movies_json", exist_ok=True)

# 5 JSON-документов, каждый со своей структурой
docs = [
    {
        "movie_id": 1,
        "title": "Побег из Шоушенка",
        "director": "Фрэнк Дарабонт",
        "year": 1994,
        "genres": ["драма", "криминал"],
        "runtime_min": 142
    },
    {
        "movie_id": 2,
        "title": "Крёстный отец",
        "director": "Фрэнсис Форд Коппола",
        "year": 1972,
        "genres": ["драма", "криминал"]
    },
    {
        "movie_id": 3,
        "title": "Тёмный рыцарь",
        "director": "Кристофер Нолан",
        "year": 2008,
        "genres": ["боевик", "триллер", "криминал"]
    },
    {
        "movie_id": 4,
        "title": "Психо",
        "director": "Альфред Хичкок",
        "year": 1960,
        "format": "чёрно-белый",
        "runtime_min": 109
    },
    {
        "movie_id": 5,
        "title": "Сияние",
        "director": "Стэнли Кубрик",
        "year": 1980,
        "genres": ["ужасы", "триллер", "драма"],
        "based_on": "роман Стивена Кинга"
    }
]

for doc in docs:
    with open(f"movies_json/movie_{doc['movie_id']}.json", "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)


def load_all_docs(folder="movies_json"):
    result = []
    for fname in sorted(os.listdir(folder)):
        if fname.endswith(".json"):
            with open(os.path.join(folder, fname), encoding="utf-8") as f:
                result.append(json.load(f))
    return result


def search_by_director(director):
    """Поиск по полю director."""
    return [d for d in load_all_docs() if d.get("director") == director]


def search_with_genres():
    """Поиск фильмов, у которых есть поле genres."""
    return [d for d in load_all_docs() if "genres" in d]


print("=== Поиск по director = 'Кристофер Нолан' ===")
for d in search_by_director("Кристофер Нолан"):
    print(json.dumps(d, ensure_ascii=False, indent=2))

print("\n=== Фильмы с полем genres ===")
for d in search_with_genres():
    print(f"{d['movie_id']}: {d['title']} — {d['genres']}")