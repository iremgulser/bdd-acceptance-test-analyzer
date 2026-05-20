"""
Hafta 4: Event Extraction
BDD Acceptance Test Analyzer - İrem Gülser Bitirme Projesi

Gherkin adımlarını ESG için Event nesnelerine dönüştürür.
Hocanın makalesindeki yaklaşıma göre:
  - Given → context (tag ile başlıyorsa o tag entry node olur)
  - When/And → event (kullanıcı eylemi)
  - Then → action (sistem yanıtı, tag ile bitiyorsa o tag exit node olur)
"""

from dataclasses import dataclass, field
from typing import List, Optional
from src.parser.gherkin_parser import GherkinFeature, GherkinScenario, GherkinStep


@dataclass
class Event:
    """ESG'deki bir düğümü (node) temsil eder."""
    event_id: str
    label: str                  # Görünen isim
    event_type: str             # "context" | "user_action" | "system_response" | "tag"
    is_tag: bool = False
    tag_name: Optional[str] = None

    def __repr__(self):
        if self.is_tag:
            return f"[TAG:{self.tag_name}]"
        return f"[{self.event_type.upper()[:3]}:{self.label[:30]}]"


@dataclass
class EventSequence:
    """
    Bir senaryonun event dizisini temsil eder.
    Hocanın makalesindeki CES (Complete Event Sequence) kavramına karşılık gelir.
    """
    scenario_id: str
    scenario_title: str
    events: List[Event] = field(default_factory=list)
    entry_tag: Optional[str] = None   # Given'daki #tag
    exit_tag: Optional[str] = None    # Then'deki #tag

    def summary(self) -> str:
        labels = [e.tag_name if e.is_tag else e.label for e in self.events]
        return " → ".join(labels)


class EventExtractor:
    """
    GherkinFeature'dan EventSequence listesi üretir.
    
    Kullanım:
        extractor = EventExtractor()
        sequences = extractor.extract(feature)
    """

    def __init__(self):
        self._event_counter = 0

    def extract(self, feature: GherkinFeature) -> List[EventSequence]:
        """Tüm senaryolar için EventSequence listesi üret."""
        sequences = []
        for scenario in feature.scenarios:
            seq = self._extract_scenario(scenario)
            sequences.append(seq)
        return sequences

    def _extract_scenario(self, scenario: GherkinScenario) -> EventSequence:
        """Tek senaryoyu EventSequence'e dönüştür."""
        seq = EventSequence(
            scenario_id=scenario.scenario_id,
            scenario_title=scenario.title,
            entry_tag=scenario.entry_tag,
            exit_tag=scenario.exit_tag,
        )

        for step in scenario.steps:
            event = self._step_to_event(step)
            seq.events.append(event)

        return seq

    def _step_to_event(self, step: GherkinStep) -> Event:
        """Tek bir Gherkin adımını Event'e dönüştür."""
        self._event_counter += 1
        eid = f"e{self._event_counter:03d}"

        # Tag varsa tag event'i döndür (ESG bağlantı noktası)
        if step.tag:
            # Adımın kendisi + tag ayrı ayrı → önce adım, sonra tag node
            # Burada sadece tag'i event olarak döndürüyoruz (basitleştirilmiş)
            pass  # Aşağıda handle ediliyor

        if step.keyword == "Given":
            if step.tag:
                # Tag entry node olarak kullanılır
                return Event(
                    event_id=eid,
                    label=f"#{step.tag}",
                    event_type="tag",
                    is_tag=True,
                    tag_name=step.tag,
                )
            else:
                return Event(
                    event_id=eid,
                    label=step.text,
                    event_type="context",
                )

        elif step.keyword in ("When", "And", "But"):
            if step.tag:
                # "And I click button #result" → label + tag_exit
                return Event(
                    event_id=eid,
                    label=step.text,
                    event_type="user_action",
                    tag_name=step.tag,
                )
            return Event(
                event_id=eid,
                label=step.text,
                event_type="user_action",
            )

        elif step.keyword == "Then":
            if step.tag:
                return Event(
                    event_id=eid,
                    label=f"#{step.tag}",
                    event_type="tag",
                    is_tag=True,
                    tag_name=step.tag,
                )
            return Event(
                event_id=eid,
                label=step.text,
                event_type="system_response",
            )

        # Fallback
        return Event(event_id=eid, label=step.text, event_type="unknown")


# ─── Hızlı Test ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    from src.parser.gherkin_parser import GherkinParser, EXAMPLE_FEATURE

    parser = GherkinParser()
    feature = parser.parse_text(EXAMPLE_FEATURE)

    extractor = EventExtractor()
    sequences = extractor.extract(feature)

    print("=== Event Extraction Sonuçları ===\n")
    for seq in sequences:
        print(f"Senaryo: [{seq.scenario_id}] {seq.scenario_title}")
        print(f"  Giriş tag: {seq.entry_tag or '(yok)'}")
        print(f"  Çıkış tag: {seq.exit_tag or '(yok)'}")
        print(f"  Event dizisi:")
        for ev in seq.events:
            marker = " ◄ TAG" if ev.is_tag else ""
            print(f"    {ev.event_id}: [{ev.event_type:15s}] {ev.label}{marker}")
        print(f"  Özet: {seq.summary()}")
        print()
