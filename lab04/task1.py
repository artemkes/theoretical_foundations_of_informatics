tree = {
    "Предприятие": ["Производство", "Снабжение", "Финансы"],
    "Производство": ["Цех №1", "Цех №2"],
    "Цех №1": ["Участок сборки"],
    "Снабжение": ["Склад сырья"],
    "Финансы": ["Бухгалтерия"],
    "Цех №2": [],
    "Участок сборки": [],
    "Склад сырья": [],
    "Бухгалтерия": [],
}


def get_leaves(tree, node="Предприятие"): #Рекурсивно возвращает список листьев — подразделений без подчиненных
    children = tree.get(node, [])
    if not children:
        return [node]
    leaves = []
    for child in children:
        leaves.extend(get_leaves(tree, child))
    return leaves


def tree_height(tree, node="Предприятие"): #Рекурсивный поиск высоты
    children = tree.get(node, [])
    if not children:
        return 0
    return 1 + max(tree_height(tree, child) for child in children)


def find_path(tree, root, target): #Возвращает путь от root до target или None, если target отсутствует
    if root == target:
        return [root]
    for child in tree.get(root, []):
        path = find_path(tree, child, target)
        if path is not None:
            return [root] + path
    return None


leaves = get_leaves(tree)
height = tree_height(tree)
path = find_path(tree, "Предприятие", "Участок сборки")

print("Листья:", leaves)
print("Высота дерева:", height)
print("Путь до «Участок сборки»:", path)