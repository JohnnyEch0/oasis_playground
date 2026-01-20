from neo4j import GraphDatabase, RoutingControl
import sys
import populations.helpers
from populations._students import *
from populations._classes import *

def enroll_students_randomly(driver, students, classes, max_classes_per_student=3):
    for student in students:
        chosen_classes = random.sample(classes, 3)

        for c in chosen_classes:
            student.enroll(c.class_code)

            populations.helpers.connect_nodes(
                driver,
                from_label="Student",
                from_key={"student_id": student.student_id},
                rel_type="ENROLLED_IN",
                to_label="Class",
                to_key={"class_code": c.class_code},
            )

            populations.helpers.connect_nodes(
                driver,
                from_label="Class",
                from_key={"class_code": c.class_code},
                rel_type="TAKEN_BY",
                to_label="Student",
                to_key={"student_id": student.student_id},
            )

def main(driver, testing=False):

    print("Creating Classes")
    if testing:
        classes = Class.generate_testable_classes()
        students = Student.generate_testable_students()
        # teachers = Teacher.
    else:
        classes = Class.generate_random_classes(4)
        students = Student.generate_random_students(random.randint(3, 8))
    for c in classes:
        populations.helpers.add_node(
        driver,
        label="Class",
        key_props={"class_code": c.class_code},
        other_props={"title": c.title},
    )

    print("Creating Students")
    for student in students:
        populations.helpers.add_node(driver,
                                     "Student",
                                     {"student_id": student.student_id},
                                     {"f_name": student.f_name,
                                      "l_name":student.l_name}
                                      )
    print("Enrolling")
    enroll_students_randomly(driver, students, classes)




