"""
Hafta 5: Event Sequence Graph (ESG) Modeli
BDD Acceptance Test Analyzer - İrem Gülser Bitirme Projesi

Hocanın makalesindeki ESG = (V, E, Ξ, Γ) tanımını uygular.
  V  = düğümler (events)
  E  = kenarlar (geçiş izinleri)
  Ξ  = giriş düğümleri
  Γ  = çıkış düğümleri

Tagged ESG: bir düğüm event yerine #tag içerebilir.
Elimination by Combination: eşleşen tag'ler birleştirilip kaldırılır.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple
from src.parser.event_extractor import EventSequence, Event


@dataclass
class ESGNode:
    """ESG'deki bir düğüm."""
    node_id: str
    label: str
    is_tag: bool = False
    tag_name: Optional[str] = None
    is_entry: bool = False   # Ξ
    is_exit: bool = False    # Γ
    is_pseudo: bool = False  # [ veya ]


@dataclass
class ESGEdge:
    """ESG'deki bir kenar (event pair)."""
    source_id: str
    target_id: str

    def __hash__(self):
        return hash((self.source_id, self.target_id))

    def __eq__(self, other):
        return self.source_id == other.source_id and self.target_id == other.target_id


class TaggedESG:
    """
    Tek bir senaryo için Tagged ESG.
    Hocanın makalesindeki Figure 2 ve Figure 3'e karşılık gelir.
    """

    def __init__(self, scenario_id: str, title: str):
        self.scenario_id = scenario_id
        self.title = title
        self.nodes: Dict[str, ESGNode] = {}
        self.edges: Set[ESGEdge] = set()
        self.entry_tag: Optional[str] = None
        self.exit_tag: Optional[str] = None

        # Pseudo vertex'ler
        self._add_node("[", "[", is_pseudo=True)
        self._add_node("]", "]", is_pseudo=True)

    def _add_node(self, node_id: str, label: str, is_tag=False,
                  tag_name=None, is_entry=False, is_exit=False, is_pseudo=False):
        self.nodes[node_id] = ESGNode(
            node_id=node_id, label=label, is_tag=is_tag,
            tag_name=tag_name, is_entry=is_entry, is_exit=is_exit,
            is_pseudo=is_pseudo,
        )

    def _add_edge(self, src: str, tgt: str):
        self.edges.add(ESGEdge(source_id=src, target_id=tgt))

    @classmethod
    def from_event_sequence(cls, seq: EventSequence) -> "TaggedESG":
        """EventSequence'ten Tagged ESG oluştur."""
        esg = cls(scenario_id=seq.scenario_id, title=seq.scenario_title)
        esg.entry_tag = seq.entry_tag
        esg.exit_tag = seq.exit_tag

        prev_id = "["
        for ev in seq.events:
            nid = ev.event_id
            esg._add_node(
                node_id=nid,
                label=ev.label,
                is_tag=ev.is_tag,
                tag_name=ev.tag_name,
                is_entry=(ev.is_tag and ev.tag_name == seq.entry_tag),
                is_exit=(ev.is_tag and ev.tag_name == seq.exit_tag),
            )
            esg._add_edge(prev_id, nid)
            prev_id = nid

        esg._add_edge(prev_id, "]")
        return esg

    def get_tags(self) -> List[str]:
        """Bu ESG'deki tüm tag'leri döndür."""
        return [n.tag_name for n in self.nodes.values()
                if n.is_tag and n.tag_name]

    def has_tags(self) -> bool:
        return len(self.get_tags()) > 0

    def describe(self) -> str:
        lines = [f"Tagged ESG: [{self.scenario_id}] {self.title}"]
        lines.append(f"  Düğümler ({len(self.nodes)}): " +
                     ", ".join(n.label for n in self.nodes.values()))
        lines.append(f"  Kenarlar ({len(self.edges)}): " +
                     ", ".join(f"({e.source_id}→{e.target_id})" for e in self.edges))
        lines.append(f"  Tag'ler: {self.get_tags() or '(yok)'}")
        return "\n".join(lines)


