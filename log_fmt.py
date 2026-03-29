#!/usr/bin/env python3
"""Structured logging formatter."""
import json, time, sys

LEVELS = {"DEBUG": 10, "INFO": 20, "WARN": 30, "ERROR": 40, "FATAL": 50}
COLORS = {"DEBUG": "\033[36m", "INFO": "\033[32m", "WARN": "\033[33m", "ERROR": "\033[31m", "FATAL": "\033[35m"}
RESET = "\033[0m"

class Logger:
    def __init__(self, name="root", level="DEBUG", format="text"):
        self.name = name
        self.level = LEVELS.get(level, 0)
        self.format = format
        self._handlers = []

    def _log(self, level, msg, **extra):
        if LEVELS.get(level, 0) < self.level:
            return
        record = {"time": time.strftime("%Y-%m-%dT%H:%M:%S"), "level": level,
                  "logger": self.name, "msg": msg, **extra}
        if self.format == "json":
            line = json.dumps(record)
        elif self.format == "color":
            c = COLORS.get(level, "")
            line = f"{record['time']} {c}{level:5s}{RESET} [{self.name}] {msg}"
            if extra:
                line += " " + " ".join(f"{k}={v}" for k, v in extra.items())
        else:
            line = f"{record['time']} {level:5s} [{self.name}] {msg}"
            if extra:
                line += " " + " ".join(f"{k}={v}" for k, v in extra.items())
        for handler in self._handlers:
            handler(line)
        return line

    def add_handler(self, fn):
        self._handlers.append(fn)

    def debug(self, msg, **kw): return self._log("DEBUG", msg, **kw)
    def info(self, msg, **kw): return self._log("INFO", msg, **kw)
    def warn(self, msg, **kw): return self._log("WARN", msg, **kw)
    def error(self, msg, **kw): return self._log("ERROR", msg, **kw)
    def fatal(self, msg, **kw): return self._log("FATAL", msg, **kw)

if __name__ == "__main__":
    log = Logger("app", format="color")
    log.add_handler(print)
    log.info("Server started", port=8080)
    log.warn("High memory", usage="85%")
    log.error("Connection failed", host="db.local")

def test():
    lines = []
    log = Logger("test", format="text")
    log.add_handler(lines.append)
    log.info("hello", key="val")
    assert len(lines) == 1
    assert "INFO" in lines[0]
    assert "hello" in lines[0]
    assert "key=val" in lines[0]
    # JSON
    log2 = Logger("j", format="json")
    result = log2.info("test")
    parsed = json.loads(result)
    assert parsed["msg"] == "test"
    assert parsed["level"] == "INFO"
    # Level filtering
    log3 = Logger("f", level="WARN")
    assert log3.debug("skip") is None
    assert log3.warn("show") is not None
    # Color format
    log4 = Logger("c", format="color")
    line = log4.error("bad")
    assert "\033[31m" in line
    print("  log_fmt: ALL TESTS PASSED")
