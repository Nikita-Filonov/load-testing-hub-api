def snake_case_to_pascal_case(string: str) -> str:
    if "_" not in string:
        return string

    return "".join(word.capitalize() for word in string.split("_"))
