"""Актуальный вопрос: почему нельзя создавать индекс на каждый столбец?"""
import time
from lab7_common import create_db, db_size_kb

INSERT = ("INSERT INTO movies (title, director, genre, year, duration, price, active) "
          "VALUES (?, ?, ?, ?, ?, ?, ?)")
NEW_ROWS = [(f"New Movie {n}", f"Director {n % 100}", f"Genre {n % 10}",
             2000 + n % 20, 100, 9.99, 1) for n in range(1, 10001)]


def insert_time(conn):
    start = time.perf_counter()
    conn.executemany(INSERT, NEW_ROWS)
    conn.commit()
    return time.perf_counter() - start


conn = create_db()
size0 = db_size_kb()
t_without = insert_time(conn)
print(f"Вставка 10 000 строк БЕЗ индексов: {t_without:.3f} с")
conn.close()          # закрываем базу, иначе в Windows её нельзя пересоздать

conn = create_db()
for col in ("director", "year", "genre", "active"):
    conn.execute(f"CREATE INDEX idx_movies_{col} ON movies ({col})")
conn.commit()
size1 = db_size_kb()
t_with = insert_time(conn)
print(f"Вставка 10 000 строк с 4 индексами: {t_with:.3f} с")
print(f"Вставка замедлилась в {t_with / t_without:.1f} раз")
print(f"Размер базы: без индексов {size0:.0f} КБ, с 4 индексами {size1:.0f} КБ")
