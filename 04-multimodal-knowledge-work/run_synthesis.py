"""Use Case 04: Grounding multimodal knowledge work with Gemini 4 Hydrogen & Neon.

Synthesizes heterogeneous enterprise sources (Markdown spec, CSV metrics, plain-text
meeting notes, plus any optional PNG/JPEG diagrams in `sample_data/`) into a grounded
comparison report with explicit `[filename:section/row]` citations:
  Stage 1 — Fast Per-Source Fact Extraction (Hydrogen, low thinking)
  Stage 2 — Cross-Format Discrepancy Detection & Grounded Report (Neon, high thinking)
  Optional — Direct Hydrogen synthesis comparison to contrast grounding depth & speed.

Usage:
  .venv/bin/python 04-multimodal-knowledge-work/run_synthesis.py --dry-run
  .venv/bin/python 04-multimodal-knowledge-work/run_synthesis.py
  .venv/bin/python 04-multimodal-knowledge-work/run_synthesis.py --skip-compare
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any

from google.genai import types
from pydantic import BaseModel, Field
from rich.console import Console
from rich.table import Table

ROOT_DIR = Path(__file__).resolve().parent.parent
LAB_DIR = Path(__file__).resolve().parent
DATA_DIR = LAB_DIR / "sample_data"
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


class ExtractedFact(BaseModel):
    """Single grounded fact extracted from one source document."""

    location: str = Field(description="Section header, CSV row, or timestamp")
    claim_or_metric: str = Field(description="Concise factual statement or numeric metric")


class SourceDigest(BaseModel):
    """Structured extraction output produced by Hydrogen for one document."""

    source_file: str
    format_type: str
    key_facts: list[ExtractedFact]


def load_sources() -> tuple[list[dict[str, Any]], list[tuple[str, types.Part]]]:
    """Load text-based sources and optional binary image assets from sample_data/."""
    text_sources: list[dict[str, Any]] = []
    image_parts: list[tuple[str, types.Part]] = []

    for path in sorted(DATA_DIR.iterdir()):
        if not path.is_file():
            continue
        suffix = path.suffix.lower()
        if suffix in (".md", ".csv", ".txt", ".json"):
            content = path.read_text(encoding="utf-8")
            text_sources.append(
                {
                    "filename": path.name,
                    "format": suffix.lstrip("."),
                    "content": content,
                    "lines": len(content.splitlines()),
                }
            )
        elif suffix in (".png", ".jpg", ".jpeg"):
            mime = "image/png" if suffix == ".png" else "image/jpeg"
            image_parts.append(
                (path.name, types.Part.from_bytes(data=path.read_bytes(), mime_type=mime))
            )
    return text_sources, image_parts


def run_dry_check() -> None:
    """Inspect all heterogeneous input documents locally without API calls."""
    text_sources, image_parts = load_sources()
    console.rule("[bold magenta]Dry Run: Heterogeneous Knowledge Sources[/bold magenta]")
    table = Table(title="Loaded Documents in sample_data/")
    table.add_column("File", style="cyan")
    table.add_column("Format", style="magenta")
    table.add_column("Lines / Type", justify="right")
    for src in text_sources:
        table.add_row(src["filename"], src["format"], f"{src['lines']} lines")
    for name, _ in image_parts:
        table.add_row(name, "image", "binary multimodal part")
    console.print(table)
    console.print("[green]All sample sources loaded successfully.[/green]")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Use Case 04: Grounded multimodal knowledge synthesis"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Verify local sample_data/ files without calling Gemini APIs.",
    )
    parser.add_argument(
        "--skip-compare",
        action="store_true",
        help="Skip the Hydrogen-only synthesis comparison run.",
    )
    args = parser.parse_args()

    if args.dry_run:
        run_dry_check()
        return

    client = get_client()
    text_sources, image_parts = load_sources()
    metrics: list[RunMetrics] = []

    # Stage 1: Fast per-source structured extraction with Hydrogen
    console.rule("[bold cyan]Stage 1: Per-Source Fact Extraction (Hydrogen)[/bold cyan]")
    digests: list[dict[str, Any]] = []
    for src in text_sources:
        resp, m = timed_generate(
            client,
            step=f"stage1:extract:{src['filename']}",
            model=HYDROGEN_MODEL,
            contents=(
                f"Extract all key quantitative targets, metrics, policy rules, and claims "
                f"from `{src['filename']}` ({src['format']}). Cite the exact section, "
                f"CSV row/month, or meeting timestamp for each fact.\n\n"
                f"=== {src['filename']} ===\n{src['content']}"
            ),
            thinking_level="low",
            response_mime_type="application/json",
            response_schema=SourceDigest,
        )
        metrics.append(m)
        digest = SourceDigest.model_validate_json(resp.text)
        digests.append(digest.model_dump())
        console.print(
            f"[yellow]Extracted[/yellow] {src['filename']} -> "
            f"{len(digest.key_facts)} facts ({m.latency_sec}s)"
        )

    # Build unified multimodal synthesis prompt
    raw_bundle = "\n\n".join(
        f"=== SOURCE: {s['filename']} ({s['format']}) ===\n{s['content']}"
        for s in text_sources
    )
    synthesis_instruction = (
        "You are an enterprise governance analyst. Cross-check all provided sources "
        "(Markdown specification, CSV metrics, plain-text meeting notes, and any attached "
        "images) together with the extracted fact digests.\n\n"
        "Produce a concise Markdown executive report with:\n"
        "1. **Spec vs. Actual Comparison Table** (Target vs. Jul/Aug/Sep actuals vs. Status).\n"
        "2. **Detected Discrepancies & Policy Violations** — explicitly flag any mismatch "
        "between executive assumptions, CSV data, and specification rules.\n"
        "3. **Recommended Actions** (short numbered list).\n\n"
        "CRITICAL GROUNDING RULE: Every factual claim or number MUST include an inline "
        "citation in the exact format `[filename:section/row/timestamp]`.\n\n"
        f"Extracted Digests:\n{json.dumps(digests, ensure_ascii=False, indent=2)}\n\n"
        f"Raw Sources:\n{raw_bundle}"
    )

    multimodal_contents: list[Any] = [synthesis_instruction]
    for img_name, img_part in image_parts:
        multimodal_contents.append(f"Attached visual asset: {img_name}")
        multimodal_contents.append(img_part)

    # Stage 2: Deep Cross-Format Synthesis with Neon
    console.rule("[bold cyan]Stage 2: Cross-Format Grounded Synthesis (Neon)[/bold cyan]")
    neon_resp, m_neon = timed_generate(
        client,
        step="stage2:synthesize:neon",
        model=NEON_MODEL,
        contents=multimodal_contents,
        thinking_level="high",
    )
    metrics.append(m_neon)
    report_path = LAB_DIR / "logs" / "grounded_report_neon.md"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(neon_resp.text or "", encoding="utf-8")
    console.print(
        f"[green]Neon grounded report saved[/green] -> {report_path} ({m_neon.latency_sec}s)"
    )

    hydrogen_report: str | None = None
    if not args.skip_compare:
        hyd_resp, m_hyd = timed_generate(
            client,
            step="stage2:synthesize:hydrogen",
            model=HYDROGEN_MODEL,
            contents=multimodal_contents,
            thinking_level="medium",
        )
        metrics.append(m_hyd)
        hydrogen_report = hyd_resp.text
        hyd_path = LAB_DIR / "logs" / "grounded_report_hydrogen.md"
        hyd_path.write_text(hydrogen_report or "", encoding="utf-8")
        console.print(
            f"[yellow]Hydrogen comparison report saved[/yellow] -> {hyd_path} ({m_hyd.latency_sec}s)"
        )

    # Metrics summary table
    m_table = Table(title="04 Multimodal Knowledge Work — Execution Metrics")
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
        prefix="multimodal_synthesis",
        payload={
            "sources": [s["filename"] for s in text_sources] + [n for n, _ in image_parts],
            "digests": digests,
            "neon_report": neon_resp.text,
            "hydrogen_report": hydrogen_report,
            "metrics": [asdict(m) for m in metrics],
        },
    )
    console.print(f"\n[bold green]Saved execution log:[/bold green] {log_path}")


if __name__ == "__main__":
    main()
