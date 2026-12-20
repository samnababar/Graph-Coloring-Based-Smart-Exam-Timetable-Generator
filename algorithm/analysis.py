from algorithm.coloring import find_chromatic_number, greedy_graph_coloring
from algorithm.graph import build_conflict_graph, get_conflict_pairs


def build_mathematical_analysis(subjects, students, enrollments):
    """Build the live graph, coloring, matrix, relations, and set operations."""
    adjacency = build_conflict_graph(subjects, enrollments)
    subject_by_id = {subject["id"]: subject for subject in subjects}
    student_by_id = {student["id"]: student for student in students}
    order = sorted(
        adjacency,
        key=lambda subject_id: (
            -len(adjacency[subject_id]),
            subject_by_id[subject_id]["code"],
        ),
    )
    colors = greedy_graph_coloring(adjacency, order)
    color_count = len(set(colors.values()))
    chromatic_number = find_chromatic_number(adjacency, color_count)

    edges = []
    pairs = get_conflict_pairs(subjects, enrollments)
    conflicts_by_subject = {subject_id: [] for subject_id in adjacency}
    enrollments_by_subject = {subject_id: set() for subject_id in adjacency}
    for enrollment in enrollments:
        enrollments_by_subject.setdefault(enrollment["subject_id"], set()).add(enrollment["student_id"])

    for left_id, right_id in pairs:
        shared_ids = enrollments_by_subject[left_id] & enrollments_by_subject[right_id]
        shared_students = sorted(
            student_by_id[student_id]["student_id"]
            for student_id in shared_ids
            if student_id in student_by_id
        )
        edge = {
            "source": left_id,
            "target": right_id,
            "source_code": subject_by_id[left_id]["code"],
            "target_code": subject_by_id[right_id]["code"],
            "source_name": subject_by_id[left_id]["name"],
            "target_name": subject_by_id[right_id]["name"],
            "shared_students": shared_students,
        }
        edges.append(edge)
        conflicts_by_subject[left_id].append(
            f"{edge['target_code']} (shared: {', '.join(shared_students)})"
        )
        conflicts_by_subject[right_id].append(
            f"{edge['source_code']} (shared: {', '.join(shared_students)})"
        )

    matrix = [
        {
            "subject": subject,
            "values": [
                1 if other["id"] in adjacency[subject["id"]] else 0
                for other in subjects
            ],
        }
        for subject in subjects
    ]

    students_by_subject = {subject["id"]: set() for subject in subjects}
    for enrollment in enrollments:
        if enrollment["subject_id"] in students_by_subject and enrollment["student_id"] in student_by_id:
            students_by_subject[enrollment["subject_id"]].add(
                student_by_id[enrollment["student_id"]]["student_id"]
            )

    relation_pairs = [
        {
            "student_id": student_by_id[item["student_id"]]["student_id"],
            "subject_id": subject_by_id[item["subject_id"]]["code"],
        }
        for item in enrollments
        if item["student_id"] in student_by_id and item["subject_id"] in subject_by_id
    ]
    relation_pairs.sort(key=lambda pair: (pair["student_id"], pair["subject_id"]))

    return {
        "adjacency": adjacency,
        "colors": colors,
        "color_count": color_count,
        "chromatic_number": chromatic_number,
        "edges": edges,
        "conflicts_by_subject": conflicts_by_subject,
        "neighbor_codes": {
            subject_id: sorted(subject_by_id[neighbor]["code"] for neighbor in neighbors)
            for subject_id, neighbors in adjacency.items()
        },
        "matrix": matrix,
        "relation_pairs": relation_pairs,
        "domain": sorted({pair["student_id"] for pair in relation_pairs}),
        "range": sorted({pair["subject_id"] for pair in relation_pairs}),
        "students_by_subject": students_by_subject,
        "conflict_pairs": pairs,
    }


def validate_timetable(adjacency, assignments):
    """Return conflict edges that have been assigned to the same slot."""
    return [
        (subject_id, neighbor)
        for subject_id, neighbors in adjacency.items()
        for neighbor in neighbors
        if subject_id < neighbor
        and assignments.get(subject_id) is not None
        and assignments.get(subject_id) == assignments.get(neighbor)
    ]
