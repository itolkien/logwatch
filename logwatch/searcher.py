"""Log search."""
import re
from pathlib import Path
from typing import List, Optional, Dict


class LogSearcher:
    def __init__(self, files: List[str], pattern: str, levels: Optional[List[str]] = None, context: int = 2):
        self.files = [Path(f) for f in files]
        self.pattern = pattern
        self.levels = [l.upper() for l in (levels or [])]
        self.context = context
        try:
            self.regex = re.compile(pattern)
        except re.error:
            raise ValueError("Invalid regex")
        self.parser = __import__("logwatch.parser", fromlist=["LogParser"]).LogParser()
    
    def search(self) -> List[Dict]:
        results = []
        for fp in self.files:
            if fp.exists():
                results.extend(self._search_file(fp))
        return results
    
    def _search_file(self, fp: Path) -> List[Dict]:
        results = []
        try:
            with open(fp) as f:
                lines = f.readlines()
            
            for i, line in enumerate(lines):
                line = line.rstrip("\r\n")
                if not line or not self.regex.search(line):
                    continue
                parsed = self.parser.parse_line(line)
                if self.levels and parsed:
                    lvl = (parsed.get("level") or "").upper()
                    if lvl and lvl not in self.levels:
                        continue
                before = [lines[j].rstrip("\r\n") for j in range(max(0, i - self.context), i)]
                after = [lines[j].rstrip("\r\n") for j in range(i + 1, min(len(lines), i + self.context + 1))]
                results.append({"line": line, "before": before, "after": after})
        except Exception:
            pass
        return results