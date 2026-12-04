"""Задание 1. Базовый индекс и оценка выигрыша."""
from лаб7.lab7_common import create_db, show_plan, measure

conn = create_db()
SQL = "SELECT * FROM movies WHERE director = 'Nolan'"

print("=== Запрос БЕЗ индекса ===")
show_plan(conn, SQL)
t1, rows1, steps1 = measure(conn, SQL)
print(f"   время: {t1:.3f} мс, строк в результате: {rows1}, шагов VM: {steps1}")

print("\n=== Создаём индекс idx_movies_director ===")
conn.execute("CREATE INDEX idx_movies_director ON movies (director)")
conn.commit()

print("\n=== Запрос С индексом ===")
show_plan(conn, SQL)
t2, rows2, steps2 = measure(conn, SQL)
print(f"   время: {t2:.3f} мс, строк в результате: {rows2}, шагов VM: {steps2}")

print("\n=== Сравнение ===")
print(f"Время: {t1:.3f} мс -> {t2:.3f} мс (быстрее в {t1 / t2:.1f} раз)")
print(f"Шагов VM: {steps1} -> {steps2} (меньше в {steps1 / steps2:.1f} раз)")
