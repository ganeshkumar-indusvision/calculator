"""Single atomic write class: pass any args; it performs the save."""

import json
import os
import threading
from pathlib import Path


class AtomicWriter:
    def __init__(self, encoding: str = "utf-8") -> None:
        """Set text encoding used for atomic writes.
        Input: `encoding` string codec name.
        Output: sets `self.encoding`; returns None.
        """
        self.encoding = encoding

    def write_text(self, path, text: str) -> None:
        """Atomically write plain text to a file path.
        Input: `path` target file, `text` string content.
        Output: writes file atomically; returns None.
        """
        self._atomic_replace(Path(path), text)

    def write_json(self, path, data,indent: int = 2) -> None:
        """Serialize data as JSON and write atomically.
        Input: `path` target file, `data` JSON object, optional `indent`.
        Output: writes JSON atomically; returns None.
        """
        self._atomic_replace(Path(path), json.dumps(data, indent=indent))

    def _atomic_replace(self, path: Path, text: str) -> None:
        """Write to a temp file then replace target atomically.
        Input: `path` Path object, `text` string content.
        Output: replaces `path` safely, cleaning temp file on OSError.
        """
        path.parent.mkdir(parents=True, exist_ok=True)
        temp_file = path.with_name(path.name + f".{threading.get_ident()}.tmp")
        try:
            with open(temp_file, "w", encoding=self.encoding) as f:
                f.write(text)
            os.replace(temp_file, path)
        except OSError:
            try:
                os.unlink(temp_file)
            except OSError:
                pass
            raise
