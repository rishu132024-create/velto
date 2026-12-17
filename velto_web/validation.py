import re


def required(value, field):
    if value is None or str(value).strip() == "":
        raise ValueError(f"{field} is required")

    return str(value).strip()


def min_length(value, length, field):
    value = required(value, field)

    if len(value) < length:
        raise ValueError(
            f"{field} must contain at least {length} characters"
        )

    return value


def max_length(value, length, field):
    value = required(value, field)

    if len(value) > length:
        raise ValueError(
            f"{field} must contain at most {length} characters"
        )

    return value


def valid_email(value):
    value = required(value, "Email")

    pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

    if not re.fullmatch(pattern, value):
        raise ValueError("Invalid email address")

    return value


def validate(data, rules):
    errors = {}
    cleaned = {}

    for field, field_rules in rules.items():
        value = data.get(field)

        try:
            for rule in field_rules:
                if rule[0] == "required":
                    value = required(value, field)

                elif rule[0] == "min":
                    value = min_length(value, rule[1], field)

                elif rule[0] == "max":
                    value = max_length(value, rule[1], field)

                elif rule[0] == "email":
                    value = valid_email(value)

            cleaned[field] = value

        except ValueError as error:
            errors[field] = str(error)

    return cleaned, errors
