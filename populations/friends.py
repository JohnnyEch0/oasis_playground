from neo4j import GraphDatabase, RoutingControl
import sys
import random
from populations._person import Person
import populations.helpers as ph

def make_friends(driver, people: list):
    people_cache = people

    def add_friend(a,b):
        ph.connect_nodes(
                    driver,
                    from_label="Person",
                    from_key={"id": p.id},
                    rel_type="friends_with",
                    to_label="Person",
                    to_key={"id": o.id}
                )

    for p in people:
        people = people_cache
        people.remove(p)
        for o in people:
            if random.random() > 0.5:
                add_friend(p,o)
                add_friend(o,p)




def main(driver):
    peeps = Person.generate_random_people(8)
    for p in peeps:
        ph.add_node(driver,
                    "Person",
                    {"id": p.id},
                    {"f_name": p.f_name,
                     "l_name":p.l_name}
                    )
    make_friends(driver,peeps)
