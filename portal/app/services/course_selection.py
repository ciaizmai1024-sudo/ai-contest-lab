"""Stable student-home course selection without changing published releases."""

# Prefer the published interactive Day06 over the older Agg-based version and over
# same-day supplementary workbooks. If unavailable, retain the legacy selection.
PREFERRED_MODULE1 = {6: "day06-matplotlib-v2-inline"}


def module1_course_by_day(courses):
    by_day = {}
    for course in courses:
        day = course.get("day")
        if day:
            by_day[day] = course
    for day, release_id in PREFERRED_MODULE1.items():
        preferred = next((c for c in courses if c.get("day") == day
                          and c.get("release_id") == release_id), None)
        if preferred:
            by_day[day] = preferred
    return by_day
