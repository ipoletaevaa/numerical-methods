
# Лабораторная 2

Папка:

`/home/ipoletaevaa/project/cpp/C++/FIIT_FA/NumericalMethods/lab2`

`lab.py` читает файл и печатает результат.

- `nonlinear.py` — одно уравнение: простая итерация и метод Ньютона.
- `nonlinear_system.py` — система двух уравнений: те же два метода.

Во входном файле задаются номер варианта, начальное приближение и точность. Начальное приближение выбирается по графику.

```bash
cd "/home/ipoletaevaa/project/cpp/C++/FIIT_FA/NumericalMethods/lab2"
python3 lab.py examples/scalar/01.txt
python3 lab.py examples/system/01.txt
```

Уравнения: `examples/scalar/01.txt` … `30.txt`. Системы: `examples/system/01.txt` … `30.txt`.
