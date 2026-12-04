import random
import time

# ---------- Генерация данных (аниме) ----------
def generate_data(n_anime, n_studios=500, seed=42):
    random.seed(seed)
    studios = [(i, f"Studio_{i}", f"Country_{i%20}", random.randint(1960, 2005))
               for i in range(1, n_studios + 1)]
    genres = ["Fantasy", "Sci-Fi", "Detective", "Slice of Life", "Mecha"]
    anime = [(i, f"Anime_{i}", random.randint(1, n_studios),
              random.choice(genres), random.randint(1980, 2023), random.randint(1, 200))
             for i in range(1, n_anime + 1)]
    return anime, studios

# ---------- Nested Loops ----------
def nested_loops(anime, studios):
    result = []
    comparisons = 0
    for a in anime:
        for s in studios:
            comparisons += 1
            if a[2] == s[0]:
                result.append((a[0], a[1], s[1]))
    return result, comparisons

# ---------- Block Nested Loops ----------
def block_nested_loops(anime, studios, M=10, page_size=100):
    result = []
    buffer_size = M * page_size
    for i in range(0, len(studios), buffer_size):
        block = studios[i:i + buffer_size]
        for a in anime:
            for s in block:
                if a[2] == s[0]:
                    result.append((a[0], a[1], s[1]))
    return result

# ---------- Index Nested Loops ----------
def index_nested_loops(anime, studios):
    index = {}
    for s in studios:
        index.setdefault(s[0], []).append(s)
    result = []
    for a in anime:
        for s in index.get(a[2], []):
            result.append((a[0], a[1], s[1]))
    return result

# ---------- Sort-Merge Join ----------
def sort_merge_join(anime, studios):
    anime_sorted = sorted(anime, key=lambda x: x[2])
    studios_sorted = sorted(studios, key=lambda x: x[0])
    result = []
    i = j = 0
    while i < len(anime_sorted) and j < len(studios_sorted):
        if anime_sorted[i][2] == studios_sorted[j][0]:
            # обработка дубликатов
            k = j
            while k < len(studios_sorted) and studios_sorted[k][0] == anime_sorted[i][2]:
                result.append((anime_sorted[i][0], anime_sorted[i][1], studios_sorted[k][1]))
                k += 1
            i += 1
        elif anime_sorted[i][2] < studios_sorted[j][0]:
            i += 1
        else:
            j += 1
    return result

# ---------- Замеры ----------
anime_small, studios = generate_data(1000)
anime_large, _ = generate_data(50000)

for name, anime in [("малый", anime_small), ("большой", anime_large)]:
    t0 = time.time(); r, c = nested_loops(anime, studios); t1 = time.time()
    print(f"Nested Loops ({name}): {t1-t0:.3f} c, сравнений: {c}")
    t0 = time.time(); block_nested_loops(anime, studios); t1 = time.time()
    print(f"Block Nested Loops ({name}): {t1-t0:.3f} c")
    t0 = time.time(); index_nested_loops(anime, studios); t1 = time.time()
    print(f"Index Nested Loops ({name}): {t1-t0:.3f} c")
    t0 = time.time(); sort_merge_join(anime, studios); t1 = time.time()
    print(f"Sort-Merge Join ({name}): {t1-t0:.3f} c")