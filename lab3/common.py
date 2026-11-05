def format_number(value):
    if abs(value) < 5e-13:
        value = 0.0
    return f"{value:.6g}"


def poly_eval(coeffs, x):
    result = 0.0
    for coef in reversed(coeffs):
        result = result * x + coef
    return result


def poly_derivative(coeffs, order=1):
    result = list(coeffs)
    for _ in range(order):
        result = [(power + 1) * result[power + 1] for power in range(len(result) - 1)]
        if not result:
            return [0.0]
    return result


def poly_mul(left, right):
    product = [0.0] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            product[i + j] += a * b
    return product


def poly_add(left, right):
    size = max(len(left), len(right))
    result = [0.0] * size
    for i, value in enumerate(left):
        result[i] += value
    for i, value in enumerate(right):
        result[i] += value
    return result


def poly_scale(coeffs, factor):
    return [factor * coef for coef in coeffs]


def format_poly(coeffs):
    terms = []
    for power in range(len(coeffs) - 1, -1, -1):
        coef = coeffs[power]
        if abs(coef) < 5e-12:
            continue
        magnitude = abs(coef)
        if power == 0:
            body = format_number(magnitude)
        elif power == 1:
            body = "x" if abs(magnitude - 1) < 5e-12 else f"{format_number(magnitude)} x"
        else:
            body = f"x^{power}" if abs(magnitude - 1) < 5e-12 else f"{format_number(magnitude)} x^{power}"
        terms.append(("-" if coef < 0 else "+", body))
    if not terms:
        return "0"
    sign, body = terms[0]
    text = body if sign == "+" else f"-{body}"
    for sign, body in terms[1:]:
        text += f" {sign} {body}"
    return text


def solve_linear(matrix, rhs):
    size = len(rhs)
    aug = [row[:] + [rhs[i]] for i, row in enumerate(matrix)]
    for col in range(size):
        pivot = max(range(col, size), key=lambda row: abs(aug[row][col]))
        if abs(aug[pivot][col]) < 1e-14:
            raise ValueError("система вырождена")
        aug[col], aug[pivot] = aug[pivot], aug[col]
        scale = aug[col][col]
        for j in range(col, size + 1):
            aug[col][j] /= scale
        for row in range(size):
            if row == col:
                continue
            factor = aug[row][col]
            for j in range(col, size + 1):
                aug[row][j] -= factor * aug[col][j]
    return [aug[i][size] for i in range(size)]
