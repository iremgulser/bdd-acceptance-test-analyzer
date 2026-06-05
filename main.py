"""
BDD Acceptance Test Analyzer — Ana Çalıştırıcı
İrem Gülser | Bitirme Projesi | İYTE Bilgisayar Mühendisliği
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


def append_suggestions_to_feature(filepath: str, suggestions: list):
    """AI'ın önerdiği senaryoları feature dosyasına ekle."""
    lines = ["\n  # ── AI Tarafından Üretilen Eksik BDATLAR ────────────────────────────────\n"]
    for s in suggestions:
        lines.append(f"\n  Scenario: {s['scenario_id']} - {s['title']}")
        lines.append(f"    {s['given']}")
        for w in s["when"]:
            lines.append(f"    {w}")
        lines.append(f"    {s['then']}")
    
    with open(filepath, "a", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"\n✅ {len(suggestions)} senaryo feature dosyasına eklendi: {filepath}")


def analyze(filepath: str, url: str = None, auto_complete: bool = False):
    print("╔══════════════════════════════════════════════════╗")
    print("║   BDD Acceptance Test Analyzer                  ║")
    print("║   İrem Gülser — Bitirme Projesi — İYTE          ║")
    print("╚══════════════════════════════════════════════════╝\n")

    parser = GherkinParser()
    print(f"📂 Dosya yükleniyor: {filepath}\n")
    feature = parser.parse_file(filepath)
    print(f"✅ Feature: {feature.title}")
    print(f"   {len(feature.scenarios)} senaryo parse edildi.\n")

    extractor = EventExtractor()
    sequences = extractor.extract(feature)

    print("─── Senaryo → Event Dizisi ───")
    for seq in sequences:
        print(f"  [{seq.scenario_id}] {seq.summary()}")
    print()

    esgs = [TaggedESG.from_event_sequence(seq) for seq in sequences]
    composer = ESGComposer(esgs)
    composed, missing = composer.compose()
    print(composer.report())

    suggestions = []
    if missing:
        print("\n" + "─" * 50)
        existing_texts = [
            f"Scenario: {sc.scenario_id} - {sc.title}\n" +
            "\n".join(f"  {s.keyword} {s.text}" for s in sc.steps)
            for sc in feature.scenarios
        ]
        analyzer = AIAnalyzer()
        result = analyzer.analyze(missing, existing_texts)
        suggestions = result.get("suggestions", [])
        print(analyzer.format_report(result))
        print("─── Önerilen Gherkin Taslağı ───")
        print(analyzer.format_gherkin(result))

        # Otomatik tamamlama
        if auto_complete and suggestions:
            append_suggestions_to_feature(filepath, suggestions)
            print("\n🔄 Dosya güncellendi, yeniden analiz ediliyor...\n")
            return analyze(filepath, url, auto_complete=False)

    print("\n" + "─" * 50)
    generator = TestSequenceGenerator(composed)
    generator.generate(coverage="edge")
    print(generator.report())

    if url:
        print("\n" + "─" * 50)
        executor = PlaywrightExecutor(url=url, headless=True)
        executor.run(feature)
        print(executor.report())
        executor.save_report("test_report.json")

    return composed, missing


if __name__ == "__main__":
    auto = "--auto" in sys.argv
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    
    if len(args) > 1:
        analyze(args[0], url=args[1], auto_complete=auto)
    elif len(args) > 0:
        analyze(args[0], auto_complete=auto)
    else:
        print("Kullanım: python main.py tests/features/ecommerce.feature [--auto]")
