import random

TITLES = [
    "Побег из Шоушенка", "Крёстный отец", "Тёмный рыцарь",
    "Криминальное чтиво", "Властелин колец: Возвращение короля",
    "Форрест Гамп", "Начало", "Матрица", "Бойцовский клуб",
    "Славные парни", "Интерстеллар", "Леон", "Семь",
    "Молчание ягнят", "Психо", "Назад в будущее", "Гладиатор",
    "Терминатор 2", "Чужой", "Сияние"
]

DIRECTORS = [
    "Фрэнк Дарабонт", "Фрэнсис Форд Коппола", "Кристофер Нолан",
    "Квентин Тарантино", "Питер Джексон", "Роберт Земекис",
    "Братья Вачовски", "Дэвид Финчер", "Мартин Скорсезе",
    "Люк Бессон", "Дэвид Линч", "Альфред Хичкок",
    "Ридли Скотт", "Джеймс Кэмерон", "Стэнли Кубрик"
]


def generate_movies_dataset(n):
    """Генерирует список из n записей фильмов."""
    dataset = []
    used_ids = set()
    for _ in range(n):
        while True:
            movie_id = random.randint(1, 500_000)
            if movie_id not in used_ids:
                used_ids.add(movie_id)
                break
        title = random.choice(TITLES) + " " + str(random.randint(1, 100))
        director = random.choice(DIRECTORS)
        year = random.randint(1920, 2024)
        dataset.append({
            "movie_id": movie_id,
            "title": title,
            "director": director,
            "year": year
        })
    return dataset