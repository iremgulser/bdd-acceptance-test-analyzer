# BDD Acceptance Test Analyzer

**İrem Gülser | Graduation Project | IYTE Computer Engineering**  
**Advisor: Prof. Dr. Tuğkan Tuğlular**

> Based on: *On the Composability of Behavior Driven Acceptance Tests* — Tuğlular, SOFTENG 2021

---

## About

An AI-powered web tool that automatically detects missing Behavior Driven Acceptance Tests (BDATs) using Tagged Event Sequence Graphs (ESGs) and the Elimination by Combination algorithm. Missing scenarios are suggested by Groq AI (LLaMA 3.1) as Gherkin templates.

**Validated on e-commerce test suite:** 15 original scenarios → 5 missing BDATs detected → 20 complete scenarios → 60 test sequences with 100% edge coverage.

---

## Tech Stack

- **Python 3.11** — Core pipeline
- **Tagged ESG Model** — Scenario composition and missing BDAT detection
- **Groq API (LLaMA 3.1)** — AI-assisted Gherkin scenario generation
- **Streamlit** — Web-based user interface

---

## Installation

```bash
# 1. Clone the repository
git clone https://github.com/iremgulser/bdd-acceptance-test-analyzer.git
cd bdd-acceptance-test-analyzer

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set Groq API key
export GROQ_API_KEY="your_key_here"
# Get a free key at: https://console.groq.com

# 4. Run the web interface
streamlit run src/ui/streamlit_app.py
```

---

## Project Structure

```
gradproject/
├── main.py                            ← CLI pipeline runner
├── src/
│   ├── parser/
│   │   ├── gherkin_parser.py          ← Parses .feature files
│   │   └── event_extractor.py         ← Extracts events and #tags
│   ├── graph/
│   │   ├── esg_model.py               ← Tagged ESG + Elimination by Combination
│   │   └── test_sequence_generator.py ← CES generation (edge coverage)
│   ├── ai/
│   │   └── analyzer.py                ← Groq API integration (LLaMA 3.1)
│   └── ui/
│       └── streamlit_app.py           ← Streamlit web interface
├── tests/features/
│   ├── ecommerce_original_15.feature  ← 15 scenarios — 5 missing BDATs
│   └── ecommerce_complete_20.feature  ← 20 scenarios — 0 missing BDATs
└── requirements.txt
```

---

## How It Works

1. Upload any Gherkin `.feature` file
2. Scenarios are modeled as **Tagged ESGs** — `#tags` in Given/Then clauses serve as composition points
3. **Elimination by Combination** detects unmatched tags → missing BDATs
4. **Groq AI (LLaMA 3.1)** generates Gherkin scenario templates for each missing tag
5. Select suggestions → download updated `.feature` file
6. **Test sequences** generated with 100% edge coverage

---

## Demo

| File | Scenarios | Missing BDATs | Test Sequences |
|------|-----------|---------------|----------------|
| `ecommerce_original_15.feature` | 15 | 5 | 35 |
| `ecommerce_complete_20.feature` | 20 | 0 | 60 |

**5 missing BDATs detected:** `#orderConfirmed` · `#orderDetail` · `#accountPage` · `#checkoutPage` · `#filteredList`

---

## Web Interface

Four sections via clickable navigation cards:

- **📄 Scenarios** — Parsed scenario table with entry/exit tags
- **🔗 ESG Analysis** — Event sequences with color-coded tag nodes and missing BDAT badges
- **🤖 AI Suggestions** — Groq-generated Gherkin templates with checkbox selection and file download
- **🧪 Test Sequences** — Complete Event Sequences sorted by step count

---

## Results

| Metric | Value |
|--------|-------|
| Original scenarios | 15 |
| Missing BDATs detected | 5 |
| After AI completion | 20 |
| ESG nodes | 80 |
| Test sequences | 60 |
| Edge coverage | 100% |

---

## Future Work

- Playwright integration for browser-based test execution
- CI/CD pipeline integration for continuous test completeness monitoring
- API testing domain extension
- Ontology-based semantic scenario analysis

---

## Reference

T. Tuğlular, "On the Composability of Behavior Driven Acceptance Tests," in *Proc. SOFTENG 2021*, IARIA, 2021.
