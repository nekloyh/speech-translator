import logging

from pythonjsonlogger.json import JsonFormatter


def configure_json_logging(level: int = logging.INFO) -> None:
    handler = logging.StreamHandler()
    handler.setFormatter(
        JsonFormatter(
            "{asctime} {levelname} {name} {message}",
            style="{",
        )
    )
    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(level)
