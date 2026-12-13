def calculate_total(math, reading, writing):
    return math + reading + writing


def calculate_average(total, subjects=3):
    return round(total / subjects, 2)


def get_grade(average):
    if average >= 90:
        return "A+"
    elif average >= 80:
        return "A"
    elif average >= 70:
        return "B"
    elif average >= 60:
        return "C"
    elif average >= 50:
        return "D"
    elif average >= 40:
        return "E"
    else:
        return "F"


def get_result(marks, pass_mark=40):
    # Pass only if every subject is at or above the pass mark
    for mark in marks:
        if mark < pass_mark:
            return "Fail"
    return "Pass"


def analyze(math, reading, writing):
    total = calculate_total(math, reading, writing)
    average = calculate_average(total)
    return {
        "total": total,
        "average": average,
        "grade": get_grade(average),
        "result": get_result([math, reading, writing]),
    }