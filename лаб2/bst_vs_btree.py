from data_generator import generate_anime_dataset
import random
import time


# ============ Структура A: BST без балансировки ============

class BSTNode:
    __slots__ = ("key", "value", "left", "right")
    
    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.left = None
        self.right = None


class UnbalancedBST:
    """Бинарное дерево поиска без балансировки."""
    
    def __init__(self):
        self.root = None
        self._depth = 0
    
    def insert(self, key, value):
        if self.root is None:
            self.root = BSTNode(key, value)
            return
        current = self.root
        while True:
            if key < current.key:
                if current.left is None:
                    current.left = BSTNode(key, value)
                    return
                current = current.left
            elif key > current.key:
                if current.right is None:
                    current.right = BSTNode(key, value)
                    return
                current = current.right
            else:
                current.value = value
                return
    
    def search(self, key):
        current = self.root
        while current is not None:
            if key == current.key:
                return current.value
            elif key < current.key:
                current = current.left
            else:
                current = current.right
        return None
    
    def max_depth(self):
        """Максимальная глубина дерева (итеративно)."""
        if self.root is None:
            return 0
        max_d = 0
        stack = [(self.root, 1)]
        while stack:
            node, depth = stack.pop()
            if depth > max_d:
                max_d = depth
            if node.left:
                stack.append((node.left, depth + 1))
            if node.right:
                stack.append((node.right, depth + 1))
        return max_d


# ============ Структура B: B-дерево порядка 3 ============

class BTreeNode:
    __slots__ = ("keys", "values", "children", "leaf")
    
    def __init__(self, leaf=True):
        self.keys = []
        self.values = []
        self.children = []
        self.leaf = leaf


class BTree:
    """B-дерево порядка 3 (t = 3, максимум 2*t-1 = 5 ключей)."""
    
    def __init__(self, t=3):
        self.t = t
        self.root = BTreeNode(leaf=True)
    
    def search(self, key, node=None):
        if node is None:
            node = self.root
        i = 0
        while i < len(node.keys) and key > node.keys[i]:
            i += 1
        if i < len(node.keys) and key == node.keys[i]:
            return node.values[i]
        if node.leaf:
            return None
        return self.search(key, node.children[i])
    
    def insert(self, key, value):
        root = self.root
        if len(root.keys) == 2 * self.t - 1:
            new_root = BTreeNode(leaf=False)
            new_root.children.append(self.root)
            self._split_child(new_root, 0)
            self.root = new_root
            self._insert_non_full(new_root, key, value)
        else:
            self._insert_non_full(root, key, value)
    
    def _split_child(self, parent, i):
        t = self.t
        child = parent.children[i]
        new_node = BTreeNode(leaf=child.leaf)
        
        mid = t - 1
        mid_key = child.keys[mid]
        mid_val = child.values[mid]
        
        new_node.keys = child.keys[mid + 1:]
        new_node.values = child.values[mid + 1:]
        child.keys = child.keys[:mid]
        child.values = child.values[:mid]
        
        if not child.leaf:
            new_node.children = child.children[t:]
            child.children = child.children[:t]
        
        parent.keys.insert(i, mid_key)
        parent.values.insert(i, mid_val)
        parent.children.insert(i + 1, new_node)
    
    def _insert_non_full(self, node, key, value):
        i = len(node.keys) - 1
        if node.leaf:
            node.keys.append(None)
            node.values.append(None)
            while i >= 0 and key < node.keys[i]:
                node.keys[i + 1] = node.keys[i]
                node.values[i + 1] = node.values[i]
                i -= 1
            node.keys[i + 1] = key
            node.values[i + 1] = value
        else:
            while i >= 0 and key < node.keys[i]:
                i -= 1
            i += 1
            if len(node.children[i].keys) == 2 * self.t - 1:
                self._split_child(node, i)
                if key > node.keys[i]:
                    i += 1
            self._insert_non_full(node.children[i], key, value)
    
    def max_depth(self):
        """Глубина B-дерева (все листья на одном уровне)."""
        depth = 1
        node = self.root
        while not node.leaf:
            depth += 1
            node = node.children[0]
        return depth


# ============ Эксперимент ============

def run_tree_experiment(sizes, num_queries=10_000):
    results = []
    for n in sizes:
        print(f"\n=== Размер: {n} записей ===")
        
        # Генерируем данные
        dataset = generate_anime_dataset(n)
        # Сортируем по anime_id по возрастанию (для вырождения BST)
        sorted_data = sorted(dataset, key=lambda x: x["anime_id"])
        sorted_ids = [rec["anime_id"] for rec in sorted_data]
        
        # Запросы — случайные из существующих
        query_ids = [random.choice(sorted_ids) for _ in range(num_queries)]
        
        # --- Структура A: вырожденный BST ---
        bst = UnbalancedBST()
        start = time.perf_counter()
        for rec in sorted_data:
            bst.insert(rec["anime_id"], rec)
        bst_build_time = time.perf_counter() - start
        
        start = time.perf_counter()
        for qid in query_ids:
            bst.search(qid)
        bst_search_time = time.perf_counter() - start
        bst_depth = bst.max_depth()
        
        # --- Структура B: B-дерево ---
        btree = BTree(t=3)
        start = time.perf_counter()
        for rec in sorted_data:
            btree.insert(rec["anime_id"], rec)
        btree_build_time = time.perf_counter() - start
        
        start = time.perf_counter()
        for qid in query_ids:
            btree.search(qid)
        btree_search_time = time.perf_counter() - start
        btree_depth = btree.max_depth()
        
        results.append({
            "n": n,
            "bst_depth": bst_depth,
            "btree_depth": btree_depth,
            "bst_search_time": bst_search_time,
            "btree_search_time": btree_search_time,
            "bst_build_time": bst_build_time,
            "btree_build_time": btree_build_time
        })
        
        print(f"  BST:  глубина={bst_depth}, поиск={bst_search_time:.4f} сек, построение={bst_build_time:.4f} сек")
        print(f"  B-дерево: глубина={btree_depth}, поиск={btree_search_time:.4f} сек, построение={btree_build_time:.4f} сек")
    
    return results


if __name__ == "__main__":
    sizes = [1_000, 10_000, 100_000]
    tree_results = run_tree_experiment(sizes)