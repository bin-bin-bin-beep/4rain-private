def format_activity(seconds: int) -> str:
    """
    Перевод секунд в часы и минуты.
    """

    if seconds < 60:
        return f"{seconds} секунд"

    minutes = seconds // 60
    hours = minutes // 60

    minutes = minutes % 60

    parts = []

    if hours:
        parts.append(
            f"{hours} {get_word(hours, 'час', 'часа', 'часов')}"
        )

    if minutes:
        parts.append(
            f"{minutes} {get_word(minutes, 'минута', 'минуты', 'минут')}"
        )

    return " ".join(parts)


def get_word(
    number: int,
    one: str,
    few: str,
    many: str
):
    """
    Склонение числительных.
    """

    if 11 <= number % 100 <= 19:
        return many

    last = number % 10

    if last == 1:
        return one

    if 2 <= last <= 4:
        return few

    return many