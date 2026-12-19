#Список смежности (словарь)
vertices = ["A", "B", "C", "D", "E", "F", "G"]
edges = [
    ("A", "B"),
    ("A", "C"),
    ("B", "D"),
    ("B", "E"),
    ("C", "E"),
    ("D", "F"),
    ("E", "F"),
    ("D", "B"),
]
graph = {v: [] for v in vertices}
for u, v in edges:
    graph[u].append(v)
print(graph)

#Матрица смежности
n = len(vertices)
matrix = [[0] * n for _ in range(n)]
for u, v in edges:
    i = vertices.index(u)
    j = vertices.index(v)
    matrix[i][j] = 1
print("   ", " ".join(vertices))
for i, row in enumerate(matrix):
    print(vertices[i], " ", " ".join(map(str, row)))