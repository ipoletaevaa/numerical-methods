from common import poly_eval, solve_linear


def fit(xs, ys, degree):
    size = degree + 1
    matrix = [[0.0] * size for _ in range(size)]
    rhs = [0.0] * size
    for j in range(size):
        rhs[j] = sum(y * x**j for x, y in zip(xs, ys))
        for k in range(size):
            matrix[j][k] = sum(x ** (j + k) for x in xs)
    return solve_linear(matrix, rhs)


def mean_squared_error(xs, ys, coeffs):
    error = sum((y - poly_eval(coeffs, x)) ** 2 for x, y in zip(xs, ys))
    return error / len(xs)


def fits(xs, ys, degrees):
    result = []
    for degree in degrees:
        coeffs = fit(xs, ys, degree)
        result.append(
            {
                "degree": degree,
                "coeffs": coeffs,
                "mse": mean_squared_error(xs, ys, coeffs),
            }
        )
    return result
