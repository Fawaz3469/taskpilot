"""CLI entry point: plan / list / done / init-config."""

from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

from rich.console import Console
from rich.table import Table

from . import __version__
from .config import load_config, write_default_config
from .models import Task
from .parser import parse_dump
from .prioritizer import prioritize
from .scheduler import build_schedule
from .storage import load_plan, mark_done, rollover_tasks, save_plan

console = Console()


def _read_tasks_input(path: str | None) -> str:
    if path:
        return Path(path).read_text(encoding="utf-8")
    if not sys.stdin.isatty():
        return sys.stdin.read()
    console.print(
        "[bold]Dump your tasks[/bold] (one per line or comma-separated). "
        "Finish with Ctrl-D (Ctrl-Z then Enter on Windows):"
    )
    return sys.stdin.read()


def _render(blocks, unscheduled, engine: str) -> None:
    table = Table(title=f"Today's plan  ·  engine: {engine}")
    table.add_column("Time", style="cyan", no_wrap=True)
    table.add_column("ID", style="dim", no_wrap=True)
    table.add_column("Task")
    table.add_column("Deadline", style="magenta")
    for b in blocks:
        table.add_row(
            b.label,
            b.task.id,
            b.task.title + (" [dim](optional)[/dim]" if b.task.optional else ""),
            b.task.deadline or "—",
        )
    console.print(table)
    if unscheduled:
        console.print("[yellow]Didn't fit today:[/yellow] "
                      + ", ".join(f"{t.title} ({t.id})" for t in unscheduled))


def _export_markdown(blocks, unscheduled, out: str | None) -> Path:
    day = datetime.now().date().isoformat()
    path = Path(out) if out else Path(f"plan-{day}.md")
    lines = [f"# Plan for {day}", ""]
    for b in blocks:
        opt = " *(optional)*" if b.task.optional else ""
        lines.append(f"- [ ] **{b.label}** — {b.task.title}{opt} `{b.task.id}`")
    if unscheduled:
        lines += ["", "## Didn't fit"]
        lines += [f"- [ ] {t.title} `{t.id}`" for t in unscheduled]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def cmd_plan(args) -> int:
    raw = _read_tasks_input(args.file)
    tasks = parse_dump(raw)
    if not args.no_rollover:
        leftovers = rollover_tasks()
        for t in leftovers:
            t.id = f"t{len(tasks) + 1}"
            tasks.append(t)
        if leftovers:
            console.print(f"[dim]Rolled over {len(leftovers)} unfinished "
                          f"task(s) from your last plan.[/dim]")
    if not tasks:
        console.print("[red]No tasks found in input.[/red]")
        return 1
    engine = prioritize(tasks)
    blocks, unscheduled = build_schedule(tasks, load_config())
    save_plan(blocks, unscheduled)
    _render(blocks, unscheduled, engine)
    path = _export_markdown(blocks, unscheduled, args.out)
    console.print(f"[green]Exported →[/green] {path}")
    return 0


def cmd_list(_args) -> int:
    data = load_plan()
    if not data:
        console.print("No saved plan. Run [bold]taskpilot plan[/bold] first.")
        return 1
    table = Table(title=f"Plan for {data['date']}")
    table.add_column("ID", style="dim")
    table.add_column("Task")
    table.add_column("Done")
    for e in data["blocks"]:
        t = e["task"]
        table.add_row(t["id"], t["title"], "✓" if t.get("done") else "·")
    for t in data["unscheduled"]:
        table.add_row(t["id"], t["title"] + " (unscheduled)",
                      "✓" if t.get("done") else "·")
    console.print(table)
    return 0


def cmd_done(args) -> int:
    if mark_done(args.task_id):
        console.print(f"[green]✓ {args.task_id} done.[/green]")
        return 0
    console.print(f"[red]Task {args.task_id} not found in saved plan.[/red]")
    return 1


def cmd_init_config(_args) -> int:
    path = write_default_config()
    console.print(f"Config at [bold]{path}[/bold] — edit work hours there.")
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="taskpilot",
                                description="AI-assisted daily task planner.")
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="command", required=True)

    plan = sub.add_parser("plan", help="build today's plan from a task dump")
    plan.add_argument("--file", help="read tasks from a text file")
    plan.add_argument("--out", help="markdown export path")
    plan.add_argument("--no-rollover", action="store_true",
                      help="ignore unfinished tasks from the previous plan")
    plan.set_defaults(func=cmd_plan)

    lst = sub.add_parser("list", help="show the saved plan")
    lst.set_defaults(func=cmd_list)

    done = sub.add_parser("done", help="mark a task done")
    done.add_argument("task_id")
    done.set_defaults(func=cmd_done)

    init = sub.add_parser("init-config", help="create ~/.taskpilot/config.yaml")
    init.set_defaults(func=cmd_init_config)

    args = p.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
