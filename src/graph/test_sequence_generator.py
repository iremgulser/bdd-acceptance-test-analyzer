"""
Hafta 9: Test Sequence Generator
BDD Acceptance Test Analyzer - İrem Gülser Bitirme Projesi

ESG modelinden edge coverage için otomatik test dizisi üretir.
"""

from typing import List, Dict, Set, Tuple, Optional
from collections import defaultdict
from src.graph.esg_model import TaggedESG


class TestSequenceGenerator:

    def __init__(self, esg: TaggedESG):
        self.esg = esg
        self.sequences: List[List[str]] = []
        self._adjacency: Dict[str, List[str]] = defaultdict(list)
        self._build_adjacency()

    def _build_adjacency(self):
        for edge in self.esg.edges:
            self._adjacency[edge.source_id].append(edge.target_id)

    def _all_node_ids(self) -> List[str]:
        """Pseudo olmayan tüm node id'leri döndür."""
        return [
            nid for nid, node in self.esg.nodes.items()
            if not node.is_pseudo
        ]

    def _find_start_node(self) -> str:
        """En çok çıkış kenarı olan düğümü başlangıç olarak seç."""
        all_ids = self._all_node_ids()
        return max(all_ids, key=lambda n: len(self._adjacency.get(n, [])))

    def generate(self, coverage: str = "edge") -> List[List[str]]:
        all_ids = set(self._all_node_ids())

        # Tüm kapsanması gereken kenarlar
        uncovered: Set[Tuple[str, str]] = set()
        for edge in self.esg.edges:
            if edge.source_id in all_ids and edge.target_id in all_ids:
                uncovered.add((edge.source_id, edge.target_id))

        start = self._find_start_node()
        sequences = []

        while uncovered:
            edge = next(iter(uncovered))
            path = self._build_path(start, edge, all_ids)
            if path:
                sequences.append(path)
                for i in range(len(path) - 1):
                    uncovered.discard((path[i], path[i + 1]))
            else:
                uncovered.discard(edge)

        self.sequences = sequences
        return sequences

    def _build_path(self, start: str, target_edge: Tuple[str, str], valid: set) -> Optional[List[str]]:
        src, tgt = target_edge

        # start → src
        prefix = self._bfs(start, src, valid)
        if not prefix:
            prefix = [src]

        # src → tgt
        if prefix[-1] != src:
            prefix.append(src)

        # tgt'den devam et
        suffix = []
        current = tgt
        visited = {tgt}
        for _ in range(5):
            neighbors = [n for n in self._adjacency.get(current, []) if n in valid and n not in visited]
            if not neighbors:
                break
            current = neighbors[0]
            visited.add(current)
            suffix.append(current)

        full = prefix + [tgt] + suffix
        # Tekrar eden ardışık düğümleri temizle
        clean = [full[0]]
        for n in full[1:]:
            if n != clean[-1]:
                clean.append(n)
        return clean

    def _bfs(self, start: str, end: str, valid: set) -> Optional[List[str]]:
        if start == end:
            return [start]
        visited = {start}
        queue = [[start]]
        while queue:
            path = queue.pop(0)
            for neighbor in self._adjacency.get(path[-1], []):
                if neighbor not in valid or neighbor in visited:
                    continue
                new_path = path + [neighbor]
                if neighbor == end:
                    return new_path
                visited.add(neighbor)
                queue.append(new_path)
        return None

    def get_label(self, node_id: str) -> str:
        node = self.esg.nodes.get(node_id)
        if not node:
            return node_id
        if node.is_tag:
            return f"#{node.tag_name}"
        return node.label

    def sequences_as_labels(self) -> List[List[str]]:
        return [[self.get_label(n) for n in seq] for seq in self.sequences]

    def report(self) -> str:
        covered = set()
        for seq in self.sequences:
            for i in range(len(seq) - 1):
                covered.add((seq[i], seq[i + 1]))

        total = sum(
            1 for e in self.esg.edges
            if e.source_id in self.esg.nodes and e.target_id in self.esg.nodes
            and not self.esg.nodes[e.source_id].is_pseudo
            and not self.esg.nodes[e.target_id].is_pseudo
        )

        pct = (len(covered) / total * 100) if total > 0 else 0

        lines = ["=== Test Sequence Raporu (Edge Coverage) ===\n"]
        lines.append(f"Toplam ESG düğüm sayısı : {len(self.esg.nodes)}")
        lines.append(f"Toplam ESG kenar sayısı : {total}")
        lines.append(f"Üretilen test dizisi    : {len(self.sequences)}\n")

        for i, seq in enumerate(self.sequences_as_labels(), 1):
            lines.append(f"  Test {i} ({len(seq)} adım):")
            lines.append("    " + " → ".join(seq))
            lines.append("")

        lines.append(f"  ✅ Edge Coverage: {len(covered)}/{total} ({pct:.1f}%)")
        return "\n".join(lines)
