import math
import sys
from pathlib import Path

from common import format_number, format_poly, poly_eval
from differentiate import derivatives
from integrate import integrate_all
from interpolation import format_newton, interpolate, value
from least_squares import fits
from spline import evaluate, evaluate_second, locate, natural_cubic_spline, node_values

ROOT = Path(__file__).resolve().parent
PLOTS = ROOT / "plots"

VARIANT = 16

# 3.1. y = ln x + x, четыре узла, два набора из условия.
FUNCTION_TEXT = "y = ln(x) + x"
X_STAR_INTERP = 0.8
NODE_SETS = (
    ("а", [0.1, 0.5, 1.1, 1.3]),
    ("б", [0.1, 0.5, 0.9, 1.3]),
)

# 3.2. Таблица варианта 16, x* = 0.8, нулевая кривизна на концах.
SPLINE_X = [0.1, 0.5, 0.9, 1.3, 1.7]
SPLINE_Y = [-2.2026, -0.19315, 0.79464, 1.5624, 2.2306]
SPLINE_X_STAR = 0.8

# 3.3. Шесть точек той же таблицы, плюс x = 2.1.
LS_X = [0.1, 0.5, 0.9, 1.3, 1.7, 2.1]
LS_Y = [-2.2026, -0.19315, 0.79464, 1.5624, 2.2306, 2.8419]

# 3.4. Производные в узле x* = 2.
DIFF_X = [0.0, 1.0, 2.0, 3.0, 4.0]
DIFF_Y = [0.0, 2.0, 3.4142, 4.7321, 6.0]
DIFF_X_STAR = 2.0

# 3.5. y = 1 / (256 - x^4) на [-2, 2], шаги 1 и 0.5.
# Полюсы при x = ±4, отрезок лежит между ними.
INTEGRAND_TEXT = "y = 1 / (256 - x^4)"
INTEGRAL_A = -2.0
INTEGRAL_B = 2.0
H1 = 1.0
H2 = 0.5


def f_interp(x):
    return math.log(x) + x


def f_integral(x):
    return 1.0 / (256.0 - x**4)


def exact_integral():
    # ∫_{-2}^{2} dx / (256 - x^4) = atan(1/2)/64 + ln(3)/128
    return math.atan(0.5) / 64 + math.log(3) / 128


def print_nodes(xs, ys):
    print("    i        x_i        y_i")
    for index, (x, y) in enumerate(zip(xs, ys)):
        print(f"    {index:<8d} {format_number(x):>10} {format_number(y):>12}")


def print_divided(xs, table):
    size = len(xs)
    headers = ["i", "x_i", "y_i"] + [f"разность {order}" for order in range(1, size)]
    print("    " + "  ".join(f"{name:>14}" for name in headers))
    for i in range(size):
        cells = [f"{i:14d}", f"{format_number(xs[i]):>14}"]
        for order in range(size - i):
            cells.append(f"{format_number(table[i][order]):>14}")
        for _ in range(i):
            cells.append(f"{'':>14}")
        print("    " + "  ".join(cells))


def run_interpolation():
    print(f"3.1. Интерполяция, вариант {VARIANT}")
    print(f"Функция: {FUNCTION_TEXT}")
    print(f"Точка x* = {format_number(X_STAR_INTERP)}")
    print(f"Точное f(x*) = {format_number(f_interp(X_STAR_INTERP))}")
    print()
    results = []
    for label, xs in NODE_SETS:
        ys = [f_interp(x) for x in xs]
        built = interpolate(xs, ys)
        lagrange_value = value(built["lagrange"], X_STAR_INTERP)
        newton_value = value(built["newton"], X_STAR_INTERP)
        exact = f_interp(X_STAR_INTERP)
        print(f"Набор {label})")
        print("Узлы и значения функции:")
        print_nodes(xs, ys)
        print()
        print("Многочлен Лагранжа:")
        print(f"    L(x) = {format_poly(built['lagrange'])}")
        print()
        print("Таблица разделённых разностей:")
        print_divided(xs, built["divided"])
        print()
        print("Многочлен Ньютона:")
        print(f"    N(x) = {format_newton(xs, built['newton_coefficients'])}")
        print(f"    В стандартном виде: {format_poly(built['newton'])}")
        print()
        print(f"L(x*) = {format_number(lagrange_value)}")
        print(f"N(x*) = {format_number(newton_value)}")
        print(f"f(x*) = {format_number(exact)}")
        print(f"Абсолютная погрешность |f(x*) - L(x*)| = {format_number(abs(exact - lagrange_value))}")
        print(f"Разность методов |L(x*) - N(x*)| = {format_number(abs(lagrange_value - newton_value))}")
        print()
        results.append((label, xs, ys, built))
    save_interpolation_plot(results)
    return results


