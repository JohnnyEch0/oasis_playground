import random
import uuid
import populations.names as names

class Person:
    """
    Domain model for a student.
    """

    def __init__(self, f_name: str, l_name: str, student_id: str | None = None):
        self.id = student_id or str(uuid.uuid4())
        self.f_name = f_name
        self.l_name = l_name

    def to_dict(self) -> dict:
        """
        JSON-friendly representation.
        """
        return {
            "student_id": self.student_id,
            "f_name": self.f_name,
            "l_name": self.l_name
        }

    @staticmethod
    def generate_random_people(count: int) ->list["Person"]:
        people: list[Person] = []

        for _ in range(count):
            f_name = random.choice(names.FIRST_NAMES)
            l_name = random.choice(names.LAST_NAMES)
            people.append(Person(f_name, l_name))

        return people
