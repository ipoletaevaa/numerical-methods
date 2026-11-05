from common import poly_derivative, poly_eval

from interpolation import newton_coefficients, newton_to_monomial


def derivatives(xs, ys, x):
    coefficients, _ = newton_coefficients(xs, ys)
    polynomial = newton_to_monomial(xs, coefficients)
    first = poly_derivative(polynomial, 1)
    second = poly_derivative(polynomial, 2)
    return poly_eval(first, x), poly_eval(second, x)
