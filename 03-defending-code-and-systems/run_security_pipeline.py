"""Use Case 03: Defending code and systems with Gemini 4 Hydrogen & Neon.

Two-stage defensive security pipeline over intentionally vulnerable sample files:
  Stage 1 — Fast Triage (Hydrogen, low thinking):
    Scans all target files and returns structured JSON findings with CWE and severity.
  Stage 2 — Deep Root-Cause Analysis & Patch Generation (Neon, high thinking):
    Analyzes high/critical triaged findings, explains risk paths, and emits
    unified diff remediation patches plus regression test recommendations.

Usage:
  .venv/bin/python 03-defending-code-and-systems/run_security_pipeline.py --dry-run
  .venv/bin/python 03-defending-code-and-systems/run_security_pipeline.py
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field
from rich.console import Console
from rich.table import Table

ROOT_DIR = Path(__file__).resolve().parent.parent
LAB_DIR = Path(__file__).resolve().parent
TARGET_DIR = LAB_DIR / "vulnerable_app"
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


class Finding(BaseModel):
    """Single security finding produced by Hydrogen triage."""

    finding_id: str = Field(description="Short ID such as SEC-001")
    file: str = Field(description="Relative file path inside vulnerable_app/")
    line_hint: str = Field(description="Approximate line number or symbol name")
    cwe: str = Field(description="CWE identifier, e.g., CWE-89")
    severity: Literal["critical", "high", "medium", "low"]
    title: str
    summary: str
    escalate_to_neon: bool = Field(
        description="True if this finding warrants deep root-cause analysis and patching"
    )


class TriageReport(BaseModel):
    """Structured triage output from Gemini 4 Hydrogen."""

    scanned_files: list[str]
    findings: list[Finding]


def load_target_files() -> tuple[list[str], str]:
    """Read all files in vulnerable_app/ with line numbers for accurate citations."""
    names: list[str] = []
    blocks: list[str] = []
    for path in sorted(TARGET_DIR.iterdir()):
        if not path.is_file():
            continue
        rel = f"vulnerable_app/{path.name}"
        names.append(rel)
        numbered_lines = [
            f"{idx:02d}: {line}"
            for idx, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
        ]
        blocks.append(f"=== FILE: {rel} ===\n" + "\n".join(numbered_lines))
    return names, "\n\n".join(blocks)


def run_dry_check() -> None:
    """List scan targets locally without making API calls."""
    names, bundle = load_target_files()
    console.rule("[bold magenta]Dry Run: Security Scan Targets[/bold magenta]")
    console.print(f"Target files ({len(names)}): {', '.join(names)}")
    console.print(f"Total context size: {len(bundle)} chars")
    console.print("[green]Target bundle loaded successfully.[/green]")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Use Case 03: Security triage (Hydrogen) -> Patching (Neon)"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Inspect target files locally without calling Gemini APIs.",
    )
    args = parser.parse_args()

    if args.dry_run:
        run_dry_check()
        return

    client = get_client()
    file_names, source_bundle = load_target_files()
    metrics: list[RunMetrics] = []

    # Stage 1: Fast Triage with Gemini 4 Hydrogen
    console.rule("[bold cyan]Stage 1: Fast Vulnerability Triage (Hydrogen)[/bold cyan]")
    triage_resp, m_triage = timed_generate(
        client,
        step="stage1:triage:hydrogen",
        model=HYDROGEN_MODEL,
        contents=(
            "Perform a rapid defensive security triage on the following files. "
            "Identify SQL injection, authentication/authorization flaws, hardcoded secrets, "
            "and insecure production configuration settings. Mark critical/high findings "
            "with `escalate_to_neon=true`.\n\n"
            f"{source_bundle}"
        ),
        thinking_level="low",
        response_mime_type="application/json",
        response_schema=TriageReport,
    )
    metrics.append(m_triage)
    triage = TriageReport.model_validate_json(triage_resp.text)

    triage_table = Table(title=f"Hydrogen Triage Results ({m_triage.latency_sec}s)")
    triage_table.add_column("ID", style="cyan")
    triage_table.add_column("Severity", style="red")
    triage_table.add_column("CWE", style="magenta")
    triage_table.add_column("File / Line")
    triage_table.add_column("Title")
    triage_table.add_column("Escalate", justify="center")
    for f in triage.findings:
        triage_table.add_row(
            f.finding_id,
            f.severity.upper(),
            f.cwe,
            f"{f.file} ({f.line_hint})",
            f.title,
            "YES" if f.escalate_to_neon else "no",
        )
    console.print(triage_table)

    escalated = [f.model_dump() for f in triage.findings if f.escalate_to_neon]

    # Stage 2: Deep Root-Cause Analysis & Unified Diff Patching with Gemini 4 Neon
    console.rule(
        "[bold cyan]Stage 2: Root-Cause Analysis & Patch Generation (Neon)[/bold cyan]"
    )
    patch_resp, m_patch = timed_generate(
        client,
        step="stage2:patch:neon",
        model=NEON_MODEL,
        contents=(
            "You are a senior application security engineer. Based on the triaged "
            "high/critical findings below and the original source files, produce:\n"
            "1. Concise root-cause & impact summary per finding.\n"
            "2. Production-safe unified diff patches for `auth.py`, `db.py`, and `config.yaml`.\n"
            "3. A minimal pytest/unittest security regression checklist to prevent re-introduction.\n\n"
            f"Escalated triage findings:\n{json.dumps(escalated, ensure_ascii=False, indent=2)}\n\n"
            f"Original source files:\n{source_bundle}"
        ),
        thinking_level="high",
    )
    metrics.append(m_patch)
    console.print(
        f"[green]Neon root-cause analysis & patch complete[/green] ({m_patch.latency_sec}s)"
    )

    # Metrics table
    m_table = Table(title="03 Defending Code & Systems — Pipeline Metrics")
    m_table.add_column("Stage", style="cyan")
    m_table.add_column("Model", style="magenta")
    m_table.add_column("Thinking", style="yellow")
    m_table.add_column("Latency (s)", justify="right")
    m_table.add_column("Total Tokens", justify="right")
    m_table.add_column("Thought Tokens", justify="right")
    for m in metrics:
        m_table.add_row(
            m.step,
            m.model,
            str(m.thinking_level),
            f"{m.latency_sec:.3f}",
            str(m.total_tokens),
            str(m.thoughts_tokens),
        )
    console.print(m_table)

    log_path = save_run_log(
        LAB_DIR / "logs",
        prefix="security_pipeline",
        payload={
            "scanned_files": file_names,
            "triage": triage.model_dump(),
            "neon_remediation": patch_resp.text,
            "metrics": [asdict(m) for m in metrics],
        },
    )
    console.print(f"\n[bold green]Saved execution log:[/bold green] {log_path}")


if __name__ == "__main__":
    main()