class ESGComposer:
    """
    Hocanın makalesindeki "Elimination by Combination" algoritması.
    
    - Bir senaryonun exit tag'i başka bir senaryonun entry tag'iyle eşleşiyorsa
      ikisi birleştirilir, tag kaldırılır.
    - Birleştirilemeyen tag'ler → eksik BDAT sinyali.
    """

    def __init__(self, esgs: List[TaggedESG]):
        self.esgs = esgs
        self.combined: Optional[TaggedESG] = None
        self.missing_tags: List[str] = []

    def compose(self) -> Tuple["TaggedESG", List[str]]:
        """
        Tüm ESG'leri birleştir.
        Döndürür: (birleşik ESG, çözümsüz kalan tag listesi)
        """
        # Tag → ESG indeksleri
        exit_map: Dict[str, List[int]] = {}   # tag → bu tag ile biten ESG indeksleri
        entry_map: Dict[str, List[int]] = {}  # tag → bu tag ile başlayan ESG indeksleri

        for i, esg in enumerate(self.esgs):
            if esg.exit_tag:
                exit_map.setdefault(esg.exit_tag, []).append(i)
            if esg.entry_tag:
                entry_map.setdefault(esg.entry_tag, []).append(i)

        # Eksik tag'leri bul
        missing = []
        for tag, idxs in exit_map.items():
            if tag not in entry_map:
                missing.append(tag)
        for tag, idxs in entry_map.items():
            if tag not in exit_map:
                missing.append(tag)

        self.missing_tags = list(set(missing))

        # Birleşik ESG oluştur (düğüm ve kenarları merge et)
        composed = TaggedESG(scenario_id="COMPOSED", title="Composed ESG")
        for esg in self.esgs:
            for nid, node in esg.nodes.items():
                if not node.is_pseudo:
                    composed.nodes[nid] = node
            for edge in esg.edges:
                if edge.source_id != "[" and edge.target_id != "]":
                    composed.edges.add(edge)
                elif edge.source_id == "[" and esg.entry_tag is None:
                    composed.edges.add(edge)
                elif edge.target_id == "]" and esg.exit_tag is None:
                    composed.edges.add(edge)

        # Tag eşleşmelerinde kenar birleştir
        for tag in set(exit_map.keys()) & set(entry_map.keys()):
            for exit_idx in exit_map[tag]:
                for entry_idx in entry_map[tag]:
                    # exit ESG'nin son event'inden entry ESG'nin ilk event'ine kenar ekle
                    exit_esg = self.esgs[exit_idx]
                    entry_esg = self.esgs[entry_idx]
                    # Tag node'larını bul ve doğrudan bağla
                    exit_tag_node = self._find_tag_node(exit_esg, tag)
                    entry_tag_node = self._find_tag_node(entry_esg, tag)
                    if exit_tag_node and entry_tag_node:
                        # Tag düğümlerinin komşularını birleştir
                        pre_exit = self._predecessors(exit_esg, exit_tag_node)
                        post_entry = self._successors(entry_esg, entry_tag_node)
                        for pre in pre_exit:
                            for post in post_entry:
                                composed.edges.add(ESGEdge(pre, post))

        self.combined = composed
        return composed, self.missing_tags

    def _find_tag_node(self, esg: TaggedESG, tag: str) -> Optional[str]:
        for nid, node in esg.nodes.items():
            if node.is_tag and node.tag_name == tag:
                return nid
        return None

    def _predecessors(self, esg: TaggedESG, node_id: str) -> List[str]:
        return [e.source_id for e in esg.edges if e.target_id == node_id
                and e.source_id != "["]

    def _successors(self, esg: TaggedESG, node_id: str) -> List[str]:
        return [e.target_id for e in esg.edges if e.source_id == node_id
                and e.target_id != "]"]

    def report(self) -> str:
        lines = ["=== ESG Kompozisyon Raporu ===\n"]
        lines.append(f"Toplam senaryo: {len(self.esgs)}")
        lines.append(f"Birleşik ESG düğüm sayısı: {len(self.combined.nodes) if self.combined else '?'}")

        if self.missing_tags:
            lines.append(f"\n⚠️  EKSİK BDAT SINYALI — Eşleşmeyen tag'ler:")
            for tag in self.missing_tags:
                lines.append(f"   → #{tag} için eksik senaryo olabilir!")
        else:
            lines.append("\n✅ Tüm tag'ler eşleşti — eksik BDAT tespit edilmedi.")
        return "\n".join(lines)


# ─── Hızlı Test ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    from src.parser.gherkin_parser import GherkinParser, EXAMPLE_FEATURE
    from src.parser.event_extractor import EventExtractor

    parser = GherkinParser()
    feature = parser.parse_text(EXAMPLE_FEATURE)

    extractor = EventExtractor()
    sequences = extractor.extract(feature)

    print("=== Tagged ESG'ler ===\n")
    esgs = []
    for seq in sequences:
        esg = TaggedESG.from_event_sequence(seq)
        esgs.append(esg)
        print(esg.describe())
        print()

    print("=== Elimination by Combination ===\n")
    composer = ESGComposer(esgs)
    composed, missing = composer.compose()
    print(composer.report())
