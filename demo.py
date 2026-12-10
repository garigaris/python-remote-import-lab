"""Проверка импорта модуля, пакета и его подмодуля по заданному URL."""

import argparse
import importlib
import sys

import activation_script  # Регистрирует URL-обработчик.


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", help="URL каталога rootserver")
    args = parser.parse_args()
    base_url = args.url.rstrip("/")

    try:
        importlib.import_module("myremotemodule")
    except ModuleNotFoundError as error:
        if error.name != "myremotemodule":
            raise
        print("До добавления URL:", type(error).__name__, flush=True)
    else:
        raise RuntimeError("Удалённый модуль неожиданно доступен локально")

    sys.path.append(base_url)
    try:
        import myremotemodule
        import bubble_sort
        from bubble_sort import algorithm
    except ImportError as error:
        parser.exit(1, f"{type(error).__name__}: {error}\n")

    assert myremotemodule.__file__ == f"{base_url}/myremotemodule.py"
    assert bubble_sort.__file__ == f"{base_url}/bubble_sort/__init__.py"
    assert algorithm.__file__ == f"{base_url}/bubble_sort/algorithm.py"
    assert bubble_sort.bubble_sort is algorithm.bubble_sort

    myremotemodule.myfoo()
    print("Пакет:", bubble_sort.__file__)
    print("Подмодуль:", algorithm.__file__)

    cases = (
        ([5, -2, 5, 0, 3], [-2, 0, 3, 5, 5]),
        ([], []),
        ([7], [7]),
        ([-1, 0, 4], [-1, 0, 4]),
        ([4, 3, 2, 1], [1, 2, 3, 4]),
    )
    for values, expected in cases:
        original = values.copy()
        result = bubble_sort.bubble_sort(values)
        assert result == expected and values == original
        print(f"{values} → {result}")

    try:
        importlib.import_module("missing_remote_module")
    except ModuleNotFoundError as error:
        assert error.name == "missing_remote_module"
        print("Несуществующий модуль (HTTP 404): ModuleNotFoundError")
    else:
        raise RuntimeError("Импорт несуществующего модуля неожиданно выполнен")


if __name__ == "__main__":
    main()
