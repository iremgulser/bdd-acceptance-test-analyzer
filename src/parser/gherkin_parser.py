"""
Hafta 3: Gherkin Feature File Parser
BDD Acceptance Test Analyzer - İrem Gülser Bitirme Projesi

Bu modül .feature dosyalarını okuyup yapısal veriye dönüştürür.
"""

import re
import json
from dataclasses import dataclass, field, asdict
from typing import List, Optional
from pathlib import Path


@dataclass
class GherkinStep:
    """Tek bir Given/When/Then/And adımını temsil eder."""
    keyword: str        # Given, When, Then, And
    text: str           # Adım metni
    tag: Optional[str] = None   # #tag varsa


@dataclass
class GherkinScenario:
    """Tek bir Scenario bloğunu temsil eder."""
    scenario_id: str
    title: str
    steps: List[GherkinStep] = field(default_factory=list)

    @property
    def given_steps(self) -> List[GherkinStep]:
        return [s for s in self.steps if s.keyword in ("Given",)]

    @property
    def when_steps(self) -> List[GherkinStep]:
        return [s for s in self.steps if s.keyword in ("When", "And")]

    @property
    def then_steps(self) -> List[GherkinStep]:
        return [s for s in self.steps if s.keyword == "Then"]

    @property
    def entry_tag(self) -> Optional[str]:
        """Given adımındaki tag → ESG giriş noktası"""
        for s in self.given_steps:
            if s.tag:
                return s.tag
        return None

    @property
    def exit_tag(self) -> Optional[str]:
        """Then adımındaki tag → ESG çıkış noktası"""
        for s in self.then_steps:
            if s.tag:
                return s.tag
        return None


@dataclass
class GherkinFeature:
    """Bir .feature dosyasını temsil eder."""
    title: str
    description: str = ""
    scenarios: List[GherkinScenario] = field(default_factory=list)


class GherkinParser:
    """
    .feature dosyalarını parse edip GherkinFeature nesnesi döndürür.
    
    Kullanım:
        parser = GherkinParser()
        feature = parser.parse_file("tests/features/cart.feature")
    """

    # #tag formatını yakalamak için regex
    TAG_PATTERN = re.compile(r"#(\w+)")
    STEP_KEYWORDS = ("Given", "When", "Then", "And", "But")

    def parse_file(self, filepath: str) -> GherkinFeature:
        """Dosyadan feature parse et."""
        path = Path(filepath)
        if not path.exists():
            raise FileNotFoundError(f"Feature dosyası bulunamadı: {filepath}")
        content = path.read_text(encoding="utf-8")
        return self.parse_text(content)

    def parse_text(self, content: str) -> GherkinFeature:
        """Ham Gherkin metnini parse et."""
        lines = content.strip().splitlines()
        feature = GherkinFeature(title="")
        current_scenario: Optional[GherkinScenario] = None
        scenario_counter = 0

        for line in lines:
            stripped = line.strip()

            # Boş satır ve yorum atla
            if not stripped or stripped.startswith("#") and not stripped.startswith("#@"):
                continue

            # Feature satırı
            if stripped.startswith("Feature:"):
                feature.title = stripped[len("Feature:"):].strip()

            # Scenario satırı
            elif stripped.startswith("Scenario:"):
                if current_scenario:
                    feature.scenarios.append(current_scenario)
                scenario_counter += 1
                title = stripped[len("Scenario:"):].strip()
                # "cart02 - Adding a product" → id = "cart02"
                scenario_id = title.split()[0] if title else f"sc{scenario_counter:02d}"
                current_scenario = GherkinScenario(
                    scenario_id=scenario_id,
                    title=title
                )

            # Step satırları
            elif current_scenario and any(stripped.startswith(kw) for kw in self.STEP_KEYWORDS):
                step = self._parse_step(stripped)
                current_scenario.steps.append(step)

        # Son scenario'yu ekle
        if current_scenario:
            feature.scenarios.append(current_scenario)

        return feature

    def _parse_step(self, line: str) -> GherkinStep:
        """Tek bir step satırını parse et."""
        # Keyword'ü bul
        keyword = ""
        text = line
        for kw in self.STEP_KEYWORDS:
            if line.startswith(kw):
                keyword = kw
                text = line[len(kw):].strip()
                break

        # Tag'i bul (#shoppingCart gibi)
        tag_match = self.TAG_PATTERN.search(text)
        tag = tag_match.group(1) if tag_match else None

        # Tag'i metinden temizle
        clean_text = self.TAG_PATTERN.sub("", text).strip()

        return GherkinStep(keyword=keyword, text=clean_text, tag=tag)

    def to_json(self, feature: GherkinFeature) -> str:
        """Feature'ı JSON'a dönüştür."""
        return json.dumps(asdict(feature), ensure_ascii=False, indent=2)


# ─── Hızlı Test ─────────────────────────────────────────────────────────────

EXAMPLE_FEATURE = """
Feature: Shopping Cart

  Scenario: cart02 - Adding a product to cart
    Given I am on a product detail page #productPage
    When I select the amount
    And I click the add to cart button
    Then the product is added to my shopping cart #shoppingCart

  Scenario: check01 - Successful checkout
    Given I have added an item to my shopping bag #shoppingCart
    When I proceed to the check out
    And I enter valid delivery details
    And I select a payment method
    And I confirm the order
    Then I am redirected to the thank you page #orderConfirmed

  Scenario: acc03 - Check orders
    Given I am logged in on the site #atHome
    When I navigate to my orders
    Then I see a list of my orders
    And I can open an order to see the order details #orderDetail
"""

if __name__ == "__main__":
    parser = GherkinParser()
    feature = parser.parse_text(EXAMPLE_FEATURE)

    print(f"Feature: {feature.title}")
    print(f"Toplam senaryo: {len(feature.scenarios)}\n")

    for sc in feature.scenarios:
        print(f"  [{sc.scenario_id}] {sc.title}")
        print(f"    Giriş tag'i : {sc.entry_tag or '(yok)'}")
        print(f"    Çıkış tag'i : {sc.exit_tag or '(yok)'}")
        print(f"    Adım sayısı : {len(sc.steps)}")
        print()

    print("─── JSON çıktısı ───")
    print(parser.to_json(feature))
