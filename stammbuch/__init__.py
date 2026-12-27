"""Shared rules of the teacher program family: course, school year, names, retention.

Kursplaner, Kartograph and Korrektor must agree on these rules but may not import
each other. The package is pure: no Tk, no file access, no reading of today's date.

Modules:
    subjects: Course subjects and their short forms.
    school_term: Half-year (``26-2``) and school year (``2026/27``).
    course_key: The key of a course, e.g. ``Mat gr6 26-2``.
    learning_group: Name and grade level of a learning group.
    names: Normalized words for comparing person names.
    retention: When personal data of a school year is due for deletion.
"""
