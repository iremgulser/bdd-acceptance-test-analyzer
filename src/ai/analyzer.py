"""
Hafta 8: AI Analyzer — Groq API
BDD Acceptance Test Analyzer - İrem Gülser Bitirme Projesi
"""

import os
import json
import re


class AIAnalyzer:

    def __init__(self):
        api_key = os.environ.get("GROQ_API_KEY", "")
        if api_key:
            try:
                from groq import Groq
                self.client = Groq(api_key=api_key)
                self.mode = "groq"
                print("🤖 AI Analyzer: Groq API bağlandı.")
            except Exception as e:
                print(f"⚠️  Groq bağlanamadı: {e}")
                self.mode = "mock"
        else:
            self.mode = "mock"

    def analyze(self, missing_tags: list, existing_scenarios: list) -> dict:
        if self.mode == "groq":
            return self._call_groq(missing_tags, existing_scenarios)
        return self._mock_response(missing_tags)

    def _call_groq(self, missing_tags: list, existing_scenarios: list) -> dict:
        scenarios_text = "\n\n".join(existing_scenarios[:10])

        prompt = f"""You are a BDD test expert using Tagged ESG approach from Tuglular's paper.

Existing scenarios:
{scenarios_text}

Missing tags (these MUST be used as the Given/entry tag, NOT as the Then tag): {missing_tags}

Example: if missing tag is #orderConfirmed, write:
  Given order is confirmed #orderConfirmed   <- missing tag goes HERE in Given
  When I press OK button
  Then order list is displayed #orderList    <- a NEW different tag goes here

For each missing tag write a Gherkin scenario. Rules:
- Given tag and Then tag MUST be different
- The scenario moves from one state to another

Respond with ONLY valid JSON, no markdown, no explanation:
{{"suggestions": [{{"tag": "#tagName", "scenario_id": "xxx01", "title": "title", "given": "Given context #givenTag", "when": ["When action"], "then": "Then result #thenTag"}}]}}"""

        try:
            response = self.client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": "You are a JSON API. Always respond with valid JSON only, no markdown."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
                max_tokens=800,
            )
            raw = response.choices[0].message.content.strip()
            # Markdown temizle
            raw = re.sub(r"```json|```", "", raw).strip()
            # JSON bul
            match = re.search(r'\{.*\}', raw, re.DOTALL)
            if match:
                raw = match.group()
            result = json.loads(raw)
            result["mode"] = "groq"
            return result
        except Exception as e:
            print(f"⚠️  Groq hatası: {e}")
            return self._mock_response(missing_tags)

    def _mock_response(self, missing_tags: list) -> dict:
        suggestions = []
        for tag in missing_tags:
            tag_clean = tag.replace("#", "")
            suggestions.append({
                "tag": tag,
                "scenario_id": f"{tag_clean[:4].lower()}01",
                "title": f"Handle {tag_clean} state",
                "given": f"Given I am in {tag_clean} state {tag}",
                "when": ["When I perform an action"],
                "then": "Then next state is displayed #nextState"
            })
        return {"suggestions": suggestions, "mode": "mock"}

    def format_gherkin(self, result: dict) -> str:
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
        mode = result.get("mode", "groq")
        suggestions = result.get("suggestions", [])
        lines = []
        label = "Groq API (LLaMA 3.1)" if mode == "groq" else "Mock Mod"
        lines.append(f"🤖 AI Analyzer ({label})\n")
        lines.append(f"   {len(suggestions)} eksik senaryo için öneri üretildi:\n")
        for s in suggestions:
            lines.append(f"   ✍️  {s['scenario_id']} — {s['title']}")
            lines.append(f"       {s['given']}")
            for w in s["when"]:
                lines.append(f"       {w}")
            lines.append(f"       {s['then']}")
            lines.append("")
        return "\n".join(lines)
