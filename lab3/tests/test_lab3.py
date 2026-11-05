import math
import unittest

from differentiate import derivatives
from integrate import integrate_all, left_rectangles, simpson, trapezoid
from interpolation import interpolate, value
from least_squares import fits
from spline import evaluate, evaluate_second, natural_cubic_spline


class InterpolationTests(unittest.TestCase):
    def test_lagrange_and_newton_match_and_hit_nodes(self):
        xs = [0.1, 0.5, 1.1, 1.3]
        ys = [math.log(x) + x for x in xs]
        built = interpolate(xs, ys)
        for x, y in zip(xs, ys):
            self.assertAlmostEqual(value(built["lagrange"], x), y, places=9)
            self.assertAlmostEqual(value(built["newton"], x), y, places=9)
        for x in (0.2, 0.8, 1.2):
            self.assertAlmostEqual(
                value(built["lagrange"], x),
                value(built["newton"], x),
                places=9,
            )


class SplineTests(unittest.TestCase):
    def test_spline_passes_through_nodes_and_has_zero_ends(self):
        xs = [0.1, 0.5, 0.9, 1.3, 1.7]
        ys = [-2.2026, -0.19315, 0.79464, 1.5624, 2.2306]
        pieces = natural_cubic_spline(xs, ys)
        for x, y in zip(xs, ys):
            self.assertAlmostEqual(evaluate(pieces, x), y, places=8)
        self.assertAlmostEqual(evaluate_second(pieces, xs[0], xs), 0.0, places=8)
        self.assertAlmostEqual(evaluate_second(pieces, xs[-1], xs), 0.0, places=8)


class LeastSquaresTests(unittest.TestCase):
    def test_error_does_not_grow_with_degree(self):
        xs = [0.1, 0.5, 0.9, 1.3, 1.7, 2.1]
        ys = [-2.2026, -0.19315, 0.79464, 1.5624, 2.2306, 2.8419]
        built = fits(xs, ys, (1, 2, 3))
        self.assertLessEqual(built[1]["mse"], built[0]["mse"] + 1e-12)
        self.assertLessEqual(built[2]["mse"], built[1]["mse"] + 1e-12)


class DifferentiationTests(unittest.TestCase):
    def test_derivative_of_quadratic_is_exact(self):
        xs = [0.0, 1.0, 2.0, 3.0]
        ys = [x * x for x in xs]
        first, second = derivatives(xs, ys, 1.5)
        self.assertAlmostEqual(first, 3.0, places=8)
        self.assertAlmostEqual(second, 2.0, places=8)


class IntegrationTests(unittest.TestCase):
    def test_simpson_is_exact_for_cubic(self):
        def cubic(x):
            return x**3 + 2 * x

        exact = 0.25 + 1.0
        self.assertAlmostEqual(simpson(cubic, 0.0, 1.0, 0.25), exact, places=8)

    def test_constant_rectangles_and_trapezoid(self):
        def constant(_x):
            return 3.0

        self.assertAlmostEqual(left_rectangles(constant, 0.0, 2.0, 0.5), 6.0, places=10)
        self.assertAlmostEqual(trapezoid(constant, 0.0, 2.0, 0.5), 6.0, places=10)

    def test_runge_order_is_attached(self):
        def smooth(x):
            return math.exp(x)

        rows = integrate_all(smooth, 0.0, 1.0, 0.5, 0.25)
        orders = [row["order"] for row in rows]
        self.assertEqual(orders, [1, 1, 2, 2, 4])
        exact = math.e - 1
        self.assertLess(abs(rows[-1]["fine"] - exact), abs(rows[0]["fine"] - exact))


if __name__ == "__main__":
    unittest.main()
