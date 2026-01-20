from neo4j import GraphDatabase, RoutingControl
import sys
import populations.helpers
from populations._students import *
from populations._classes import *
from populations._teachers import *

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

def teacher_to_class_connection(driver, teacher:Teacher, c:Class):
    populations.helpers.connect_nodes(
        driver,
        from_label="Teacher",
        from_key={"teacher_id": teacher.teacher_id},
        rel_type="TEACHES",
        to_label="Class",
        to_key={"class_code": c.class_code}
    )
    populations.helpers.connect_nodes(
        driver,
        from_label="Class",
        from_key={"class_code": c.class_code},
        rel_type="HELD_BY",
        to_label="Teacher",
        to_key={"teacher_id": teacher.teacher_id}
    )


def main(driver, testing=False):

    print("Creating Classes")
    if testing:
        classes = Class.generate_testable_classes()
        students = Student.generate_testable_students()
        teachers = Teacher.generate_testable_TEACHERS()
    else:
        classes = Class.generate_random_classes(4)
        students = Student.generate_random_students(random.randint(3, 8))
        raise NotImplementedError("no teachers at random")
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
    print("Fetching Teachers to teach the classes")
    for teacher in teachers[0:len(classes)]:
        populations.helpers.add_node(driver,
                                     "Teacher",
                                     {"teacher_id":teacher.teacher_id },
                                     {"f_name": teacher.f_name,
                                      "l_name": teacher.l_name,
                                      "title": teacher.title})
    for c in classes:
        teacher_to_class_connection(driver, random.choice(teachers[0:len(classes)]), c)
        print(c, random.choice(teachers))
