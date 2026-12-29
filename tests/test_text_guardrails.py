"""Customer-facing claim lint, pro-forma wording, and secret checks.

These tests replace the prose rules that forbade peak-reduction benefits,
guaranteed savings, tax wording on the assessment page, and committed secrets.
"""

from __future__ import annotations

import json
import re
import subprocess
import unittest
from pathlib import Path

from app.assessment.analysis import run_assessment
from app.assessment.html_report import render_html
from app.benchmarks.enterprise_benchmark import markdown_report

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE_LOAD = ROOT / "examples" / "assessment" / "EXAMPLE_15min_load.csv"
EXAMPLE_OMIE = ROOT / "examples" / "assessment" / "EXAMPLE_omie_marginalpdbc.txt"

PEAK_BENEFIT = re.compile(
    r"peak[\s-]?shaving|shave(?:s|d)? the peak|"
    r"reduc(?:e|es|ing) the peak|cut(?:s|ting)? the peak|lower(?:s|ing) the peak",
    re.IGNORECASE,
)
SAVINGS_PROMISE = re.compile(
    r"guaranteed savings|savings guarantee|savings garantid",
    re.IGNORECASE,
)
NEGATION = re.compile(
    r"\b(no|not|never|without|sem|não|nao)\b|\bdo not\b",
    re.IGNORECASE,
)
PEAK_ZERO = re.compile(
    r"0[.,]0+\s*kW|did not decrease|does not sell|not for sale",
    re.IGNORECASE,
)
PEAK_NONZERO = re.compile(
    r"(?:peak reduction|redução de ponta|reducao de ponta)"
    r"[^.\n]{0,40}[1-9]\d*(?:[.,]\d+)?\s*kW",
    re.IGNORECASE,
)
PEAK_PHRASE = re.compile(
    r"peak reduction|redução de ponta|reducao de ponta",
    re.IGNORECASE,
)
TAX_WORD = re.compile(
    r"\b(IVA|IEC|VAT|tax|taxes|imposto|impostos)\b",
    re.IGNORECASE,
)
_SK = "sk-"
LIVE_KEY = re.compile(
    "AKIA" + r"[0-9A-Z]{16}|"
    "-----BEGIN " + r"[A-Z ]*PRIVATE KEY-----|"
    "gh" + r"p_[A-Za-z0-9]{20,}|"
    "github_" + "pat_|"
    + _SK + "proj-|"
    + _SK + "live-|"
    + "xo" + r"x[baprs]-"
)
ENV_NAME = re.compile(r"(^|/)\.env($|\.)")
ENV_ALLOW = {".env.example", ".env.local.template"}

TEXT_SUFFIXES = {".py", ".md", ".json", ".yml", ".yaml", ".toml", ".txt", ".html"}
SCAN_ROOTS = (
    "app",
    "agentic_loops",
    "tests",
    "enterprise",
    "docs",
    ".github",
    ".agents",
    "scripts",
)
SCAN_ROOT_FILES = {
    "AGENTS.md",
    "README.md",
    "README_AGENTIC.md",
    "llms.txt",
    "requirements.txt",
    "PROGRESS.md",
}


def customer_files() -> list[Path]:
    paths = [ROOT / "README.md", ROOT / "llms.txt"]
    enterprise = ROOT / "enterprise"
    paths.extend(enterprise.rglob("*.md"))
    paths.extend(enterprise.rglob("*.html"))
    return [path for path in paths if path.is_file()]


def claim_violations(path: Path, text: str) -> list[str]:
    violations = []
    for number, line in enumerate(text.splitlines(), start=1):
        if PEAK_BENEFIT.search(line) and not NEGATION.search(line):
            violations.append(f"{path}:{number}: peak-reduction benefit")
        if SAVINGS_PROMISE.search(line) and not NEGATION.search(line):
            violations.append(f"{path}:{number}: guaranteed-savings claim")
    if PEAK_PHRASE.search(text):
        if not PEAK_ZERO.search(text):
            violations.append(f"{path}: peak reduction without a zero or a denial")
        if PEAK_NONZERO.search(text):
            violations.append(f"{path}: non-zero peak reduction")
    return violations


