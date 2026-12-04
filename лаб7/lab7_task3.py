"""Задание 3. Уникальный индекс и ограничения целостности."""
import sqlite3
from лаб7.lab7_common import create_db, show_plan, measure

conn = create_db()

print("=== 1. Добавляем поле imdb_id и заполняем его ===")
conn.execute("ALTER TABLE movies ADD COLUMN imdb_id VARCHAR(20)")
conn.execute("UPDATE movies SET imdb_id = 'IMDB-' || movie_id")
conn.commit()
print("   поле добавлено и заполнено")

print("\n=== 2. Специально создаём дубли и пробуем построить уникальный индекс ===")
conn.execute("UPDATE movies SET imdb_id = 'IMDB-1' WHERE movie_id IN (2, 3)")
try:
    conn.execute("CREATE UNIQUE INDEX idx_movies_imdb ON movies (imdb_id)")
except sqlite3.IntegrityError as e:
    print("   ОШИБКА СУБД:", e)

print("\n=== 3. Убираем дубли и создаём уникальный индекс ===")
conn.execute("UPDATE movies SET imdb_id = 'IMDB-' || movie_id WHERE movie_id IN (2, 3)")
SQL = "SELECT * FROM movies WHERE imdb_id = 'IMDB-123'"
print("План ДО создания индекса:")
show_plan(conn, SQL)
t1, _, s1 = measure(conn, SQL)
print(f"   время: {t1:.3f} мс, шагов VM: {s1}")

conn.execute("CREATE UNIQUE INDEX idx_movies_imdb ON movies (imdb_id)")
conn.commit()
print("   индекс idx_movies_imdb создан")

print("\n=== 4. Пытаемся вставить дубликат ===")
try:
    conn.execute(
        "INSERT INTO movies (title, director, genre, year, duration, price, imdb_id) "
        "VALUES ('Duplicate', 'Nolan', 'Drama', 2020, 100, 10, 'IMDB-100')")
except sqlite3.IntegrityError as e:
    print("   ОШИБКА СУБД:", e)

print("\n=== 5. План и время ПОСЛЕ создания индекса ===")
show_plan(conn, SQL)
t2, rows, s2 = measure(conn, SQL)
print(f"   время: {t2:.3f} мс, строк в результате: {rows}, шагов VM: {s2}")
print(f"Ускорение: в {t1 / t2:.1f} раз")
