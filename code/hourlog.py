"""A log file that only keeps the last hour."""
import logging
import time
from pathlib import Path

KEEP_S = 3600
PRUNE_S = 300               # how often old lines are removed from the file
STAMP = "%Y-%m-%d %H:%M:%S"


def recent(text, now=None):
    """The part of the log from the last hour. Lines without a time, like a traceback, belong to the line before."""
    limit = time.strftime(STAMP, time.localtime((time.time() if now is None else now) - KEEP_S))
    lines = text.replace("\0", "").splitlines(keepends=True)     # a power cut can leave zero bytes
    for i, line in enumerate(lines):
        if line[:2] == "20" and line[4:5] == "-" and line[:19] >= limit:
            return "".join(lines[i:])
    return ""


class HourHandler(logging.FileHandler):
    def __init__(self, file):
        super().__init__(file, encoding="utf-8", errors="replace")
        self.next_prune = 0.0       # the first message removes what is left from earlier

    def emit(self, record):         # called with the handler's lock held
        if time.monotonic() >= self.next_prune:
            self.next_prune = time.monotonic() + PRUNE_S
            try:
                self.prune()
            except OSError:
                self.handleError(record)
        super().emit(record)

    def prune(self):
        file = Path(self.baseFilename)
        if not file.exists():
            return
        old = file.read_text(encoding="utf-8", errors="replace")
        new = recent(old)
        if new == old:
            return
        if self.stream:
            self.stream.close()
            self.stream = None      # FileHandler opens the file again for the next message
        temp = file.with_suffix(".tmp")
        temp.write_text(new, encoding="utf-8")
        temp.replace(file)
