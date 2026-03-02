import logging
import json
from datetime import datetime, timezone


class StructuredLogger:
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)

    def _log(self, level: str, event: str, **kwargs):
        record = {"timestamp": datetime.now(timezone.utc).isoformat(), "level": level, "event": event, **kwargs}
        getattr(self.logger, level.lower())(json.dumps(record))

    def info(self, event: str, **kwargs): self._log("INFO", event, **kwargs)
    def warning(self, event: str, **kwargs): self._log("WARNING", event, **kwargs)
    def error(self, event: str, **kwargs): self._log("ERROR", event, **kwargs)


def setup_logging():
    logging.basicConfig(level=logging.INFO, format="%(message)s")


def get_logger(name: str) -> StructuredLogger:
    return StructuredLogger(name)


logger = StructuredLogger("flowleave")
