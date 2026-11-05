from common import format_number, poly_add, poly_eval, poly_mul, poly_scale


def divided_differences(xs, ys):
    size = len(xs)
    table = [[0.0] * size for _ in range(size)]
    for i in range(size):
        table[i][0] = ys[i]
    for order in range(1, size):
        for i in range(size - order):
            table[i][order] = (table[i + 1][order - 1] - table[i][order - 1]) / (
                xs[i + order] - xs[i]
            )
    return table


def newton_coefficients(xs, ys):
    table = divided_differences(xs, ys)
    return [table[0][order] for order in range(len(xs))], table


def newton_to_monomial(xs, coefficients):
    result = [0.0]
    factor = [1.0]
    for index, coef in enumerate(coefficients):
        result = poly_add(result, poly_scale(factor, coef))
        if index < len(xs) - 1:
            factor = poly_mul(factor, [-xs[index], 1.0])
    return result


def lagrange_monomial(xs, ys):
    result = [0.0]
    for i, yi in enumerate(ys):
        numerator = [1.0]
        denominator = 1.0
        for j, xj in enumerate(xs):
            if i == j:
                continue
            numerator = poly_mul(numerator, [-xj, 1.0])
            denominator *= xs[i] - xj
        result = poly_add(result, poly_scale(numerator, yi / denominator))
    return result


def format_newton(xs, coefficients):
    parts = [format_number(coefficients[0])]
    factor = ""
    for index in range(1, len(coefficients)):
        node = xs[index - 1]
        if abs(node) < 5e-13:
            piece = "x"
        elif node > 0:
            piece = f"(x - {format_number(node)})"
        else:
            piece = f"(x + {format_number(-node)})"
        factor = piece if factor == "" else factor + piece
        coef = coefficients[index]
        sign = "-" if coef < 0 else "+"
        magnitude = abs(coef)
        body = factor if abs(magnitude - 1) < 5e-12 else f"{format_number(magnitude)} {factor}"
        parts.append(f"{sign} {body}")
    return " ".join(parts)


def interpolate(xs, ys):
    coefficients, table = newton_coefficients(xs, ys)
    newton = newton_to_monomial(xs, coefficients)
    lagrange = lagrange_monomial(xs, ys)
    return {
        "newton_coefficients": coefficients,
        "divided": table,
        "newton": newton,
        "lagrange": lagrange,
    }


def value(coeffs, x):
    return poly_eval(coeffs, x)
