import random
import uuid
import populations.names as names
TEST_STUDENTS = [
    ("Alice", "Smith", "S001"),
    ("Bob", "Johnson", "S002"),
    ("Charlie", "Williams", "S003"),
    ("Diana", "Brown", "S004"),
    ("Ethan",      "Miller",      "S005"),
    ("Fiona",      "Davis",       "S006"),
    ("Greg",       "Garcia",      "S007"),
    ("Hannah",     "Rodriguez",   "S008"),
    ("Ian",        "Martinez",    "S009"),
    ("Julia",      "Lopez",       "S010"),
    ("Kevin",      "Hernandez",   "S011"),
    ("Laura",      "Wilson",      "S012")
]

class Student:
    """
    Domain model for a student.
    """

    def __init__(self, f_name: str, l_name: str, student_id: str | None = None):
        self.student_id = student_id or str(uuid.uuid4())
        self.f_name = f_name
        self.l_name = l_name
        self.classes: set[str] = set()

    def enroll(self, class_code: str) -> None:
        self.classes.add(class_code)

    def to_dict(self) -> dict:
        """
        JSON-friendly representation.
        """
        return {
            "student_id": self.student_id,
            "f_name": self.f_name,
            "l_name": self.l_name,
            "classes": list(self.classes),
        }

    @staticmethod
    def generate_random_students(count: int) -> list["Student"]:
        """
        Generate `count` random students.
        """



        students: list[Student] = []

        for _ in range(count):
            f_name = random.choice(names.FIRST_NAMES)
            l_name = random.choice(names.LAST_NAMES)
            students.append(Student(f_name, l_name))

        return students

    @staticmethod
    def generate_testable_students(data=TEST_STUDENTS) -> list["Student"]:
        """
        Generate a fixed set of students for testing.
        """
        students = []
        for s in data:
            students.append(Student(s[0], s[1], s[2]))
        return students


