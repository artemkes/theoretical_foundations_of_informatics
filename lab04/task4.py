from collections import deque
graph = {
    "A": ["B", "C"],
    "B": ["D", "E"],
    "C": ["E"],
    "D": ["F", "B"],
    "E": ["F"],
    "F": [],
    "G": [],
}

def shortest_path(graph, start, end): #Возвращает кратчайший путь (список вершин) от start до end или None, если пути нет.
    if start not in graph or end not in graph:
        return None
    if start == end:
        return [start]
    visited = {start}
    queue = deque([(start, [start])])
    while queue:
        node, path = queue.popleft()
        for neighbor in graph.get(node, []):
            if neighbor in visited:
                continue
            new_path = path + [neighbor]
            if neighbor == end:
                return new_path
            visited.add(neighbor)
            queue.append((neighbor, new_path))
    return None

path_af = shortest_path(graph, "A", "F")
path_ag = shortest_path(graph, "A", "G")
path_fa = shortest_path(graph, "F", "A")

print("A -> F:", path_af)
if path_af:
    print("Количество переходов:", len(path_af) - 1)

print("A -> G:", path_ag)
print("F -> A:", path_fa)
