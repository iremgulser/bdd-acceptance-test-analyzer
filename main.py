"""
BDD Acceptance Test Analyzer — Ana Çalıştırıcı
İrem Gülser | Bitirme Projesi | İYTE Bilgisayar Mühendisliği

Kullanım:
    python main.py tests/features/ecommerce.feature
    python main.py tests/features/ecommerce.feature http://localhost:3000
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.parser.gherkin_parser import GherkinParser
from src.parser.event_extractor import EventExtractor
from src.graph.esg_model import TaggedESG, ESGComposer
from src.graph.test_sequence_generator import TestSequenceGenerator
from src.ai.analyzer import AIAnalyzer
from src.ui.playwright_executor import PlaywrightExecutor


def analyze(filepath: str, url: str = None):
    print("╔══════════════════════════════════════════════════╗")
    print("║   BDD Acceptance Test Analyzer                  ║")
    print("║   İrem Gülser — Bitirme Projesi — İYTE          ║")
    print("╚══════════════════════════════════════════════════╝\n")

    # ── Hafta 3: Parse ───────────────────────────────────────────────────────
    parser = GherkinParser()
    print(f"📂 Dosya yükleniyor: {filepath}\n")
    feature = parser.parse_file(filepath)
    print(f"✅ Feature: {feature.title}")
    print(f"   {len(feature.scenarios)} senaryo parse edildi.\n")

    # ── Hafta 4: Event Extraction ────────────────────────────────────────────
    extractor = EventExtractor()
    sequences = extractor.extract(feature)

    print("─── Senaryo → Event Dizisi ───")
    for seq in sequences:
        print(f"  [{seq.scenario_id}] {seq.summary()}")
    print()

    # ── Hafta 5-7: ESG + Elimination by Combination ──────────────────────────
    esgs = [TaggedESG.from_event_sequence(seq) for seq in sequences]
    composer = ESGComposer(esgs)
    composed, missing = composer.compose()
    print(composer.report())

    # ── Hafta 8: AI Analyzer ─────────────────────────────────────────────────
    if missing:
        print("\n" + "─" * 50)
        existing_texts = [
            f"Scenario: {sc.scenario_id} - {sc.title}\n" +
            "\n".join(f"  {s.keyword} {s.text}" for s in sc.steps)
            for sc in feature.scenarios
        ]
        analyzer = AIAnalyzer()
        result = analyzer.analyze(missing, existing_texts)
        print(analyzer.format_report(result))
        print("─── Önerilen Gherkin Taslağı ───")
        print(analyzer.format_gherkin(result))

    # ── Hafta 9: Test Sequence Generation ────────────────────────────────────
    print("\n" + "─" * 50)
    generator = TestSequenceGenerator(composed)
    generator.generate(coverage="edge")
    print(generator.report())

    # ── Hafta 10-11: Playwright ──────────────────────────────────────────────
    if url:
        print("\n" + "─" * 50)
        executor = PlaywrightExecutor(url=url, headless=False)
        executor.run(feature)
        print(executor.report())
        executor.save_report("test_report.json")

    return composed, missing


if __name__ == "__main__":
    if len(sys.argv) > 2:
        analyze(sys.argv[1], url=sys.argv[2])
    elif len(sys.argv) > 1:
        analyze(sys.argv[1])
    else:
        print("Kullanım: python main.py tests/features/ecommerce.feature [URL]")
