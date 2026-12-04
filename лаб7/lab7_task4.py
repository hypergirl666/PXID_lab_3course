"""Задание 4. Частичный индекс для частых выборок."""
from лаб7.lab7_common import create_db, show_plan, measure, db_size_kb

conn = create_db()
n_active = conn.execute("SELECT COUNT(*) FROM movies WHERE active = 1").fetchone()[0]
print(f"Активных фильмов: {n_active} из 50000")

Q_ACTIVE = "SELECT * FROM movies WHERE active = 1 AND title = 'Movie 777'"
Q_INACTIVE = "SELECT * FROM movies WHERE active = 0 AND title = 'Movie 777'"

print("\n=== До создания частичного индекса ===")
print("Запрос по активным:")
show_plan(conn, Q_ACTIVE)
t0, _, s0 = measure(conn, Q_ACTIVE)
print(f"   время: {t0:.3f} мс, шагов VM: {s0}")

size_before = db_size_kb()
conn.execute("CREATE INDEX idx_active_movies ON movies (title) WHERE active = 1")
conn.commit()
size_partial = db_size_kb() - size_before
print("\n=== Создан частичный индекс idx_active_movies ON movies (title) WHERE active = 1 ===")

print("\nЗапрос по активным (active = 1):")
show_plan(conn, Q_ACTIVE)
t1, _, s1 = measure(conn, Q_ACTIVE)
print(f"   время: {t1:.3f} мс, шагов VM: {s1}")

print("\nЗапрос по неактивным (active = 0):")
show_plan(conn, Q_INACTIVE)
t2, _, s2 = measure(conn, Q_INACTIVE)
print(f"   время: {t2:.3f} мс, шагов VM: {s2}")

print(f"\nУскорение запроса по активным: в {t0 / t1:.0f} раз")

print("\n=== Размер индекса ===")
conn.execute("DROP INDEX idx_active_movies")
conn.execute("VACUUM")
size_base = db_size_kb()
conn.execute("CREATE INDEX idx_full_title ON movies (title)")
conn.commit()
size_full = db_size_kb() - size_base
print(f"Частичный индекс: примерно {size_partial:.0f} КБ")
print(f"Обычный индекс по title: примерно {size_full:.0f} КБ")
