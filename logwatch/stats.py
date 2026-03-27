"""Log statistics."""
import re
from pathlib import Path
from typing import Dict, List
from collections import Counter


class LogStats:
    def __init__(self, files: List[str]):
        self.files = [Path(f) for f in files]
        from logwatch.parser import LogParser
        self.parser = LogParser()
    
    def generate(self) -> Dict:
        report = {"files": [str(f) for f in self.files], "total_lines": 0, "level_distribution": {}, "top_errors": []}
        lines = []
        
        for fp in self.files:
            if not fp.exists():
                continue
            try:
                with open(fp) as f:
                    for line in f:
                        line = line.strip()
                        if not line:
                            continue
                        parsed = self.parser.parse_line(line)
                        lvl = ((parsed.get("level") or "UNKNOWN") if parsed else "UNKNOWN").upper()
                        lines.append((line, lvl))
            except Exception:
                continue
        
        report["total_lines"] = len(lines)
        
        counts = Counter(l for _, l in lines)
        total = len(lines) or 1
        for lvl, cnt in counts.items():
            report["level_distribution"][lvl] = {"count": cnt, "percentage": round((cnt / total) * 100, 1)}
        
        # Get error lines
        error_lines = [ln for ln, lv in lines if lv in ["ERROR", "CRITICAL"]]
        
        patterns: Dict[str, int] = {}
        for line in error_lines:
            cleaned = re.sub(r"\d{4}-\d{2}-\d{2}[T\s]\d{2}:\d{2}:\d{2}", "", line)
            m = re.search(r"(Error|Exception|Failed|Invalid):\s*(.+?)(?:\s+at|\s*$|$)", cleaned, re.I)
            pattern = m.group(2)[:50] if m else line[:50]
            patterns[pattern] = patterns.get(pattern, 0) + 1
        
        report["top_errors"] = [{"pattern": p, "count": c} for p, c in sorted(patterns.items(), key=lambda x: -x[1])[:10]]
        return report