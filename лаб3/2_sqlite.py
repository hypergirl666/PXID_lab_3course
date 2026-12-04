import sqlite3

conn = sqlite3.connect("cinema.db")
cur = conn.cursor()

cur.executescript("""
CREATE TABLE IF NOT EXISTS directors (
    director_id INTEGER PRIMARY KEY,
    name        TEXT NOT NULL,
    birth_year  INTEGER
);

CREATE TABLE IF NOT EXISTS movies (
    movie_id    INTEGER PRIMARY KEY,
    title       TEXT NOT NULL,
    director_id INTEGER NOT NULL,
    year        INTEGER,
    FOREIGN KEY (director_id) REFERENCES directors(director_id)
);

DELETE FROM movies;
DELETE FROM directors;

INSERT INTO directors (director_id, name, birth_year) VALUES
    (1, 'Фрэнк Дарабонт', 1959),
    (2, 'Фрэнсис Форд Коппола', 1939),
    (3, 'Кристофер Нолан', 1970),
    (4, 'Альфред Хичкок', 1899),
    (5, 'Стэнли Кубрик', 1928);

INSERT INTO movies (movie_id, title, director_id, year) VALUES
    (1, 'Побег из Шоушенка', 1, 1994),
    (2, 'Крёстный отец', 2, 1972),
    (3, 'Тёмный рыцарь', 3, 2008),
    (4, 'Психо', 4, 1960),
    (5, 'Сияние', 5, 1980);
""")

print("=== Таблица directors ===")
for row in cur.execute("SELECT * FROM directors"):
    print(row)

print("\n=== Таблица movies ===")
for row in cur.execute("SELECT * FROM movies"):
    print(row)

print("\n=== Фильмы режиссёров, родившихся до 1950 года (JOIN) ===")
query = """
SELECT m.movie_id, m.title, m.year, d.name, d.birth_year
FROM movies m
JOIN directors d ON m.director_id = d.director_id
WHERE d.birth_year < 1950
ORDER BY d.birth_year;
"""
for row in cur.execute(query):
    print(row)

conn.commit()
conn.close()