"""File watcher."""
import time
from pathlib import Path
from typing import List, Optional, Dict, Any


class LogWatcher:
    def __init__(self, files: List[str], levels: List[str], pattern: Optional[str] = None):
        self.files = [Path(f) for f in files]
        self.levels = [l.upper() for l in levels]
        self.pattern = pattern
        self.positions = {f: f.stat().st_size if f.exists() else 0 for f in self.files}
        self.parser = __import__("logwatch.parser", fromlist=["LogParser"]).LogParser()
    
    def read(self, fp: Path) -> List[str]:
        if not fp.exists():
            return []
        sz = fp.stat().st_size
        last = self.positions.get(fp, 0)
        if sz <= last:
            self.positions[fp] = 0
            return []
        try:
            with open(fp) as f:
                f.seek(last)
                lines = f.readlines()
                self.positions[fp] = f.tell()
            return lines
        except Exception:
            return []
    
    def include(self, line: str, parsed: Optional[Dict]) -> bool:
        if parsed and self.levels:
            lvl = (parsed.get("level") or "").upper()
            if lvl and lvl not in self.levels:
                return False
        if self.pattern:
            import re
            try:
                if not re.search(self.pattern, line):
                    return False
            except re.error:
                pass
        return True
    
    def run(self) -> None:
        from rich.console import Console
        console = Console()
        try:
            while True:
                for fp in self.files:
                    for line in self.read(fp):
                        line = line.rstrip("\r\n")
                        if not line:
                            continue
                        parsed = self.parser.parse_line(line)
                        if not self.include(line, parsed):
                            continue
                        lvl = (parsed.get("level") if parsed else "INFO") or "INFO"
                        console.print(self.parser.colorize_line(line, lvl))
                time.sleep(0.1)
        except KeyboardInterrupt:
            pass