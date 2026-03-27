#!/usr/bin/env python3
"""LogWatch - Log monitoring CLI."""

import sys
from pathlib import Path
from typing import Optional, List
import typer
from rich.console import Console
from rich.table import Table

from logwatch import watcher, searcher, stats as logstats, parser as logparser

app = typer.Typer(name="logwatch")
console = Console()


@app.command()
def watch(
    files: List[str] = typer.Argument(..., help="Log files to watch"),
    level: Optional[List[str]] = typer.Option(None, "--level", "-l"),
    pattern: Optional[str] = typer.Option(None, "--pattern", "-p"),
) -> None:
    """Watch logs in real-time."""
    try:
        levels = level or ["INFO", "ERROR", "WARNING"]
        w = watcher.LogWatcher(files, levels, pattern)
        console.print(f"[green]Watching {len(files)} file(s)...[/green]")
        console.print("[dim]Ctrl+C to stop[/dim]\n")
        w.run()
    except KeyboardInterrupt:
        console.print("\n[yellow]Stopped[/yellow]")
    except FileNotFoundError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(1)


@app.command()
def search(
    files: List[str] = typer.Argument(..., help="Log files to search"),
    pattern: str = typer.Option(..., "--pattern", "-p"),
    level: Optional[List[str]] = typer.Option(None, "--level", "-l"),
    context: int = typer.Option(2, "--context", "-c"),
) -> None:
    """Search logs."""
    if not pattern:
        console.print("[red]--pattern required[/red]")
        raise typer.Exit(1)
    
    try:
        s = searcher.LogSearcher(files, pattern, level, context)
        results = s.search()
        
        if not results:
            console.print("[yellow]No matches[/yellow]")
            return
        
        for r in results:
            for line in r.get("before", []):
                console.print(f"[dim]{line}[/dim]")
            console.print(r["line"])
            for line in r.get("after", []):
                console.print(f"[dim]{line}[/dim]")
            console.print()
    except Exception as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(1)


@app.command()
def stats(files: List[str] = typer.Argument(..., help="Log files to analyze")) -> None:
    """Show log statistics."""
    try:
        report = logstats.LogStats(files).generate()
        
        console.print(f"\n[bold]Log Analysis[/bold]")
        console.print(f"File: {', '.join(files)}")
        console.print(f"Lines: {report['total_lines']:,}\n")
        
        table = Table(show_header=True)
        table.add_column("Level")
        table.add_column("Count", justify="right")
        table.add_column("%", justify="right")
        
        for lvl, data in report["level_distribution"].items():
            table.add_row(lvl, f"{data['count']:,}", f"{data['percentage']:.1f}%")
        
        console.print(table)
        
        if report["top_errors"]:
            console.print("\n[bold]Top Errors:[/bold]")
            for i, e in enumerate(report["top_errors"][:10], 1):
                console.print(f"  {i}. {e['pattern'][:50]}: {e['count']}")
    except Exception as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(1)


@app.command()
def tail(files: List[str] = typer.Argument(..., help="Files to tail"), lines: int = typer.Option(20, "-n")) -> None:
    """Show last N lines."""
    p = logparser.LogParser()
    for fp in files:
        path = Path(fp)
        if not path.exists():
            console.print(f"[red]{fp} not found[/red]")
            continue
        console.print(f"[bold]==>{fp}<==[/bold]")
        with open(path) as f:
            for line in f.readlines()[-lines:]:
                parsed = p.parse_line(line.strip())
                lvl = (parsed.get("level") if parsed else "INFO") or "INFO"
                console.print(p.colorize(line.strip(), lvl))


@app.command()
def validate(file: str = typer.Argument(..., help="File to validate")) -> None:
    """Validate log format."""
    path = Path(file)
    if not path.exists():
        console.print(f"[red]File not found[/red]")
        raise typer.Exit(1)
    
    p = logparser.LogParser()
    ok, total = 0, 0
    
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            total += 1
            if p.parse_line(line):
                ok += 1
    
    console.print(f"\n[bold]Validation[/bold]")
    console.print(f"Lines: {total}")
    console.print(f"[green]Parsed: {ok}[/green]")
    console.print(f"[yellow]Failed: {total - ok}[/yellow]")
    
    fmt = p.detect_format(path)
    if fmt:
        console.print(f"\nFormat: {fmt}")


if __name__ == "__main__":
    app()