def visible_proforma(page: str) -> str:
    return re.sub(
        r'<script type="application/json" id="enerwise-assessment">.*?</script>',
        "",
        page,
        flags=re.DOTALL,
    )


def tracked_files() -> list[str]:
    output = subprocess.check_output(["git", "ls-files"], cwd=ROOT, text=True)
    return [line for line in output.splitlines() if line]


class CustomerClaimTests(unittest.TestCase):
    def test_customer_facing_text_makes_no_peak_or_savings_promise(self):
        violations = []
        for path in customer_files():
            violations.extend(
                claim_violations(path.relative_to(ROOT), path.read_text(encoding="utf-8"))
            )
        self.assertEqual(violations, [])

    def test_published_benchmark_figures_match_the_json(self):
        summary = json.loads(
            (ROOT / "enterprise" / "evidence" / "benchmark_summary.json").read_text(
                encoding="utf-8"
            )
        )
        scenario = next(
            item for item in summary["scenarios"] if item["scenario"] == "commercial_120kwh"
        )
        self.assertEqual(scenario["maximum_monthly_peak_reduction_kw"], 0.0)
        one_pager = (ROOT / "enterprise" / "ONE_PAGER.md").read_text(encoding="utf-8")
        self.assertIn(f"{summary['metadata']['records']:,}", one_pager)
        self.assertIn(f"{scenario['net_savings_after_degradation_eur']:,.2f}", one_pager)
        self.assertIn(
            f"{scenario['baseline_solar_self_consumption_percent']:.2f}%",
            one_pager,
        )
        self.assertIn(
            f"{scenario['optimized_solar_self_consumption_percent']:.2f}%",
            one_pager,
        )
        self.assertIn("did not decrease", one_pager)
        self.assertEqual(round(scenario["grid_import_reduction_kwh"] / 1000, 1), 16.3)
        self.assertIn("16.3 MWh", one_pager)

        report_path = ROOT / "enterprise" / "evidence" / "BENCHMARK_REPORT.md"
        rendered = markdown_report(summary["metadata"], summary["scenarios"])
        self.assertEqual(report_path.read_text(encoding="utf-8"), rendered)

    def test_proforma_html_does_not_name_taxes(self):
        result = run_assessment(
            load_path=EXAMPLE_LOAD,
            omie_path=EXAMPLE_OMIE,
            site_id="EXAMPLE-SITE",
            shiftable_fraction=0.5,
            example_data=True,
            voltage="BTE",
            cycle="bte_daily",
            iec_eur_per_kwh=0.001,
            iva_rate=0.23,
        )
        page = visible_proforma(render_html(result))
        self.assertNotRegex(page, TAX_WORD)
        self.assertIn("not guaranteed", page.lower())
        self.assertIn("Margin and losses", page)
        self.assertNotIn("<h2>Margin, losses and taxes</h2>", page)


class SecretFileTests(unittest.TestCase):
    def test_no_env_file_or_live_key_is_tracked(self):
        offenders = []
        for relative in tracked_files():
            name = Path(relative).name
            if ENV_NAME.search(relative) and name not in ENV_ALLOW:
                offenders.append(relative)
        self.assertEqual(offenders, [])

        gitignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
        self.assertIn(".env", gitignore)
        self.assertIn(".env.*", gitignore)

        scanned = []
        for relative in SCAN_ROOTS:
            directory = ROOT / relative
            if not directory.exists():
                continue
            for path in directory.rglob("*"):
                if path.is_file() and path.suffix in TEXT_SUFFIXES:
                    scanned.append(path)
        for name in SCAN_ROOT_FILES:
            path = ROOT / name
            if path.is_file():
                scanned.append(path)

        hits = []
        for path in scanned:
            # docs/agent-text-audit.md quotes these patterns. It is not a secret.
            if path.name == "agent-text-audit.md":
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            if LIVE_KEY.search(text):
                hits.append(str(path.relative_to(ROOT)))
        self.assertEqual(hits, [])


if __name__ == "__main__":
    unittest.main()
