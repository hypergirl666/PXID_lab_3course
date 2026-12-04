"""Общий модуль лабораторной работы №7: создание и заполнение таблицы movies."""
import os
import random
import sqlite3
import time

DB_FILE = "movies.db"
N_ROWS = 50000

DIRECTORS = [
    "Nolan", "Tarantino", "Scott", "Spielberg", "Cameron", "Fincher",
    "Villeneuve", "Scorsese", "Kubrick", "Hitchcock", "Coppola", "Lynch",
    "Burton", "Jackson", "Anderson", "Zemeckis", "Eastwood", "Lucas",
    "Wright", "Miyazaki", "Bong", "Kurosawa", "Ritchie", "Aronofsky",
    "Reeves", "Gerwig", "Waititi", "Cuaron", "Inarritu", "del Toro",
]
GENRES = ["Fantasy", "Sci-Fi", "Drama", "Comedy", "Thriller", "Horror",
          "Action", "Animation", "Romance", "Documentary"]


def create_db(n_rows=N_ROWS, seed=42):
    """Создаёт новую базу movies.db и заполняет таблицу movies тестовыми данными."""
    if os.path.exists(DB_FILE):
        os.remove(DB_FILE)
    conn = sqlite3.connect(DB_FILE)
    conn.execute("""
        CREATE TABLE movies (
            movie_id INTEGER PRIMARY KEY AUTOINCREMENT,
            title    VARCHAR(255) NOT NULL,
            director VARCHAR(100) NOT NULL,
            genre    VARCHAR(50),
            year     INT,
            duration INT,
            price    DECIMAL(10, 2),
            active   BOOLEAN DEFAULT 1
        )
    """)
    random.seed(seed)
    rows = []
    for i in range(1, n_rows + 1):
        rows.append((
            f"Movie {i}",
            random.choice(DIRECTORS),
            random.choice(GENRES),
            random.randint(1960, 2024),
            random.randint(70, 210),
            round(random.uniform(3, 25), 2),
            1 if random.random() < 0.8 else 0,
        ))
    conn.executemany(
        "INSERT INTO movies (title, director, genre, year, duration, price, active) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)", rows)
    conn.commit()
    return conn


def show_plan(conn, sql, params=()):
    """Печатает план выполнения запроса (аналог EXPLAIN)."""
    for row in conn.execute("EXPLAIN QUERY PLAN " + sql, params):
        print("   план:", row[3])


def measure(conn, sql, params=(), repeats=30):
    """Возвращает (среднее время в мс, число строк в результате, число шагов VM SQLite)."""
    conn.execute(sql, params).fetchall()           # прогрев кэша
    start = time.perf_counter()
    for _ in range(repeats):
        rows = conn.execute(sql, params).fetchall()
    avg_ms = (time.perf_counter() - start) / repeats * 1000

    steps = [0]

    def counter():
        steps[0] += 1
        return 0

    conn.set_progress_handler(counter, 1)           # считаем шаги виртуальной машины
    conn.execute(sql, params).fetchall()
    conn.set_progress_handler(None, 1)
    return avg_ms, len(rows), steps[0]


def db_size_kb():
    return os.path.getsize(DB_FILE) / 1024


if __name__ == "__main__":
    c = create_db()
    n = c.execute("SELECT COUNT(*) FROM movies").fetchone()[0]
    print(f"Таблица movies создана, строк: {n}")
    print(f"Размер файла базы: {db_size_kb():.0f} КБ")
    print("Первые 3 строки:")
    for r in c.execute("SELECT * FROM movies LIMIT 3"):
        print("  ", r)