def run_spline():
    print(f"3.2. Кубический сплайн, вариант {VARIANT}")
    print("Граничные условия: S''(x0) = 0 и S''(x4) = 0.")
    print(f"Точка x* = {format_number(SPLINE_X_STAR)}")
    print()
    print("Узлы и значения:")
    print_nodes(SPLINE_X, SPLINE_Y)
    print()
    pieces = natural_cubic_spline(SPLINE_X, SPLINE_Y)
    print("Коэффициенты S_i(x) = a + b(x - x_i) + c(x - x_i)^2 + d(x - x_i)^3")
    print("    i     отрезок                 a            b            c            d")
    for index, piece in enumerate(pieces, start=1):
        print(
            f"    {index:<5d} [{format_number(piece['left'])}, {format_number(piece['right'])}]"
            f"  {format_number(piece['a']):>12} {format_number(piece['b']):>12}"
            f" {format_number(piece['c']):>12} {format_number(piece['d']):>12}"
        )
    index = locate(pieces, SPLINE_X_STAR)
    piece = pieces[index]
    spline_value = evaluate(pieces, SPLINE_X_STAR)
    print()
    print(
        f"x* лежит на участке {index + 1}: "
        f"[{format_number(piece['left'])}, {format_number(piece['right'])}]"
    )
    print(f"S(x*) = {format_number(spline_value)}")
    print()
    print("Проверка прохождения через узлы:")
    print("    i        y_i        S(x_i)     |разность|")
    passed = node_values(pieces, SPLINE_X)
    for i, (y, s) in enumerate(zip(SPLINE_Y, passed)):
        print(
            f"    {i:<8d} {format_number(y):>10} {format_number(s):>12} "
            f"{format_number(abs(y - s)):>12}"
        )
    left_second = evaluate_second(pieces, SPLINE_X[0], SPLINE_X)
    right_second = evaluate_second(pieces, SPLINE_X[-1], SPLINE_X)
    print()
    print(f"S''(x0) = {format_number(left_second)}")
    print(f"S''(x4) = {format_number(right_second)}")
    print("Обе величины нулевые: граничные условия выполнены.")
    print()
    save_spline_plot(pieces, spline_value)
    return pieces, spline_value


def run_least_squares():
    print(f"3.3. Метод наименьших квадратов, вариант {VARIANT}")
    print("Узлы и значения:")
    print_nodes(LS_X, LS_Y)
    print()
    built = fits(LS_X, LS_Y, (1, 2, 3))
    names = {1: "P1", 2: "P2", 3: "P3"}
    for item in built:
        degree = item["degree"]
        print(f"Многочлен {degree}-й степени, коэффициенты от свободного члена к старшей степени:")
        print("    " + "  ".join(format_number(coef) for coef in item["coeffs"]))
        print(f"    {names[degree]}(x) = {format_poly(item['coeffs'])}")
        print(f"    MSE{degree} = (1/n) * сумма (y_i - P(x_i))^2 = {format_number(item['mse'])}")
        print()
    best = min(built, key=lambda item: item["mse"])
    print(
        f"Лучше всех приближает многочлен {best['degree']}-й степени: "
        f"у него наименьшее MSE = {format_number(best['mse'])}."
    )
    print()
    save_least_squares_plot(built)
    return built


def run_differentiation():
    print(f"3.4. Численное дифференцирование, вариант {VARIANT}")
    print("Таблица значений:")
    print_nodes(DIFF_X, DIFF_Y)
    print()
    print(f"Точка x* = {format_number(DIFF_X_STAR)}")
    print("Производные считаются у интерполяционного многочлена Ньютона,")
    print("построенного по всем узлам таблицы. Используются узлы:")
    print("    " + ", ".join(format_number(x) for x in DIFF_X))
    first, second = derivatives(DIFF_X, DIFF_Y, DIFF_X_STAR)
    print()
    print(f"Первая производная y'(x*) = {format_number(first)}")
    print(f"Вторая производная y''(x*) = {format_number(second)}")
    print()
    return first, second


def run_integration():
    print(f"3.5. Численное интегрирование, вариант {VARIANT}")
    print(f"Интеграл от {format_number(INTEGRAL_A)} до {format_number(INTEGRAL_B)} функции {INTEGRAND_TEXT}")
    print(f"Шаги: h1 = {format_number(H1)}, h2 = {format_number(H2)}")
    print()
    rows = integrate_all(f_integral, INTEGRAL_A, INTEGRAL_B, H1, H2)
    exact = exact_integral()
    print(
        "    метод                      I(h1)        I(h2)    p"
        "      Рунге        оценка     |I(h2)-точно|"
    )
    for row in rows:
        print(
            f"    {row['name']:<26} {format_number(row['coarse']):>10}"
            f" {format_number(row['fine']):>12} {row['order']:>4d}"
            f" {format_number(row['refined']):>12} {format_number(row['estimate']):>12}"
            f" {format_number(abs(row['fine'] - exact)):>14}"
        )
    print()
    print("Левые и правые прямоугольники совпали: функция чётная, отрезок симметричен.")
    print("Оценка — модуль разности уточнённого значения и I(h2).")
    print(f"Точное значение: atan(1/2)/64 + ln(3)/128 = {format_number(exact)}")
    print()
    print("Абсолютная погрешность уточнённого значения:")
    best = None
    for row in rows:
        error = abs(row["refined"] - exact)
        print(f"    {row['name']}: {format_number(error)}")
        if best is None or error < best[0]:
            best = (error, row["name"])
    print(f"Наиболее точный метод по уточнённому значению: {best[1]}.")
    print()
    return rows, exact


