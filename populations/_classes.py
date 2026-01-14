import random
TEST_CLASSES = [("CS101", "Introduction to Computer Science"),
                ("MATH201", "Calculus I"),
                ("PHYS301", "General Physics")]

class Class:
    """
    Domain model for a class/course.
    """

    def __init__(self, class_code: str, title: str):
        self.class_code = class_code
        self.title = title

    def to_dict(self) -> dict:
        return {
            "class_code": self.class_code,
            "title": self.title,
        }

    # ---------- factory / generator ----------

    @staticmethod
    def generate_random_classes(count: int) -> list["Class"]:
        """
        Generate `count` random classes.
        """

        subjects = [
            ("CS", "Computer Science"),
            ("MATH", "Mathematics"),
            ("PHYS", "Physics"),
            ("HIST", "History"),
            ("BIO", "Biology"),
            ("CHEM", "Chemistry"),
        ]

        classes: list[Class] = []

        used_codes = set()

        while len(classes) < count:
            subject_code, subject_name = random.choice(subjects)
            number = random.randint(100, 499)
            class_code = f"{subject_code}{number}"

            # ensure uniqueness in generated data
            if class_code in used_codes:
                continue

            used_codes.add(class_code)

            title = f"Introduction to {subject_name}"
            classes.append(Class(class_code, title))

        return classes

    @staticmethod
    def generate_testable_classes(data=TEST_CLASSES) -> list["Class"]:
        """
        Generate a fixed set of classes for testing.
        """
        classes = []
        for c in data:
            classes.append(Class(c[0], c[1]))

        return classes




