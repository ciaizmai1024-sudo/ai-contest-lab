"""Role-scoped published course selection."""


def visible_courses(courses, role: str):
    if role in ("teacher", "admin"):
        return list(courses)
    if role == "worker":
        return [course for course in courses if "worker" in course.get("groups", [])]
    return [course for course in courses if "worker" not in course.get("groups", [])]
