from random import Random

from faker import Faker

from .config import RANDOM_SEED, MIN_STUDENTS, MAX_STUDENTS


def generate_name(key):
    fake = Faker("en_US")
    fake.seed_instance(f"{RANDOM_SEED}:{key}:name")

    return fake.first_name(), fake.last_name()


def section_student_count(section_key): # assign a random student count to the courses
    random = Random(f"{RANDOM_SEED}:{section_key}:count")

    return random.randint(MIN_STUDENTS, MAX_STUDENTS)