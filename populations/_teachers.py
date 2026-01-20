import random
import uuid
TEST_TEACHERS: list[tuple[str, str, str]] = [
    # 1
    ("Karla", "Klaus Karpfen", "Frau"),          # Frau Klaus‑Karpfen
    # 2
    ("Siggie", "Schulz Schmetterling", "Herr"),
    # 3
    ("Claudia", "Morgen Roth", "Frau"),            # Frau Morgenroth
# Herr Bürokratischer Stein
    # 5
    ("Böhme", "Büffel", "Doktor"),           # Frau Böhme‑Büffel
    # 6
    ("Karsten", "Klippenstein", "Herr"),   # Herr Klingel‑Klippenstein
    # 7
    ("Donna", "Donnerhafter", "Frau"), # Frau Fräulein Donnerhafter
    # 8
    ("Herrmann", "Hinterzimmer", "Herr"),     # Herr Hobel‑Hinterzimmer
]

class Teacher:
    """
    Domain model for a student.
    """

    def __init__(self, f_name: str, l_name: str, title:str, teacher_id: str | None = None):
        self.teacher_id = teacher_id or str(uuid.uuid4())
        self.f_name = f_name
        self.l_name = l_name
        self.title = title
        self.classes: set[str] = set()

    def enroll(self, class_code: str) -> None:
        self.classes.add(class_code)

    def to_dict(self) -> dict:
        """
        JSON-friendly representation.
        """
        return {
            "student_id": self.teacher_id,
            "f_name": self.f_name,
            "l_name": self.l_name,
            "classes": list(self.classes),
        }


    @staticmethod
    def generate_testable_TEACHERS(data=TEST_TEACHERS) -> list["Teacher"]:
        """
        Generate a fixed set of students for testing.
        """
        teachers = []
        for t in data:
            teachers.append(Teacher(*t))
        return teachers
