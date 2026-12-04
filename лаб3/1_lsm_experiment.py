from data_generator import generate_movies_dataset
import random
import time
import bisect


# Хранилище А: отсортированный массив (симуляция B-дерева)

class SortedArrayStore:
    """Отсортированный массив: вставка с перезаписью и сдвигом — O(n)."""

    def __init__(self):
        self.keys = []
        self.values = []

    def insert(self, key, value):
        idx = bisect.bisect_left(self.keys, key)
        if idx < len(self.keys) and self.keys[idx] == key:
            self.values[idx] = value
        else:
            self.keys.insert(idx, key)
            self.values.insert(idx, value)

    def search(self, key):
        idx = bisect.bisect_left(self.keys, key)
        if idx < len(self.keys) and self.keys[idx] == key:
            return self.values[idx]
        return None

    def delete(self, key):
        idx = bisect.bisect_left(self.keys, key)
        if idx < len(self.keys) and self.keys[idx] == key:
            del self.keys[idx]
            del self.values[idx]
            return True
        return False


# Хранилище В: упрощённое LSM-дерево

class LSMTree:
    """Упрощённое LSM-дерево: memtable + SSTables (списки на «диске»)."""

    def __init__(self, memtable_limit=1000):
        self.memtable_limit = memtable_limit
        self.memtable = {}          # активный буфер в памяти
        self.sstables = []          # список «SSTable» — отсортированных списков
        self.tombstones = set()     # удалённые ключи (tombstone)

    def _flush(self):
        """Сбрасывает memtable в новый SSTable (отсортированный список)."""
        items = sorted(self.memtable.items())
        self.sstables.append(items)
        self.memtable = {}

    def insert(self, key, value):
        self.memtable[key] = value
        self.tombstones.discard(key)
        if len(self.memtable) >= self.memtable_limit:
            self._flush()

    def delete(self, key):
        # Удаление в LSM — запись tombstone
        self.memtable[key] = None
        self.tombstones.add(key)
        if len(self.memtable) >= self.memtable_limit:
            self._flush()

    def search(self, key):
        # 1. Проверяем memtable (самые свежие данные)
        if key in self.memtable:
            val = self.memtable[key]
            return None if val is None else val
        # 2. Проверяем SSTables от новых к старым
        for sstable in reversed(self.sstables):
            idx = bisect.bisect_left(sstable, key, key=lambda pair: pair[0])
            if idx < len(sstable) and sstable[idx][0] == key:
                val = sstable[idx][1]
                return None if val is None else val
        return None


# Эксперимент

def run_experiment(sizes, num_queries=10_000, num_deletes=5_000):
    results = []
    for n in sizes:
        print(f"\n=== Размер: {n} записей ===")
        dataset = generate_movies_dataset(n)
        ids = [rec["movie_id"] for rec in dataset]

        # Хранилище А: отсортированный массив
        arr_store = SortedArrayStore()
        start = time.perf_counter()
        for rec in dataset:
            arr_store.insert(rec["movie_id"], rec)
        arr_insert_time = time.perf_counter() - start

        # Хранилище В: LSM-дерево
        lsm = LSMTree(memtable_limit=1000)
        start = time.perf_counter()
        for rec in dataset:
            lsm.insert(rec["movie_id"], rec)
        lsm_insert_time = time.perf_counter() - start

        # Поиск
        query_ids = [random.choice(ids) for _ in range(num_queries)]

        start = time.perf_counter()
        for qid in query_ids:
            arr_store.search(qid)
        arr_search_time = time.perf_counter() - start

        start = time.perf_counter()
        for qid in query_ids:
            lsm.search(qid)
        lsm_search_time = time.perf_counter() - start

        # Удаление
        del_ids = random.sample(ids, min(num_deletes, len(ids)))

        start = time.perf_counter()
        for did in del_ids:
            arr_store.delete(did)
        arr_delete_time = time.perf_counter() - start

        start = time.perf_counter()
        for did in del_ids:
            lsm.delete(did)
        lsm_delete_time = time.perf_counter() - start

        results.append({
            "n": n,
            "arr_insert": arr_insert_time,
            "lsm_insert": lsm_insert_time,
            "arr_search": arr_search_time,
            "lsm_search": lsm_search_time,
            "arr_delete": arr_delete_time,
            "lsm_delete": lsm_delete_time,
        })

        print(f" Вставка:  массив={arr_insert_time:.4f} сек, LSM={lsm_insert_time:.4f} сек")
        print(f" Поиск:    массив={arr_search_time:.4f} сек, LSM={lsm_search_time:.4f} сек")
        print(f" Удаление: массив={arr_delete_time:.4f} сек, LSM={lsm_delete_time:.4f} сек")

    return results


if __name__ == "__main__":
    sizes = [10_000, 30_000, 50_000]
    results = run_experiment(sizes)