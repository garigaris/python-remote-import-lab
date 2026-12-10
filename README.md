# Удалённый импорт в Python

Автор лабораторной работы — `garigaris`.

`activation_script.py` регистрирует `url_hook` в `sys.path_hooks`. Когда в
`sys.path` появляется HTTP(S)-адрес, `URLFinder` ищет на сервере пакет с
`__init__.py` или отдельный файл `.py`. `URLLoader` выполняет полученный
исходник. У пакета путь поиска подмодулей указывает на его каталог на сервере,
поэтому относительный импорт `from .algorithm import bubble_sort` работает через
тот же обработчик. HTTP-запросы выполняет библиотека `requests`. При ответе
HTTP 404 поиск продолжается. Если сервер недоступен, импорт завершается с
`ImportError`, в котором указаны имя модуля и URL.

## Запуск локально

Установите зависимость из корня репозитория.

```bash
python3 -m pip install -r requirements.txt
```

Запустите сервер в первом терминале.

```bash
python3 -m http.server 8000 --bind 127.0.0.1 --directory rootserver
```

Во втором терминале запустите демонстрацию из корня репозитория.

```bash
python3 demo.py http://127.0.0.1:8000
```

Те же шаги можно выполнить в интерактивном Python.

```bash
python3 -i activation_script.py
```

```python
>>> import myremotemodule
Traceback (most recent call last):
    ...
ModuleNotFoundError: No module named 'myremotemodule'
>>> sys.path.append("http://127.0.0.1:8000")
>>> import myremotemodule
>>> myremotemodule.myfoo()
garigaris's module is imported
>>> from bubble_sort import bubble_sort
>>> bubble_sort([5, -2, 5, 0, 3])
[-2, 0, 3, 5, 5]
```

Чтобы проверить обработку недоступного хоста, остановите сервер сочетанием
Ctrl+C и повторите команду `python3 demo.py http://127.0.0.1:8000`.

Загрузчик исполняет Python-код из источника. Для запуска указывайте URL
репозитория или сервера, которому доверяете.

[Методичка](https://gist.github.com/nzhukov/919cd2864a4828f65625fb3f5cea7cec)
