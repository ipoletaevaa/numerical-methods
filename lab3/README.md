# Лабораторная 3

Вариант 16. Папка:

`/home/ipoletaevaa/project/cpp/C++/FIIT_FA/NumericalMethods/lab3`

`lab.py` считает все пять частей и сохраняет графики в `plots`.

```bash
cd "/home/ipoletaevaa/project/cpp/C++/FIIT_FA/NumericalMethods/lab3"
python3 lab.py
python3 lab.py 3.1
python3 lab.py 3.2
python3 lab.py 3.3
python3 lab.py 3.4
python3 lab.py 3.5
```

- `3.1` — многочлены Лагранжа и Ньютона для `y = ln(x) + x`, два набора узлов, точка `x* = 0.8`.
- `3.2` — кубический сплайн с нулевой кривизной на концах, точка `x* = 0.8`.
- `3.3` — приближение многочленами 1-й, 2-й и 3-й степени.
- `3.4` — первая и вторая производные в точке `x* = 2` по интерполяционному многочлену.
- `3.5` — интеграл `1 / (256 - x^4)` от `-2` до `2`, шаги `1` и `0.5`.
