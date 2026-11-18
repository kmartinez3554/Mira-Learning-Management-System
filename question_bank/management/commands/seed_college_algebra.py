from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from question_bank.models import QuestionTemplate, TemplateVariation


# College Algebra Questions
QUESTIONS = [
    #Multiple Choice
    {
        "id": "CA-MC-01",
        "difficulty": QuestionTemplate.Difficulty.EASY,
        "chapter": 2,
        "section": "2.2",
        "pdf_page": 103,
        "printed_page": 87,
        "topic": "Solving Linear Equations",
        "question": "Solve 3x + 7 = 22.",
        "choices": ["3", "5", "7", "9"],
        "answer": "B",
        "math_question": r"Solve \(3x+7=22\).",
        "math_choices": [
            {"value": "A", "label": r"\(3\)"},
            {"value": "B", "label": r"\(5\)"},
            {"value": "C", "label": r"\(7\)"},
            {"value": "D", "label": r"\(9\)"},
        ],

        "math_answer": r"B: \(5\)",
        "hint": (
            "Start by subtracting 7 from both sides "
            "to isolate the term containing x. "
            "Then divide both sides by 3."
        ),
    },
    {
        "id": "CA-MC-02",
        "difficulty": QuestionTemplate.Difficulty.MEDIUM,
        "chapter": 2,
        "section": "2.4",
        "pdf_page": 127,
        "printed_page": 111,
        "topic": "Adding Complex Numbers",
        "question": "What is (4 + 3i) + (2 - 5i)?",
        "choices": ["6 - 2i", "2 + 8i", "6 + 8i", "2 - 2i"],
        "answer": "A",
        "math_question": (
            r"What is \((4+3i)+(2-5i)\)?"
        ),

        "math_choices": [
            {"value": "A", "label": r"\(6-2i\)"},
            {"value": "B", "label": r"\(2+8i\)"},
            {"value": "C", "label": r"\(6+8i\)"},
            {"value": "D", "label": r"\(2-2i\)"},
        ],

        "math_answer": r"A: \(6-2i\)",
        "hint": (
            "Combine the real-number parts first. "
            "Then combine the imaginary parts, remembering "
            "that 3i and -5i have opposite signs."
        ),
    },
    {
        "id": "CA-MC-03",
        "difficulty": QuestionTemplate.Difficulty.EASY,
        "chapter": 3,
        "section": "3.1",
        "pdf_page": 176,
        "printed_page": 160,
        "topic": "Evaluating Functions",
        "question": "If f(x) = 2x^2 - 1, what is f(3)?",
        "choices": ["14", "17", "18", "19"],
        "answer": "B",
        "math_question": (
            r"If \(f(x)=2x^{2}-1\), what is \(f(3)\)?"
        ),

        "math_choices": [
            {"value": "A", "label": r"\(14\)"},
            {"value": "B", "label": r"\(17\)"},
            {"value": "C", "label": r"\(18\)"},
            {"value": "D", "label": r"\(19\)"},
        ],

        "math_answer": r"B: \(17\)",
        "hint": (
            "Substitute 3 for every x in the function. "
            "Calculate the exponent before multiplying by 2."
        ),
    },
    {
        "id": "CA-MC-04",
        "difficulty": QuestionTemplate.Difficulty.EASY,
        "chapter": 4,
        "section": "4.1",
        "pdf_page": 296,
        "printed_page": 280,
        "topic": "Slope-Intercept Form",
        "question": (
            "Which equation has a slope of -3 "
            "and a y-intercept of 4?"
        ),
        "choices": [
            "y = 3x + 4",
            "y = -3x + 4",
            "y = -3x - 4",
            "y = 4x - 3",
        ],
        "answer": "B",
        "math_question": (
            r"Which equation has a slope of \(-3\) "
            r"and a \(y\)-intercept of \(4\)?"
        ),

        "math_choices": [
            {"value": "A", "label": r"\(y=3x+4\)"},
            {"value": "B", "label": r"\(y=-3x+4\)"},
            {"value": "C", "label": r"\(y=-3x-4\)"},
            {"value": "D", "label": r"\(y=4x-3\)"},
        ],
        "math_answer": r"B: \(y=-3x+4\)",
        "hint": (
            "Remember the slope-intercept form y = mx + b. "
            "The slope is m and the y-intercept is b."
        ),
    },
    {
        "id": "CA-MC-05",
        "difficulty": QuestionTemplate.Difficulty.MEDIUM,
        "chapter": 5,
        "section": "5.1",
        "pdf_page": 360,
        "printed_page": 344,
        "topic": "Vertex of a Quadratic Function",
        "question": (
            "For f(x) = (x - 2)^2 + 3, "
            "what is the vertex?"
        ),
        "choices": ["(2, 3)", "(-2, 3)", "(2, -3)", "(-2, -3)"],
        "answer": "A",
        "math_question": (
            r"For \(f(x)=(x-2)^{2}+3\), what is the vertex?"
        ),

        "math_choices": [
            {"value": "A", "label": r"\((2,3)\)"},
            {"value": "B", "label": r"\((-2,3)\)"},
            {"value": "C", "label": r"\((2,-3)\)"},
            {"value": "D", "label": r"\((-2,-3)\)"},
        ],

        "math_answer": r"A: \((2,3)\)",
        "hint": (
            "Compare the equation with vertex form "
            "f(x) = a(x - h)^2 + k. "
            "The vertex is represented by (h, k)."
        ),
    },

# True/False
    {
        "id": "CA-TF-01",
        "difficulty": QuestionTemplate.Difficulty.EASY,
        "problem_type": QuestionTemplate.ProblemType.TRUE_FALSE,
        "chapter": 2,
        "section": "2.7",
        "pdf_page": 158,
        "printed_page": 142,
        "topic": "Interval Notation",
        "question": (
            "True or False: The interval [2, infinity) "
            "includes the number 2."
        ),
        "answer": "True",
        "math_question": (
            r"True or False: The interval \([2,\infty)\) "
            r"includes the number \(2\)."
        ),
        "hint": (
            "Look at the bracket next to 2. "
            "A square bracket means the endpoint is included, "
            "while a parenthesis means it is excluded."
        ),
    },
    {
        "id": "CA-TF-02",
        "difficulty": QuestionTemplate.Difficulty.MEDIUM,
        "problem_type": QuestionTemplate.ProblemType.TRUE_FALSE,
        "chapter": 3,
        "section": "3.2",
        "pdf_page": 196,
        "printed_page": 180,
        "topic": "Domain of a Rational Function",
        "question": (
            "True or False: The domain of "
            "f(x) = 1 / (x - 4) includes x = 4."
        ),
        "answer": "False",
        "math_question": (
            r"True or False: The domain of "
            r"\(f(x)=\frac{1}{x-4}\) includes \(x=4\)."
        ),
        "hint": (
            "Substitute 4 into the denominator. "
            "Remember that division by zero is undefined."
        ),
    },
    {
        "id": "CA-TF-03",
        "difficulty": QuestionTemplate.Difficulty.HARD,
        "problem_type": QuestionTemplate.ProblemType.TRUE_FALSE,
        "chapter": 3,
        "section": "3.4",
        "pdf_page": 225,
        "printed_page": 209,
        "topic": "Composition of Functions",
        "question": (
            "True or False: For any two functions f and g, "
            "f(g(x)) always equals g(f(x))."
        ),
        "answer": "False",
        "math_question": (
            r"True or False: For any two functions \(f\) and \(g\), "
            r"\(f(g(x))\) always equals \(g(f(x))\)."
        ),
        "hint": (
            "Composition depends on the order of operations. "
            "Try f(x) = x + 1 and g(x) = 2x, then compare "
            "the results of both compositions."
        ),
    },
    {
        "id": "CA-TF-04",
        "difficulty": QuestionTemplate.Difficulty.HARD,
        "problem_type": QuestionTemplate.ProblemType.TRUE_FALSE,
        "chapter": 5,
        "section": "5.5",
        "pdf_page": 418,
        "printed_page": 402,
        "topic": "Factor Theorem",
        "question": (
            "True or False: If f(-2) = 0 for a polynomial f, "
            "then (x + 2) is a factor of f(x)."
        ),
        "answer": "True",
        "math_question": (
            r"True or False: If \(f(-2)=0\) for a polynomial \(f\), "
            r"then \((x+2)\) is a factor of \(f(x)\)."
        ),
        "hint": (
            "Use the Factor Theorem: if f(c) = 0, "
            "then (x - c) is a factor. "
            "Pay attention to the sign of c."
        ),
    },
    {
        "id": "CA-TF-05",
        "difficulty": QuestionTemplate.Difficulty.EASY,
        "problem_type": QuestionTemplate.ProblemType.TRUE_FALSE,
        "chapter": 6,
        "section": "6.3",
        "pdf_page": 507,
        "printed_page": 491,
        "topic": "Logarithmic Functions",
        "question": (
            "True or False: log base 2 of 8 equals 4."
        ),
        "answer": "False",
        "math_question": (
            r"True or False: \(\log_{2}(8)=4\)."
        ),
        "hint": (
            "Rewrite the logarithm in exponential form. "
            "Ask yourself what power of 2 produces 8."
        ),
    },

    # Arithmetic
    {
        "id": "CA-AR-01",
        "difficulty": QuestionTemplate.Difficulty.MEDIUM,
        "problem_type": QuestionTemplate.ProblemType.ARITHMETIC,
        "chapter": 2,
        "section": "2.5",
        "pdf_page": 135,
        "printed_page": 119,
        "topic": "Solving Quadratic Equations",
        "question": (
            "Solve x^2 - 5x + 6 = 0. "
            "Enter the larger solution."
        ),
        "answer": 3,
        "math_question": (
            r"Solve \(x^{2}-5x+6=0\). Enter the larger solution."
        ),
        "hint": (
            "Factor the quadratic into two binomials. "
            "Set each factor equal to zero, solve both "
            "equations, and compare the solutions."
        ),
    },
    {
        "id": "CA-AR-02",
        "difficulty": QuestionTemplate.Difficulty.HARD,
        "problem_type": QuestionTemplate.ProblemType.ARITHMETIC,
        "chapter": 3,
        "section": "3.3",
        "pdf_page": 212,
        "printed_page": 196,
        "topic": "Average Rate of Change",
        "question": (
            "For f(x) = 2x^2 + 1, find the average rate "
            "of change from x = 1 to x = 3."
        ),
        "answer": 8,
        "math_question": (
            r"For \(f(x)=2x^{2}+1\), find the average rate "
            r"of change from \(x=1\) to \(x=3\)."
        ),
        "hint": (
            "Use the average rate of change formula: "
            "(f(b) - f(a)) / (b - a). "
            "First evaluate the function at both endpoints."
        ),
    },
    {
        "id": "CA-AR-03",
        "difficulty": QuestionTemplate.Difficulty.EASY,
        "problem_type": QuestionTemplate.ProblemType.ARITHMETIC,
        "chapter": 4,
        "section": "4.2",
        "pdf_page": 325,
        "printed_page": 309,
        "topic": "Modeling with Linear Functions",
        "question": (
            "An account starts with $450 and decreases "
            "by $35 each week. How many dollars remain "
            "after 6 weeks? Enter the amount as a number."
        ),
        "answer": 240,
        "hint": (
            "Start with the initial balance. "
            "Multiply the weekly decrease by the "
            "number of weeks, then subtract that "
            "amount from the starting balance."
        ),
    },
    {
        "id": "CA-AR-04",
        "difficulty": QuestionTemplate.Difficulty.EASY,
        "problem_type": QuestionTemplate.ProblemType.ARITHMETIC,
        "chapter": 6,
        "section": "6.1",
        "pdf_page": 480,
        "printed_page": 464,
        "topic": "Evaluating Exponential Functions",
        "question": (
            "If f(t) = 4(2^t), what is f(3)?"
        ),
        "math_question": (
            r"If \(f(t)=4(2^{t})\), what is \(f(3)\)?"
        ),
        "answer": 32,
        "hint": (
            "Substitute 3 for t. "
            "Evaluate the exponent first, "
            "then multiply the result by 4."
        ),
    },
    {
        "id": "CA-AR-05",
        "difficulty": QuestionTemplate.Difficulty.MEDIUM,
        "problem_type": QuestionTemplate.ProblemType.ARITHMETIC,
        "chapter": 9,
        "section": "9.2",
        "pdf_page": 785,
        "printed_page": 769,
        "topic": "Arithmetic Sequences",
        "question": (
            "An arithmetic sequence has first term 6 "
            "and common difference 4. "
            "What is the seventh term?"
        ),
        "answer": 30,
        "hint": (
            "Use the formula a_n = a_1 + (n - 1)d. "
            "Substitute the first term, the term "
            "number, and the common difference."
        ),
    },

    # Fill-in-the-Blank
    {
        "id": "CA-FB-01",
        "difficulty": QuestionTemplate.Difficulty.MEDIUM,
        "problem_type": QuestionTemplate.ProblemType.FILL_IN_BLANK,
        "chapter": 3,
        "section": "3.7",
        "pdf_page": 270,
        "printed_page": 254,
        "topic": "Inverse Functions",
        "question": (
            "If f(x) = x + 6, then its inverse is "
            "f^-1(x) = x - ____. Enter the missing number."
        ),
        "answer": "6",
        "math_question": (
            r"If \(f(x)=x+6\), then its inverse is "
            r"\(f^{-1}(x)=x-\underline{\qquad}\). "
            r"Enter the missing number."
        ),
        "hint": (
            "Start with y = x + 6. "
            "Switch x and y, then solve for y. "
            "Think about which operation reverses addition."
        ),
    },
    {
        "id": "CA-FB-02",
        "difficulty": QuestionTemplate.Difficulty.EASY,
        "problem_type": QuestionTemplate.ProblemType.FILL_IN_BLANK,
        "chapter": 5,
        "section": "5.2",
        "pdf_page": 376,
        "printed_page": 360,
        "topic": "Degree of a Polynomial",
        "question": (
            "The degree of the polynomial "
            "5x^4 - 3x^2 + 1 is ____. "
            "Enter the missing number."
        ),
        "answer": "4",
        "math_question": (
            r"The degree of the polynomial "
            r"\(5x^{4}-3x^{2}+1\) is "
            r"\(\underline{\qquad}\). "
            r"Enter the missing number."
        ),
        "hint": (
            "Look at the exponent on each term. "
            "The degree of a polynomial is the "
            "highest exponent of the variable."
        ),
    },
    {
        "id": "CA-FB-03",
        "difficulty": QuestionTemplate.Difficulty.HARD,
        "problem_type": QuestionTemplate.ProblemType.FILL_IN_BLANK,
        "chapter": 5,
        "section": "5.4",
        "pdf_page": 409,
        "printed_page": 393,
        "topic": "Dividing Polynomials",
        "question": (
            "When (x^2 + 5x + 6) is divided by (x + 2), "
            "the quotient is x + ____. "
            "Enter the missing number."
        ),
        "answer": "3",
        "math_question": (
            r"When \(x^{2}+5x+6\) is divided by \(x+2\), "
            r"the quotient is \(x+\underline{\qquad}\). "
            r"Enter the missing number."
        ),
        "hint": (
            "Factor the numerator into two binomials. "
            "Then simplify the common factor with "
            "the denominator."
        ),
    },
    {
        "id": "CA-FB-04",
        "difficulty": QuestionTemplate.Difficulty.MEDIUM,
        "problem_type": QuestionTemplate.ProblemType.FILL_IN_BLANK,
        "chapter": 6,
        "section": "6.5",
        "pdf_page": 532,
        "printed_page": 516,
        "topic": "Product Rule of Logarithms",
        "question": (
            "Complete the logarithm product rule: "
            "log_b(uv) = log_b(u) ____ log_b(v). "
            "Enter the missing mathematical symbol."
        ),
        "math_question": (
            r"Complete the logarithm product rule: "
            r"\(\log_b(uv)=\log_b(u)\;\underline{\qquad}\;\log_b(v)\). "
            r"Enter the missing mathematical symbol."
        ),
        "answer": "+",
        "hint": (
            "Review the product rule for logarithms. "
            "Think about how a logarithm of a product "
            "can be separated into two logarithms."
        ),
    },
    {
        "id": "CA-FB-05",
        "difficulty": QuestionTemplate.Difficulty.MEDIUM,
        "problem_type": QuestionTemplate.ProblemType.FILL_IN_BLANK,
        "chapter": 7,
        "section": "7.1",
        "pdf_page": 592,
        "printed_page": 576,
        "topic": "Systems of Linear Equations",
        "question": (
            "Solve the system x + y = 9 and x - y = 3. "
            "The value of x is ____. "
            "Enter the missing number."
        ),
        "answer": "6",
        "math_question": (
            r"Solve the system \(x+y=9\) and \(x-y=3\). "
            r"The value of \(x\) is \(\underline{\qquad}\). "
            r"Enter the missing number."
        ),
        "hint": (
            "Add the two equations together. "
            "The y terms will cancel, leaving "
            "an equation with only x."
        ),
    },
]


