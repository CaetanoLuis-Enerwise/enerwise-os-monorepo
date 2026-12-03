"""Import and mode checks that replace the architecture-guardrail essay."""

from __future__ import annotations

import ast
import unittest
from pathlib import Path

from pydantic import ValidationError

from app.main import (
    ADAPTER_REGISTRY,
    ControlCycleRequest,
    LiveControlCycleRequest,
)

ROOT = Path(__file__).resolve().parents[1]

OUT_OF_SCOPE = (
    "CódigoForecastingINESCTEC.py",
    "Deep Learning by Ian Goodfellow, Yoshua Bengio, Aaron Courville (z-lib.org).pdf",
    "Energias das Ondas.pptx",
    "Estado de arte.docx",
    "Estado de arte.pdf",
    "FolhaCalculos_Seccoes.xlsx",
    "Forecasting energy time series data with Generative A [Guardado automaticamente].pptx",
    "Forecasting energy time series data with Generative A.pptx",
    "Forecasting_Energy_TimeSeries_GenerativeAI_Presentation.pptx",
    "Previsão de séries temporais de energia [Guardado automaticamente].pptx",
    "Previsão de séries temporais de energia.pptx",
    "Previsão_de_Séries_Temporais_de_Consumo_e_Produção_de_Energia_com_Modelos_de_IA.pdf",
    "Relatorio_Estágio_Caetano_Completo_Com_Codigo.docx",
    "Relatório.docx",
    "Relatório_Previsão_de_Energia (5).pdf",
    "~$FolhaCalculos_Seccoes.xlsx",
    "~$Previsão de séries temporais de energia.pptx",
    "~$latorio_Estágio_Caetano_Completo_Com_Codigo.docx",
    "~$latório.docx",
    "~$tado de arte.docx",
)


def python_files(relative: str) -> list[Path]:
    return sorted((ROOT / relative).rglob("*.py"))


def imports_of(path: Path) -> tuple[set[str], set[str]]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    modules: set[str] = set()
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                modules.add(alias.name)
                names.add(alias.asname or alias.name)
        elif isinstance(node, ast.ImportFrom) and node.module:
            modules.add(node.module)
            for alias in node.names:
                names.add(alias.name)
    return modules, names


def starts_with(modules: set[str], prefix: str) -> bool:
    return any(module == prefix or module.startswith(prefix + ".") for module in modules)


class ArchitectureInvariantTests(unittest.TestCase):
    def test_forecasting_and_planner_do_not_reach_dispatch(self):
        for path in python_files("app/ml") + python_files("app/energy"):
            modules, names = imports_of(path)
            self.assertFalse(
                starts_with(modules, "app.operations"),
                f"{path.relative_to(ROOT)} imports operations",
            )
            self.assertNotIn("BatteryAdapter", names)
        for path in python_files("app/ml"):
            modules, _names = imports_of(path)
            self.assertFalse(starts_with(modules, "app.energy"))

    def test_api_module_does_not_call_the_network_or_research_scripts(self):
        modules, names = imports_of(ROOT / "app" / "main.py")
        for banned in ("requests", "httpx", "urllib", "urllib.request", "socket", "streamlit"):
            self.assertFalse(starts_with(modules, banned), banned)
        for banned in (
            "app.dashboard_demo",
            "app.dashboard_real",
            "app.ml.pipeline_super",
            "app.ml.processor_tese",
            "app.ml.train_hybrid",
        ):
            self.assertNotIn(banned, modules)
        self.assertNotIn("BatteryAdapter", names)

    def test_production_tree_does_not_import_streamlit(self):
        for relative in ("app", "agentic_loops", "tests"):
            for path in python_files(relative):
                modules, _names = imports_of(path)
                self.assertFalse(
                    starts_with(modules, "streamlit"),
                    str(path.relative_to(ROOT)),
                )

    def test_registered_adapters_are_non_physical_and_modes_are_closed(self):
        described = ADAPTER_REGISTRY.describe()
        self.assertTrue(described)
        for adapter in described:
            self.assertFalse(adapter["physical"])
        with self.assertRaises(ValidationError):
            LiveControlCycleRequest(execution_mode="physical")
        with self.assertRaises(ValidationError):
            ControlCycleRequest(execution_mode="simulated")

    def test_graphify_artifacts_are_not_tracked_and_internship_files_remain(self):
        tracked = subprocess_tracked()
        for banned in ("graph.json", "graph.html", "graphify-out/"):
            self.assertFalse(any(banned in path for path in tracked), banned)
        for name in OUT_OF_SCOPE:
            self.assertTrue((ROOT / name).is_file(), name)


def subprocess_tracked() -> list[str]:
    import subprocess

    output = subprocess.check_output(["git", "ls-files"], cwd=ROOT, text=True)
    return output.splitlines()


if __name__ == "__main__":
    unittest.main()
