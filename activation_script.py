"""Регистрация HTTP(S)-импорта через стандартный механизм sys.path_hooks."""

import importlib.abc
import importlib.util
import sys
from urllib.parse import quote, urlsplit

import requests


class URLLoader(importlib.abc.Loader):
    def __init__(self, source_url, source):
        self.source_url = source_url
        self.source = source

    def exec_module(self, module):
        code = compile(self.source, self.source_url, "exec", dont_inherit=True)
        exec(code, module.__dict__)


class URLFinder(importlib.abc.PathEntryFinder):
    def __init__(self, base_url):
        self.base_url = base_url.rstrip("/")

    def find_spec(self, fullname, target=None):
        name = quote(fullname.rsplit(".", 1)[-1], safe="")
        package_url = f"{self.base_url}/{name}"
        candidates = (
            (f"{package_url}/__init__.py", True),
            (f"{package_url}.py", False),
        )

        for source_url, is_package in candidates:
            try:
                response = requests.get(source_url, timeout=(3, 5))
                if response.status_code == 404:
                    continue
                response.raise_for_status()
            except requests.RequestException as error:
                status = error.response.status_code if error.response is not None else None
                reason = f"HTTP {status}" if status is not None else type(error).__name__
                raise ImportError(
                    f"Не удалось загрузить {fullname} по адресу {source_url} ({reason})",
                    name=fullname,
                    path=source_url,
                ) from error

            loader = URLLoader(source_url, response.content)
            spec = importlib.util.spec_from_loader(
                fullname, loader, origin=source_url, is_package=is_package
            )
            spec.has_location = True
            if is_package:
                spec.submodule_search_locations.append(package_url)
            return spec

        return None


def url_hook(path):
    if not isinstance(path, str):
        raise ImportError

    url = urlsplit(path)
    if url.scheme not in {"http", "https"} or not url.netloc:
        raise ImportError
    return URLFinder(path)


def install_url_hook():
    if url_hook not in sys.path_hooks:
        sys.path_hooks.append(url_hook)

    # Ранее проверенный URL мог быть сохранён как путь без импортёра.
    for path in list(sys.path_importer_cache):
        if isinstance(path, str) and path.startswith(("http://", "https://")):
            sys.path_importer_cache.pop(path, None)


install_url_hook()
