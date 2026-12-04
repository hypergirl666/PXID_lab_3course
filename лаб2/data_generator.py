import random

TITLES = [
    "Naruto", "One Piece", "Attack on Titan", "Death Note", "Fullmetal Alchemist",
    "Sword Art Online", "Tokyo Ghoul", "Demon Slayer", "My Hero Academia", "Hunter x Hunter",
    "Dragon Ball Z", "Bleach", "Fairy Tail", "Steins;Gate", "Code Geass",
    "Cowboy Bebop", "Evangelion", "Gintama", "Haikyuu!!", "Violet Evergarden",
    "Re:Zero", "Konosuba", "Overlord", "Mob Psycho 100", "One Punch Man",
    "Spirited Away", "Your Name", "A Silent Voice", "Princess Mononoke", "Weathering with You"
]

GENRES = [
    "Action", "Adventure", "Comedy", "Drama", "Fantasy",
    "Horror", "Mystery", "Romance", "Sci-Fi", "Slice of Life",
    "Sports", "Supernatural", "Thriller", "Mecha", "Isekai"
]


def generate_anime_dataset(n):
    """Генерирует список из n записей аниме."""
    dataset = []
    used_ids = set()
    for _ in range(n):
        while True:
            anime_id = random.randint(1, 1_000_000)
            if anime_id not in used_ids:
                used_ids.add(anime_id)
                break
        title = random.choice(TITLES) + " " + str(random.randint(1, 100))
        genre = random.choice(GENRES)
        year = random.randint(1960, 2024)
        dataset.append({
            "anime_id": anime_id,
            "title": title,
            "genre": genre,
            "year": year
        })
    return dataset