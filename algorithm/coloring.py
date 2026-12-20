def greedy_graph_coloring(adjacency, subject_order):
    """Greedy coloring for an undirected graph.

    subject_order is a list of subject IDs in the order to process.
    """
    color_map = {}
    for subject_id in subject_order:
        used_colors = {color_map.get(neighbor) for neighbor in adjacency.get(subject_id, []) if neighbor in color_map}
        used_colors.discard(None)
        color = 0
        while color in used_colors:
            color += 1
        color_map[subject_id] = color
    return color_map


def find_chromatic_number(adjacency, upper_bound, search_limit=100000):
    """Return the exact chromatic number, or None if bounded search is inconclusive."""
    if not adjacency:
        return 0

    vertices = list(adjacency)
    if not any(adjacency.values()):
        return 1

    attempts = 0

    def can_color(color_count):
        nonlocal attempts
        colors = {}

        def search():
            nonlocal attempts
            attempts += 1
            if attempts > search_limit:
                return None
            if len(colors) == len(vertices):
                return True

            uncolored = [vertex for vertex in vertices if vertex not in colors]
            vertex = max(
                uncolored,
                key=lambda item: (
                    len({colors[neighbor] for neighbor in adjacency.get(item, ()) if neighbor in colors}),
                    len(adjacency.get(item, ())),
                ),
            )
            unavailable = {
                colors[neighbor]
                for neighbor in adjacency.get(vertex, ())
                if neighbor in colors
            }
            used_colors = set(colors.values())
            color_limit = min(color_count, max(used_colors, default=-1) + 2)
            for color in range(color_limit):
                if color not in unavailable:
                    colors[vertex] = color
                    result = search()
                    if result is True:
                        return True
                    del colors[vertex]
                    if result is None:
                        return None
            return False

        return search()

    lower_bound = 2
    for candidate in range(lower_bound, upper_bound):
        result = can_color(candidate)
        if result is None:
            return None
        if result:
            return candidate
    return upper_bound