class Command(BaseCommand):
    help = "Add College Algebra questions to the Question Bank."

    def add_arguments(self, parser):
        parser.add_argument(
            "--update-difficulties",
            action="store_true",
            help="Update existing College Algebra difficulty levels.",
        )
        parser.add_argument(
            "--update-math",
            action="store_true",
            help="Update mathematical display text for existing questions.",
        )

    @transaction.atomic
    def handle(self, *args, **options):

        for question in QUESTIONS:

            desired_difficulty = question["difficulty"]

            # Find this specific question by its ID
            matches = QuestionTemplate.objects.filter(
                source_reference__question_id=question["id"]
            )

            if matches.count() > 1:
                raise CommandError(
                    f"Duplicate question ID: {question['id']}"
                )

            template = matches.first()

            # Dupe prevention
            if template is None:
                template = QuestionTemplate.objects.create(
                    course=None,
                    problem_type=question.get(
                        "problem_type",
                        QuestionTemplate.ProblemType.MULTIPLE_CHOICE,
                    ),
                    subject="College Algebra",
                    unit=(
                        f"Chapter {question['chapter']} - "
                        f"Section {question['section']}"
                    ),
                    topic=question["topic"],
                    difficulty=desired_difficulty,
                    formula={},
                    answer_template={},
                    source_reference={
                        "question_id": question["id"],
                        "textbook": "college_algebra",
                        "chapter": question["chapter"],
                        "section": question["section"],
                        "pdf_page": question["pdf_page"],
                        "printed_page": question["printed_page"],
                    },
                    hint=question["hint"],
                )

                self.stdout.write(
                    f"Created template {question['id']}."
                )

            else:
                # Check that this existing template belongs to our seed data
                expected_type = question.get(
                    "problem_type",
                    QuestionTemplate.ProblemType.MULTIPLE_CHOICE,
                )

                expected_unit = (
                    f"Chapter {question['chapter']} - "
                    f"Section {question['section']}"
                )

                if (
                    template.course_id is not None
                    or template.subject != "College Algebra"
                    or template.problem_type != expected_type
                    or template.unit != expected_unit
                    or template.topic != question["topic"]
                ):
                    raise CommandError(
                        f"Unexpected template data for {question['id']}."
                    )

                self.stdout.write(
                    f"Template {question['id']} already exists."
                )

                # Only update when the user requests it explicitly
                if options["update_difficulties"]:

                    if template.difficulty != desired_difficulty:

                        template.difficulty = desired_difficulty

                        # Update only the difficulty database field
                        template.save(update_fields=["difficulty"])

                        self.stdout.write(
                            f"Updated {question['id']} "
                            f"to {desired_difficulty}."
                        )

            # Determine the type of question
            question_type = question.get(
                "problem_type",
                QuestionTemplate.ProblemType.MULTIPLE_CHOICE,
            )

            if question_type == QuestionTemplate.ProblemType.TRUE_FALSE:

                # True/False only needs a statement
                parameters = {}
                rendered_question = question["question"]

            elif question_type in (
                QuestionTemplate.ProblemType.ARITHMETIC,
                QuestionTemplate.ProblemType.FILL_IN_BLANK,
            ):
                parameters = {}
                rendered_question = question["question"]

            else:

                # Multiple Choice needs four answer options
                choices = []

                for letter, label in zip("ABCD", question["choices"]):
                    choices.append({
                        "value": letter,
                        "label": label,
                    })

                parameters = {"choices": choices}

                options_text = "; ".join(
                    f"{choice['value']}. {choice['label']}"
                    for choice in choices
                )

                rendered_question = (
                    question["question"] + " Choices: " + options_text + "."
                )

            # Arithmetic uses "value" for its numeric answer
            if question_type in (
                QuestionTemplate.ProblemType.ARITHMETIC,
                QuestionTemplate.ProblemType.FILL_IN_BLANK,
            ):
                correct_answer = {"value": question["answer"]}
            else:
                correct_answer = {"ans": question["answer"]}



            # Optional mathematical display information
            math_fields = ("math_question", "math_choices", "math_answer")

            expected_math = {}

            for field in math_fields:
                if field in question:
                    expected_math[field] = question[field]
                    parameters[field] = question[field]


            # Make sure each template has atleast one variation
            variation_count = template.variations.count()

            if variation_count > 1:
                raise CommandError(
                    f"{question['id']} has multiple variations."
                )

            if variation_count == 0:
                TemplateVariation.objects.create(
                    question_template=template,
                    parameters=parameters,
                    rendered_question=rendered_question,
                    correct_answer=correct_answer,
                )

                self.stdout.write(
                    f"Created variation for {question['id']}."
                )

            else:
                variation = template.variations.first()

                # Make copies so original data stays unchanged
                current_parameters = variation.parameters.copy()
                expected_parameters = parameters.copy()

                # Remove display-only fields before comparing
                for field in math_fields:
                    current_parameters.pop(field, None)
                    expected_parameters.pop(field, None)

                # The original question, choices, and answer must match
                if (
                    variation.rendered_question != rendered_question
                    or current_parameters != expected_parameters
                    or variation.correct_answer != correct_answer
                ):
                    raise CommandError(
                        f"Existing variation for {question['id']} "
                        "does not match the seed data."
                    )

                # Read only the existing mathematical display fields
                current_math = {}

                for field in math_fields:
                    if field in variation.parameters:
                        current_math[field] = variation.parameters[field]

                # Compare saved formatting with the seed definition
                needs_math_update = current_math != expected_math

                if needs_math_update:

                    if options["update_math"]:

                        # Copy the original parameters
                        updated_parameters = variation.parameters.copy()

                        # Remove outdated mathematical display fields
                        for field in math_fields:
                            updated_parameters.pop(field, None)

                        # Add the correct mathematical display fields
                        updated_parameters.update(expected_math)

                        # Save only the parameters column
                        variation.parameters = updated_parameters
                        variation.save(update_fields=["parameters"])

                        self.stdout.write(
                            f"Updated math formatting for {question['id']}."
                        )

                    else:
                        self.stdout.write(
                            f"Math formatting for {question['id']} "
                            "needs updating. Use --update-math."
                        )

        self.stdout.write(
            self.style.SUCCESS("College Algebra seeding completed.")
        )