def _prepare_plot():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams["font.family"] = "DejaVu Sans"
    return plt


def save_interpolation_plot(results):
    plt = _prepare_plot()
    PLOTS.mkdir(exist_ok=True)
    left = min(min(xs) for _, xs, _, _ in results)
    right = max(max(xs) for _, xs, _, _ in results)
    grid = [left + (right - left) * i / 400 for i in range(401)]
    for label, xs, ys, built in results:
        figure, axis = plt.subplots(figsize=(8, 5))
        axis.plot(grid, [f_interp(x) for x in grid], label="f(x) = ln x + x")
        axis.plot(
            grid,
            [poly_eval(built["lagrange"], x) for x in grid],
            label="Лагранж",
        )
        axis.plot(
            grid,
            [poly_eval(built["newton"], x) for x in grid],
            linestyle="--",
            label="Ньютон",
        )
        axis.scatter(xs, ys, color="black", zorder=3, label="узлы")
        axis.axvline(X_STAR_INTERP, color="red", linestyle=":", label="x*")
        axis.scatter(
            [X_STAR_INTERP],
            [f_interp(X_STAR_INTERP)],
            color="red",
            zorder=4,
        )
        axis.set_title(f"Интерполяция, набор {label}")
        axis.set_xlabel("x")
        axis.set_ylabel("y")
        axis.grid(True, alpha=0.3)
        axis.legend()
        figure.tight_layout()
        path = PLOTS / f"3.1_{label}.png"
        figure.savefig(path)
        plt.close(figure)
        print(f"График набора {label}: {path}")
    print()


def save_spline_plot(pieces, spline_value):
    plt = _prepare_plot()
    PLOTS.mkdir(exist_ok=True)
    figure, axis = plt.subplots(figsize=(8, 5))
    for index, piece in enumerate(pieces, start=1):
        grid = [
            piece["left"] + (piece["right"] - piece["left"]) * i / 40
            for i in range(41)
        ]
        axis.plot(
            grid,
            [evaluate(pieces, x) for x in grid],
            label=f"участок {index}",
        )
    axis.scatter(SPLINE_X, SPLINE_Y, color="black", zorder=3, label="узлы")
    axis.scatter(
        [SPLINE_X_STAR],
        [spline_value],
        color="red",
        marker="*",
        s=140,
        zorder=4,
        label="(x*, S(x*))",
    )
    axis.set_title("Кубический сплайн")
    axis.set_xlabel("x")
    axis.set_ylabel("S(x)")
    axis.grid(True, alpha=0.3)
    axis.legend()
    figure.tight_layout()
    path = PLOTS / "3.2_сплайн.png"
    figure.savefig(path)
    plt.close(figure)
    print(f"График сплайна: {path}")
    print()


def save_least_squares_plot(built):
    plt = _prepare_plot()
    PLOTS.mkdir(exist_ok=True)
    left, right = LS_X[0], LS_X[-1]
    grid = [left + (right - left) * i / 400 for i in range(401)]
    figure, axis = plt.subplots(figsize=(8, 5))
    axis.scatter(LS_X, LS_Y, color="black", zorder=3, label="исходные точки")
    for item in built:
        axis.plot(
            grid,
            [poly_eval(item["coeffs"], x) for x in grid],
            label=f"P{item['degree']}",
        )
    axis.set_title("Метод наименьших квадратов")
    axis.set_xlabel("x")
    axis.set_ylabel("y")
    axis.grid(True, alpha=0.3)
    axis.legend()
    figure.tight_layout()
    path = PLOTS / "3.3_мнк.png"
    figure.savefig(path)
    plt.close(figure)
    print(f"График МНК: {path}")
    print()


PARTS = {
    "3.1": run_interpolation,
    "3.2": run_spline,
    "3.3": run_least_squares,
    "3.4": run_differentiation,
    "3.5": run_integration,
}


def main(argv):
    if len(argv) > 2:
        print("Запуск: python3 lab.py [3.1|3.2|3.3|3.4|3.5]")
        return 1
    selected = argv[1] if len(argv) == 2 else "all"
    if selected == "all":
        order = ["3.1", "3.2", "3.3", "3.4", "3.5"]
    elif selected in PARTS:
        order = [selected]
    else:
        print("Запуск: python3 lab.py [3.1|3.2|3.3|3.4|3.5]")
        return 1
    for name in order:
        PARTS[name]()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
