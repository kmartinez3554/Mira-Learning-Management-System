from django.utils.text import slugify

def create_email(first_name, last_name, used_emails): # Returns a unique email for a given user.

    normalized_first = slugify(first_name).replace("-","")
    normalized_last = slugify(last_name).replace("-","")

    build = f"{normalized_first}.{normalized_last}"
    number = 0

    while True:
        if number == 0:
            suffix = ""
        else:
            suffix = str(number)

        email = f"{build}{suffix}@example.com"

        if email.casefold() not in used_emails: # if this email already exists, increment the suffix until we get a unique one
            used_emails.add(email.casefold())
            return email

        number += 1