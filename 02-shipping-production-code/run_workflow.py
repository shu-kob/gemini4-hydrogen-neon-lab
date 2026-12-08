"""Use Case 02: Shipping production code with Gemini 4 Neon & Hydrogen.

Demonstrates three developer workflows against a small multi-file Python app:
  1. Cross-File Debugging & Refactoring (Neon high vs. Hydrogen medium comparison)
  2. Rapid Codebase Q&A (Hydrogen low)
  3. Lightweight UI Prototyping (Hydrogen low -> saves standalone HTML dashboard)

Usage:
  .venv/bin/python 02-shipping-production-code/run_workflow.py --dry-run
  .venv/bin/python 02-shipping-production-code/run_workflow.py
  .venv/bin/python 02-shipping-production-code/run_workflow.py --skip-compare
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any

from rich.console import Console
from rich.table import Table

ROOT_DIR = Path(__file__).resolve().parent.parent
LAB_DIR = Path(__file__).resolve().parent
SAMPLE_DIR = LAB_DIR / "sample_app"
sys.path.insert(0, str(ROOT_DIR))

from shared.client import (  # noqa: E402
    HYDROGEN_MODEL,
    NEON_MODEL,
    RunMetrics,
    get_client,
    save_run_log,
    timed_generate,
)

console = Console()


def load_codebase_context() -> str:
    """Bundle all source and test files in sample_app/ into a single prompt block."""
    blocks: list[str] = []
    for path in sorted(SAMPLE_DIR.glob("*.py")):
        content = path.read_text(encoding="utf-8")
        blocks.append(f"=== FILE: sample_app/{path.name} ===\n```python\n{content}\n```")
    return "\n\n".join(blocks)


def run_dry_check() -> None:
    """Run the sample_app unit tests locally to verify the deliberate defects fail."""
    console.rule("[bold magenta]Dry Run: Running sample_app/test_app.py[/bold magenta]")
    proc = subprocess.run(
        [sys.executable, str(SAMPLE_DIR / "test_app.py")],
        capture_output=True,
        text=True,
        check=False,
    )
    console.print(proc.stderr or proc.stdout)
    if proc.returncode != 0:
        console.print(
            "[green]Confirmed: sample_app tests fail as expected due to deliberate cross-file defects.[/green]"
        )
    else:
        console.print("[yellow]Unexpected: sample_app tests passed.[/yellow]")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Use Case 02: Shipping production code with Gemini 4 Neon & Hydrogen"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run sample_app unit tests locally without calling Gemini APIs.",
    )
    parser.add_argument(
        "--skip-compare",
        action="store_true",
        help="Skip running Hydrogen on the cross-file refactoring task (run Neon only).",
    )
    args = parser.parse_args()

    if args.dry_run:
        run_dry_check()
        return

    client = get_client()
    codebase = load_codebase_context()
    metrics: list[RunMetrics] = []
    outputs: dict[str, Any] = {}

    # 1. Cross-File Debugging & Refactoring (Neon)
    refactor_prompt = (
        "Analyze the entire multi-file codebase below. Identify every cross-file bug, "
        "validation gap, and edge-case failure exposed by `test_app.py`. Then output:\n"
        "1. A concise root-cause checklist referencing exact filenames.\n"
        "2. Unified diff patches for `models.py`, `pricing.py`, and `report.py` so all "
        "tests pass cleanly.\n\n"
        f"{codebase}"
    )
    console.rule("[bold cyan]Task 1: Cross-File Debugging & Refactoring[/bold cyan]")
    neon_resp, m_neon = timed_generate(
        client,
        step="refactor:neon",
        model=NEON_MODEL,
        contents=refactor_prompt,
        thinking_level="high",
    )
    metrics.append(m_neon)
    outputs["refactor_neon"] = neon_resp.text
    console.print(f"[green]Neon refactor complete[/green] ({m_neon.latency_sec}s)")

    if not args.skip_compare:
        hyd_refactor_resp, m_hyd_ref = timed_generate(
            client,
            step="refactor:hydrogen",
            model=HYDROGEN_MODEL,
            contents=refactor_prompt,
            thinking_level="medium",
        )
        metrics.append(m_hyd_ref)
        outputs["refactor_hydrogen"] = hyd_refactor_resp.text
        console.print(
            f"[yellow]Hydrogen refactor comparison complete[/yellow] ({m_hyd_ref.latency_sec}s)"
        )

    # 2. Fast Codebase Q&A (Hydrogen, low thinking)
    console.rule("[bold cyan]Task 2: Rapid Codebase Q&A (Hydrogen)[/bold cyan]")
    qa_prompt = (
        "Answer these two developer questions concisely with exact file and function names:\n"
        "Q1: Why does discount code 'VIP20' fail to apply?\n"
        "Q2: What happens when an invoice has zero items?\n\n"
        f"{codebase}"
    )
    qa_resp, m_qa = timed_generate(
        client,
        step="qa:hydrogen",
        model=HYDROGEN_MODEL,
        contents=qa_prompt,
        thinking_level="low",
    )
    metrics.append(m_qa)
    outputs["qa_hydrogen"] = qa_resp.text
    console.print(f"[yellow]Hydrogen Q&A complete[/yellow] ({m_qa.latency_sec}s)")

    # 3. Lightweight UI Prototyping (Hydrogen, low thinking)
    console.rule("[bold cyan]Task 3: Fast UI Prototyping (Hydrogen)[/bold cyan]")
    ui_prompt = (
        "Based on the JSON schema returned by `build_invoice_summary` in `sample_app/report.py`, "
        "generate a clean, self-contained single-file HTML/CSS/JS prototype page that renders "
        "an interactive Invoice Summary Card with sample data and a discount-code simulator. "
        "Output ONLY valid HTML starting with `<!DOCTYPE html>`."
        f"\n\n{codebase}"
    )
    ui_resp, m_ui = timed_generate(
        client,
        step="ui_prototype:hydrogen",
        model=HYDROGEN_MODEL,
        contents=ui_prompt,
        thinking_level="low",
    )
    metrics.append(m_ui)
    html_text = (ui_resp.text or "").strip()
    if html_text.startswith("```"):
        html_text = "\n".join(html_text.splitlines()[1:-1])

    proto_path = LAB_DIR / "logs" / "prototype_dashboard.html"
    proto_path.parent.mkdir(parents=True, exist_ok=True)
    proto_path.write_text(html_text, encoding="utf-8")
    outputs["ui_prototype_path"] = str(proto_path.relative_to(ROOT_DIR))
    console.print(
        f"[yellow]Hydrogen UI prototype saved[/yellow] -> {proto_path} ({m_ui.latency_sec}s)"
    )

    # Summary Table
    table = Table(title="02 Shipping Production Code — Execution Metrics")
    table.add_column("Step", style="cyan")
    table.add_column("Model", style="magenta")
    table.add_column("Thinking", style="yellow")
    table.add_column("Latency (s)", justify="right")
    table.add_column("Total Tokens", justify="right")
    table.add_column("Thought Tokens", justify="right")
    for m in metrics:
        table.add_row(
            m.step,
            m.model,
            str(m.thinking_level),
            f"{m.latency_sec:.3f}",
            str(m.total_tokens),
            str(m.thoughts_tokens),
        )
    console.print(table)

    log_path = save_run_log(
        LAB_DIR / "logs",
        prefix="shipping_code",
        payload={"metrics": [asdict(m) for m in metrics], "outputs": outputs},
    )
    console.print(f"\n[bold green]Saved execution log:[/bold green] {log_path}")


if __name__ == "__main__":
    main()
