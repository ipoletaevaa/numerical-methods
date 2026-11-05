def _steps(a, b, h):
    count = int(round((b - a) / h))
    if count < 1 or abs(count * h - (b - a)) > 1e-9:
        raise ValueError(f"шаг {h} не укладывается в отрезок [{a}, {b}]")
    return count


def left_rectangles(f, a, b, h):
    count = _steps(a, b, h)
    return h * sum(f(a + i * h) for i in range(count))


def right_rectangles(f, a, b, h):
    count = _steps(a, b, h)
    return h * sum(f(a + (i + 1) * h) for i in range(count))


def mid_rectangles(f, a, b, h):
    count = _steps(a, b, h)
    return h * sum(f(a + (i + 0.5) * h) for i in range(count))


def trapezoid(f, a, b, h):
    count = _steps(a, b, h)
    total = 0.5 * (f(a) + f(b))
    total += sum(f(a + i * h) for i in range(1, count))
    return h * total


def simpson(f, a, b, h):
    count = _steps(a, b, h)
    if count % 2 != 0:
        raise ValueError("для Симпсона число шагов должно быть чётным")
    total = f(a) + f(b)
    for i in range(1, count):
        weight = 4 if i % 2 else 2
        total += weight * f(a + i * h)
    return h * total / 3


def runge_romberg(coarse, fine, h1, h2, order):
    ratio = h1 / h2
    refined = fine + (fine - coarse) / (ratio**order - 1)
    estimate = abs(refined - fine)
    return refined, estimate


METHODS = (
    ("Левые прямоугольники", left_rectangles, 1),
    ("Правые прямоугольники", right_rectangles, 1),
    ("Средние прямоугольники", mid_rectangles, 2),
    ("Трапеции", trapezoid, 2),
    ("Симпсон", simpson, 4),
)


def integrate_all(f, a, b, h1, h2):
    rows = []
    for name, method, order in METHODS:
        coarse = method(f, a, b, h1)
        fine = method(f, a, b, h2)
        refined, estimate = runge_romberg(coarse, fine, h1, h2, order)
        rows.append(
            {
                "name": name,
                "order": order,
                "coarse": coarse,
                "fine": fine,
                "refined": refined,
                "estimate": estimate,
            }
        )
    return rows
