from common import poly_eval, solve_linear


def natural_cubic_spline(xs, ys):
    size = len(xs)
    gaps = [xs[i + 1] - xs[i] for i in range(size - 1)]
    second = [0.0] * size
    if size > 2:
        dim = size - 2
        matrix = [[0.0] * dim for _ in range(dim)]
        rhs = [0.0] * dim
        for row, i in enumerate(range(1, size - 1)):
            matrix[row][row] = 2 * (gaps[i - 1] + gaps[i])
            rhs[row] = 3 * (
                (ys[i + 1] - ys[i]) / gaps[i] - (ys[i] - ys[i - 1]) / gaps[i - 1]
            )
            if row > 0:
                matrix[row][row - 1] = gaps[i - 1]
            if row + 1 < dim:
                matrix[row][row + 1] = gaps[i]
        solved = solve_linear(matrix, rhs)
        for row, value in enumerate(solved):
            second[row + 1] = value

    pieces = []
    for i in range(size - 1):
        step = gaps[i]
        a = ys[i]
        b = (ys[i + 1] - ys[i]) / step - step * (2 * second[i] + second[i + 1]) / 3
        c = second[i]
        d = (second[i + 1] - second[i]) / (3 * step)
        pieces.append(
            {
                "a": a,
                "b": b,
                "c": c,
                "d": d,
                "left": xs[i],
                "right": xs[i + 1],
            }
        )
    return pieces


def locate(pieces, x):
    if x <= pieces[0]["left"]:
        return 0
    for index, piece in enumerate(pieces):
        if piece["left"] <= x <= piece["right"]:
            return index
    return len(pieces) - 1


def evaluate(pieces, x):
    piece = pieces[locate(pieces, x)]
    t = x - piece["left"]
    return piece["a"] + t * (piece["b"] + t * (piece["c"] + t * piece["d"]))


def evaluate_second(pieces, x, xs):
    if abs(x - xs[0]) < 1e-12:
        return 2 * pieces[0]["c"]
    if abs(x - xs[-1]) < 1e-12:
        last = pieces[-1]
        step = xs[-1] - xs[-2]
        return 2 * last["c"] + 6 * last["d"] * step
    piece = pieces[locate(pieces, x)]
    t = x - piece["left"]
    return 2 * piece["c"] + 6 * piece["d"] * t


def node_values(pieces, xs):
    return [evaluate(pieces, x) for x in xs]


def monomial(piece):
    # a + b(x-left) + c(x-left)^2 + d(x-left)^3, kept local
    return [piece["a"], piece["b"], piece["c"], piece["d"]]


def local_eval(piece, x):
    return poly_eval(monomial(piece), x - piece["left"])
