# Define some global configuration for seeding

SEED_KEY = "demo"
RANDOM_SEED = 420
PASSWORD = "Demoing1"

MIN_STUDENTS = 10
MAX_STUDENTS = 30

# Building identity based on strings: demo/{course_section}/{user.role}/{id}

TEACHER_KEYS = ( # Build two teachers
    "demo/teacher/1",
    "demo/teacher/2"
)

SECTIONS = (
    { # ALG 100-101 - Pre-Algebra
        "key": "pre-algebra-a-101",
        "course_code": "ALG 100",
        "name": "Pre-Algebra",
        "section": "101",
        "teacher_key": TEACHER_KEYS[0]
    },
    { # ALG 100-102 - Pre-Algebra
            "key": "pre-algebra-102",
            "course_code": "ALG 100",
            "name": "Pre-Algebra",
            "section": "102",
            "teacher_key": TEACHER_KEYS[0]
    },
    { # ALG 150-101 - Algebra I
                "key": "algebra-i-101",
                "course_code": "ALG 150",
                "name": "Pre-Algebra",
                "section": "101",
                "teacher_key": TEACHER_KEYS[1]
    },
    { # ALG 200-101 - Algebra II
                    "key": "algebra-ii-101",
                    "course_code": "ALG 150",
                    "name": "Pre-Algebra",
                    "section": "101",
                    "teacher_key": TEACHER_KEYS[1]
    },



)