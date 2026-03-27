"""Log parser."""
import re
import json
from typing import Dict, Optional
from pathlib import Path


class LogParser:
    PATTERNS = {
        "python": re.compile(r"^(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}(?:,\d{3})?)\s+-\s+[\w\.]+\s+-\s+([A-Z]+)\s+-\s+(.*)"),
        "iso": re.compile(r"^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z?)\s+([A-Z]+)\s+(.*)"),
    }
    
    LEVELS = {"trace": "TRACE", "debug": "DEBUG", "info": "INFO", "warn": "WARNING", "warning": "WARNING", "error": "ERROR", "err": "ERROR", "critical": "CRITICAL", "fatal": "CRITICAL"}
    
    def parse_line(self, line: str) -> Optional[Dict]:
        line = line.strip()
        if not line:
            return None
        
        if line.startswith("{") and line.endswith("}"):
            try:
                data = json.loads(line)
                lvl = data.get("level", "INFO")
                if isinstance(lvl, int):
                    lvl = {10: "DEBUG", 20: "INFO", 30: "WARNING", 40: "ERROR", 50: "CRITICAL"}.get(lvl, "INFO")
                return {"timestamp": data.get("timestamp"), "level": str(lvl).upper(), "message": data.get("message", str(data))}
            except json.JSONDecodeError:
                pass
        
        for name, pat in self.PATTERNS.items():
            m = pat.match(line)
            if m:
                lvl = self.LEVELS.get(m.group(2).lower(), "INFO")
                return {"timestamp": m.group(1), "level": lvl, "message": m.group(3), "format": name}
        
        lvl = "INFO"
        for k, v in self.LEVELS.items():
            if k in line.lower():
                lvl = v
                break
        return {"timestamp": None, "level": lvl, "message": line, "format": "plain"}
    
    def colorize(self, line: str, level: str = "INFO") -> str:
        from rich.text import Text
        colors = {"DEBUG": "dim", "INFO": "cyan", "WARNING": "yellow", "ERROR": "red", "CRITICAL": "bold red"}
        return Text(line, style=colors.get(level.upper(), "white"))
    
    def detect_format(self, fp: Path) -> Optional[str]:
        try:
            with open(fp) as f:
                sample = [f.readline() for _ in range(10)]
            counts = {}
            for line in sample:
                if not line.strip():
                    continue
                for name, pat in self.PATTERNS.items():
                    if pat.match(line.strip()):
                        counts[name] = counts.get(name, 0) + 1
            return max(counts, key=counts.get) if counts else None
        except Exception:
            return None