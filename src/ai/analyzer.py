"""
Hafta 8: AI Analyzer
BDD Acceptance Test Analyzer - İrem Gülser Bitirme Projesi

Eksik BDAT'ları analiz eder ve otomatik Gherkin taslağı üretir.
Şu an mock modda çalışıyor — API key gelince REAL_API = True yapılır.
"""

import os
import json

# ── BURAYA API KEY GELİNCE DEĞİŞTİR ─────────────────────────────────────────
REAL_API = False
API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
# ─────────────────────────────────────────────────────────────────────────────


class AIAnalyzer:
    """
    Eksik BDAT'ları analiz edip Gherkin taslağı üretir.

    Kullanım:
        analyzer = AIAnalyzer()
        result = analyzer.analyze(missing_tags, existing_scenarios)
    """

    def __init__(self):
        if REAL_API and API_KEY:
            try:
                import anthropic
                self.client = anthropic.Anthropic(api_key=API_KEY)
                self.mode = "real"
            except ImportError:
                print("⚠️  anthropic kütüphanesi yüklü değil: pip install anthropic")
                self.mode = "mock"
        else:
            self.mode = "mock"

    def analyze(self, missing_tags: list, existing_scenarios: list) -> dict:
        """
        Eksik tag'leri ve mevcut senaryoları alır,
        her eksik tag için Gherkin taslağı üretir.
        """
        if self.mode == "real":
            return self._call_api(missing_tags, existing_scenarios)
        else:
            return self._mock_response(missing_tags, existing_scenarios)

    def _call_api(self, missing_tags: list, existing_scenarios: list) -> dict:
        """Gerçek Claude API çağrısı."""
        scenarios_text = "\n".join(existing_scenarios)
        prompt = f"""Sen bir BDD test uzmanısın. Aşağıdaki mevcut Gherkin senaryoları var:

{scenarios_text}

Bu senaryolarda şu tag'ler için devam senaryosu eksik: {missing_tags}

Her eksik tag için Gherkin formatında bir senaryo yaz.
Sadece JSON döndür, başka açıklama yapma.
Format:
{{
  "suggestions": [
    {{
      "tag": "#tagAdi",
      "scenario_id": "xxx01",
      "title": "Senaryo başlığı",
      "given": "Given metni #givenTag",
      "when": ["When adım1", "And adım2"],
      "then": "Then metni #thenTag"
    }}
  ]
}}"""

        message = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1000,
            messages=[{"role": "user", "content": prompt}]
        )

        raw = message.content[0].text
        clean = raw.replace("```json", "").replace("```", "").strip()
        return json.loads(clean)

    def _mock_response(self, missing_tags: list, existing_scenarios: list) -> dict:
        """Mock cevap — API key olmadan çalışır."""

        # Tag bazlı akıllı öneriler
        tag_suggestions = {
            "orderConfirmed": {
                "scenario_id": "order03",
                "title": "Go to order list after confirmation",
                "given": "Given order is confirmed #orderConfirmed",
                "when": ["When I press OK button"],
                "then": "Then order list page is displayed #orderList"
            },
            "orderList": {
                "scenario_id": "order01",
                "title": "View order details",
                "given": "Given I am on order list page #orderList",
                "when": ["When I click on an order"],
                "then": "Then order details are displayed #orderDetail"
            },
            "orderDetail": {
                "scenario_id": "order02",
                "title": "Back to order list from detail",
                "given": "Given I am on order detail page #orderDetail",
                "when": ["When I press OK button"],
                "then": "Then order list page is displayed #orderList"
            },
            "checkoutPage": {
                "scenario_id": "check04",
                "title": "Cancel checkout",
                "given": "Given I am on checkout page #checkoutPage",
                "when": ["When I click cancel button"],
                "then": "Then home page is displayed #atHome"
            },
            "accountPage": {
                "scenario_id": "acc04",
                "title": "Go back home from account page",
                "given": "Given I am on account page #accountPage",
                "when": ["When I click home icon"],
                "then": "Then home page is displayed #atHome"
            },
            "shoppingCart": {
                "scenario_id": "cart02",
                "title": "View shopping cart",
                "given": "Given I have items in my cart #shoppingCart",
                "when": ["When I click shopping cart button"],
                "then": "Then shopping cart page is displayed #shoppingCart"
            },
            "productPage": {
                "scenario_id": "browse05",
                "title": "Go back from product page",
                "given": "Given I am on product detail page #productPage",
                "when": ["When I click home icon"],
                "then": "Then home page is displayed #atHome"
            },
        }

        suggestions = []
        for tag in missing_tags:
            tag_clean = tag.replace("#", "")
            if tag_clean in tag_suggestions:
                s = tag_suggestions[tag_clean].copy()
                s["tag"] = tag
                suggestions.append(s)
            else:
                # Bilinmeyen tag için genel şablon
                suggestions.append({
                    "tag": tag,
                    "scenario_id": f"missing_{tag_clean}",
                    "title": f"Handle {tag_clean} state",
                    "given": f"Given I am in state {tag}",
                    "when": ["When I perform an action"],
                    "then": f"Then next state is displayed #nextState"
                })

        return {"suggestions": suggestions, "mode": "mock"}

    def format_gherkin(self, result: dict) -> str:
        """Analiz sonucunu Gherkin formatında döndürür."""
        lines = []
        for s in result.get("suggestions", []):
            lines.append(f"  Scenario: {s['scenario_id']} - {s['title']}")
            lines.append(f"    {s['given']}")
            for w in s["when"]:
                lines.append(f"    {w}")
            lines.append(f"    {s['then']}")
            lines.append("")
        return "\n".join(lines)

    def format_report(self, result: dict) -> str:
        """Analiz sonucunu rapor formatında döndürür."""
        mode = result.get("mode", "real")
        suggestions = result.get("suggestions", [])
        lines = []

        if mode == "mock":
            lines.append("🤖 AI Analyzer (Mock Mod — API key bekleniyor)\n")
        else:
            lines.append("🤖 AI Analyzer (Claude API)\n")

        lines.append(f"   {len(suggestions)} eksik senaryo için öneri üretildi:\n")

        for s in suggestions:
            lines.append(f"   ✍️  {s['scenario_id']} — {s['title']}")
            lines.append(f"       {s['given']}")
            for w in s["when"]:
                lines.append(f"       {w}")
            lines.append(f"       {s['then']}")
            lines.append("")

        return "\n".join(lines)


# ─── Hızlı Test ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    analyzer = AIAnalyzer()
    missing = ["#orderConfirmed", "#accountPage"]
    existing = [
        "Scenario: check01 - Successful checkout\n  Given #shoppingCart\n  Then #orderConfirmed",
        "Scenario: acc01 - Update payment\n  Given #atHome\n  Then #accountPage",
    ]

    result = analyzer.analyze(missing, existing)
    print(analyzer.format_report(result))
    print("─── Gherkin Taslağı ───")
    print(analyzer.format_gherkin(result))
