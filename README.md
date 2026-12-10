# Удалённый импорт в Python

Автор лабораторной работы — Роман Потемкин.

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

## Запуск с GitHub

Файлы из `rootserver` доступны по HTTPS через GitHub Raw. Команда использует
конкретный коммит, по которому проводилась проверка.

```bash
python3 demo.py https://raw.githubusercontent.com/garigaris/python-remote-import-lab/3127bd3923858c37443541a0ad76bc0ad75b9975/rootserver
```

## Отчёт о проверке

Проверки выполнены в Python 3.14.6. На снимках показан вывод реальных запусков
`demo.py`.

1. **Локальный сервер.** До добавления URL получен `ModuleNotFoundError`. После
   добавления URL Python загрузил `myremotemodule`, пакет `bubble_sort` и
   подмодуль `algorithm`. Проверены пять входных списков, включая пустой список и
   числа с повторами. Импорт отсутствующего модуля вернул `ModuleNotFoundError`
   после ответов HTTP 404.

   ![Успешный импорт модуля, пакета и подмодуля по локальному HTTP](report/local.png)

2. **GitHub.** Та же проверка прошла по HTTPS. Значения `__file__` для пакета и
   подмодуля указывают на GitHub Raw.

   ![Успешный импорт и сортировка с GitHub](report/github.png)

3. **Сервер остановлен.** Загрузчик вернул `ImportError` с адресом запроса и
   причиной `ConnectionError`. Команда завершилась с кодом 1.

   ![Сообщение об ошибке при недоступном сервере](report/unavailable.png)

[Методичка](https://gist.github.com/nzhukov/919cd2864a4828f65625fb3f5cea7cec)
