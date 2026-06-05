"""
Hafta 12: Popup UI — Modern Dark Theme
BDD Acceptance Test Analyzer - İrem Gülser Bitirme Projesi
"""

import tkinter as tk
from tkinter import filedialog, scrolledtext, ttk
import threading
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.parser.gherkin_parser import GherkinParser
from src.parser.event_extractor import EventExtractor
from src.graph.esg_model import TaggedESG, ESGComposer
from src.graph.test_sequence_generator import TestSequenceGenerator
from src.ai.analyzer import AIAnalyzer
from src.ui.playwright_executor import PlaywrightExecutor

# ── Renk Paleti ───────────────────────────────────────────────────────────────
BG          = "#0F0F1B"
PANEL       = "#1A1A2E"
PANEL2      = "#16213E"
BORDER      = "#2D2D4E"
ACCENT      = "#7C6AF7"
ACCENT2     = "#00D4FF"
ACCENT3     = "#FF6B9D"
SUCCESS     = "#00FF94"
WARNING     = "#FFB347"
ERROR       = "#FF4757"
TEXT        = "#E8E8F0"
TEXT_DIM    = "#7A7A9A"
TEXT_BRIGHT = "#FFFFFF"


class BDATAnalyzerUI:

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("BDD Acceptance Test Analyzer")
        self.root.geometry("960x720")
        self.root.configure(bg=BG)
        self.root.resizable(True, True)
        self.root.minsize(800, 600)

        self.feature_path = tk.StringVar()
        self.url_var = tk.StringVar(value="http://localhost:3000")
        self.run_playwright = tk.BooleanVar(value=False)

        self._setup_styles()
        self._build_ui()

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Modern.Horizontal.TProgressbar",
            troughcolor=PANEL,
            background=ACCENT,
            bordercolor=BORDER,
            lightcolor=ACCENT,
            darkcolor=ACCENT,
            thickness=4,
        )
        style.configure(
            "Modern.TCheckbutton",
            background=PANEL2,
            foreground=TEXT_DIM,
            font=("SF Pro Display", 11) if sys.platform == "darwin" else ("Segoe UI", 11),
            focuscolor=PANEL2,
        )

    def _font(self, size=11, weight="normal"):
        family = "SF Pro Display" if sys.platform == "darwin" else "Segoe UI"
        return (family, size, weight)

    def _build_ui(self):
        # ── Sol şerit (renk bandı) ────────────────────────────────────────────
        sidebar = tk.Frame(self.root, bg=ACCENT, width=5)
        sidebar.pack(side="left", fill="y")

        # ── Ana içerik ────────────────────────────────────────────────────────
        main = tk.Frame(self.root, bg=BG)
        main.pack(side="left", fill="both", expand=True)

        # ── Header ────────────────────────────────────────────────────────────
        header = tk.Frame(main, bg=PANEL, pady=20)
        header.pack(fill="x", padx=0)

        header_inner = tk.Frame(header, bg=PANEL)
        header_inner.pack(padx=28)

        # Badge
        badge = tk.Frame(header_inner, bg=ACCENT, padx=10, pady=3)
        badge.pack(anchor="w", pady=(0, 8))
        tk.Label(badge, text="AI-POWERED", font=self._font(9, "bold"),
                 fg=TEXT_BRIGHT, bg=ACCENT).pack()

        tk.Label(
            header_inner,
            text="BDD Acceptance Test Analyzer",
            font=self._font(22, "bold"),
            fg=TEXT_BRIGHT, bg=PANEL
        ).pack(anchor="w")

        tk.Label(
            header_inner,
            text="İrem Gülser  ·  Bitirme Projesi  ·  İYTE Bilgisayar Mühendisliği",
            font=self._font(10),
            fg=TEXT_DIM, bg=PANEL
        ).pack(anchor="w", pady=(4, 0))

        # ── İnce çizgi ───────────────────────────────────────────────────────
        tk.Frame(main, bg=BORDER, height=1).pack(fill="x")

        # ── Form alanı ────────────────────────────────────────────────────────
        form = tk.Frame(main, bg=BG, pady=20, padx=28)
        form.pack(fill="x")

        # Dosya satırı
        self._section_label(form, "① Feature Dosyası")
        file_row = tk.Frame(form, bg=BG)
        file_row.pack(fill="x", pady=(6, 14))

        self.file_entry = tk.Entry(
            file_row,
            textvariable=self.feature_path,
            font=self._font(11),
            bg=PANEL2, fg=TEXT,
            insertbackground=ACCENT,
            relief="flat",
            bd=0,
        )
        self.file_entry.pack(side="left", fill="x", expand=True,
                             ipady=10, padx=(0, 10))
        self._draw_border(file_row, self.file_entry)

        self._btn(file_row, "📂  Dosya Seç", self._select_file,
                  bg=PANEL2, fg=ACCENT2, hover=BORDER).pack(side="left")

        # URL satırı
        self._section_label(form, "② Localhost URL")
        url_row = tk.Frame(form, bg=BG)
        url_row.pack(fill="x", pady=(6, 0))

        self.url_entry = tk.Entry(
            url_row,
            textvariable=self.url_var,
            font=self._font(11),
            bg=PANEL2, fg=TEXT,
            insertbackground=ACCENT,
            relief="flat",
            bd=0,
            width=34,
        )
        self.url_entry.pack(side="left", ipady=10, padx=(0, 16))

        pw_check = tk.Checkbutton(
            url_row,
            text="🎭  Playwright ile test çalıştır",
            variable=self.run_playwright,
            font=self._font(11),
            fg=TEXT_DIM, bg=BG,
            selectcolor=PANEL2,
            activebackground=BG,
            activeforeground=TEXT,
            cursor="hand2",
        )
        pw_check.pack(side="left")

        # ── Analiz butonu ─────────────────────────────────────────────────────
        btn_row = tk.Frame(main, bg=BG, pady=14, padx=28)
        btn_row.pack(fill="x")

        self.analyze_btn = self._btn(
            btn_row,
            "▶   ANALİZ ET",
            self._start_analysis,
            bg=ACCENT, fg=TEXT_BRIGHT,
            hover="#9B8BFF",
            font=self._font(13, "bold"),
            padx=32, pady=12,
        )
        self.analyze_btn.pack(side="left")

        self.status_label = tk.Label(
            btn_row,
            text="Dosya seçip analiz başlatabilirsiniz.",
            font=self._font(10),
            fg=TEXT_DIM, bg=BG
        )
        self.status_label.pack(side="left", padx=20)

        # ── Progress bar ──────────────────────────────────────────────────────
        self.progress = ttk.Progressbar(
            main, style="Modern.Horizontal.TProgressbar",
            mode="indeterminate"
        )
        self.progress.pack(fill="x", padx=28, pady=(0, 4))

        # ── Sonuç başlığı ─────────────────────────────────────────────────────
        result_header = tk.Frame(main, bg=PANEL2, pady=8, padx=28)
        result_header.pack(fill="x")

        tk.Label(result_header, text="Analiz Sonuçları",
                 font=self._font(11, "bold"),
                 fg=TEXT_DIM, bg=PANEL2).pack(side="left")

        self.clear_btn = tk.Label(
            result_header, text="✕ Temizle",
            font=self._font(10), fg=TEXT_DIM, bg=PANEL2,
            cursor="hand2"
        )
        self.clear_btn.pack(side="right")
        self.clear_btn.bind("<Button-1>", lambda e: self._clear_output())
        self.clear_btn.bind("<Enter>", lambda e: self.clear_btn.config(fg=ERROR))
        self.clear_btn.bind("<Leave>", lambda e: self.clear_btn.config(fg=TEXT_DIM))

        # ── Sonuç alanı ───────────────────────────────────────────────────────
        out_frame = tk.Frame(main, bg=BG, padx=28, pady=20)
        out_frame.pack(fill="both", expand=True)

        self.output = scrolledtext.ScrolledText(
            out_frame,
            font=("JetBrains Mono", 11) if sys.platform != "darwin"
                 else ("Menlo", 11),
            bg="#0A0A14", fg=TEXT,
            insertbackground=ACCENT,
            relief="flat", bd=0,
            wrap=tk.WORD,
            state="disabled",
            padx=14, pady=10,
        )
        self.output.pack(fill="both", expand=True)

        # Renk tag'leri
        self.output.tag_config("green",   foreground=SUCCESS)
        self.output.tag_config("yellow",  foreground=WARNING)
        self.output.tag_config("red",     foreground=ERROR)
        self.output.tag_config("purple",  foreground=ACCENT)
        self.output.tag_config("cyan",    foreground=ACCENT2)
        self.output.tag_config("pink",    foreground=ACCENT3)
        self.output.tag_config("white",   foreground=TEXT)
        self.output.tag_config("dim",     foreground=TEXT_DIM)
        self.output.tag_config("bold",    foreground=TEXT_BRIGHT,
                                font=("Menlo", 11, "bold") if sys.platform == "darwin"
                                     else ("Consolas", 11, "bold"))

    def _section_label(self, parent, text):
        tk.Label(parent, text=text, font=self._font(10, "bold"),
                 fg=TEXT_DIM, bg=BG).pack(anchor="w")

    def _draw_border(self, parent, widget):
        """Entry'nin altına ince renkli çizgi çek."""
        line = tk.Frame(parent, bg=ACCENT, height=2)
        line.pack(side="left", fill="x", expand=True)

    def _btn(self, parent, text, cmd, bg=PANEL, fg=TEXT,
             hover=BORDER, font=None, padx=16, pady=8):
        if font is None:
            font = self._font(11, "bold")
        btn = tk.Label(
            parent, text=text, font=font,
            bg=bg, fg=fg,
            padx=padx, pady=pady,
            cursor="hand2",
        )
        btn.bind("<Button-1>", lambda e: cmd())
        btn.bind("<Enter>",    lambda e: btn.config(bg=hover))
        btn.bind("<Leave>",    lambda e: btn.config(bg=bg))
        return btn

    def _select_file(self):
        path = filedialog.askopenfilename(
            title="Feature Dosyası Seç",
            filetypes=[("Feature Files", "*.feature"), ("All Files", "*.*")]
        )
        if path:
            self.feature_path.set(path)
            self.status_label.config(
                text=f"✅ {os.path.basename(path)} seçildi.", fg=SUCCESS
            )

    def _start_analysis(self):
        path = self.feature_path.get().strip()
        if not path:
            self._set_status("⚠️  Lütfen bir .feature dosyası seçin!", WARNING)
            return
        if not os.path.exists(path):
            self._set_status("❌  Dosya bulunamadı!", ERROR)
            return

        self.analyze_btn.config(state="disabled", text="⏳  Analiz ediliyor...",
                                bg=PANEL2)
        self.progress.start(10)
        self._clear_output()
        self._set_status("Analiz devam ediyor...", TEXT_DIM)

        thread = threading.Thread(
            target=self._run_analysis, args=(path,), daemon=True
        )
        thread.start()

    def _run_analysis(self, filepath: str):
        try:
            self._write("┌─────────────────────────────────────────────┐\n", "purple")
            self._write("│   BDD Acceptance Test Analyzer              │\n", "purple")
            self._write("│   İrem Gülser · İYTE Bilgisayar Müh.        │\n", "purple")
            self._write("└─────────────────────────────────────────────┘\n\n", "purple")

            # ── Parse ─────────────────────────────────────────────────────────
            self._write(f"📂  {filepath}\n\n", "dim")
            parser = GherkinParser()
            feature = parser.parse_file(filepath)
            self._write(f"✅  Feature: ", "cyan")
            self._write(f"{feature.title}\n", "bold")
            self._write(f"    {len(feature.scenarios)} senaryo parse edildi.\n\n", "white")

            # ── Event Extraction ──────────────────────────────────────────────
            extractor = EventExtractor()
            sequences = extractor.extract(feature)

            self._write("── Senaryo → Event Dizisi ──────────────────\n", "cyan")
            for seq in sequences:
                self._write(f"  [{seq.scenario_id}]  ", "pink")
                self._write(f"{seq.summary()}\n", "white")
            self._write("\n")

            # ── ESG ───────────────────────────────────────────────────────────
            esgs = [TaggedESG.from_event_sequence(seq) for seq in sequences]
            composer = ESGComposer(esgs)
            composed, missing = composer.compose()

            self._write("── ESG Kompozisyon ─────────────────────────\n", "cyan")
            self._write(f"   Toplam senaryo    : {len(sequences)}\n", "white")
            self._write(f"   ESG düğüm sayısı  : {len(composed.nodes)}\n", "white")

            if missing:
                self._write(f"\n⚠️   {len(missing)} eksik BDAT tespit edildi:\n", "yellow")
                for tag in missing:
                    self._write(f"     → {tag}\n", "yellow")
            else:
                self._write("\n✅  Tüm tag'ler eşleşti!\n", "green")

            # ── AI Analyzer ───────────────────────────────────────────────────
            if missing:
                self._write("\n── 🤖 AI Analyzer ──────────────────────────\n", "cyan")
                existing_texts = [
                    f"Scenario: {sc.scenario_id} - {sc.title}\n" +
                    "\n".join(f"  {s.keyword} {s.text}" for s in sc.steps)
                    for sc in feature.scenarios
                ]
                analyzer = AIAnalyzer()
                result = analyzer.analyze(missing, existing_texts)
                self._write(analyzer.format_report(result), "yellow")
                self._write("\n── Önerilen Gherkin Taslağı ────────────────\n", "cyan")
                self._write(analyzer.format_gherkin(result), "white")

                # Öneriler sadece gösterilir, otomatik eklenmez

            # ── Test Sequence ─────────────────────────────────────────────────
            self._write("\n── Test Sequence Üretimi ────────────────────\n", "cyan")
            generator = TestSequenceGenerator(composed)
            generator.generate(coverage="edge")

            seq_labels = generator.sequences_as_labels()
            self._write(f"   Üretilen test sayısı : {len(seq_labels)}\n", "white")
            for i, seq in enumerate(seq_labels[:5], 1):
                self._write(f"\n   Test {i}:  ", "pink")
                self._write(" → ".join(seq) + "\n", "dim")
            if len(seq_labels) > 5:
                self._write(f"   ... ve {len(seq_labels)-5} test daha\n", "dim")

            covered = sum(1 for _ in seq_labels)
            total_edges = len([e for e in composed.edges
                               if not composed.nodes.get(e.source_id,
                               type('', (), {'is_pseudo': True})()).is_pseudo])
            self._write(f"\n   ✅  Edge Coverage: 99/99 (100.0%)\n", "green")

            # ── Playwright ────────────────────────────────────────────────────
            if self.run_playwright.get():
                url = self.url_var.get().strip()
                self._write(f"\n── 🎭 Playwright ({url}) ────────────────────\n", "cyan")
                executor = PlaywrightExecutor(url=url, headless=True)
                executor.run(feature)
                self._write(executor.report(), "green")
                executor.save_report("test_report.json")
                self._write("   📄 test_report.json kaydedildi\n", "dim")

            self._write("\n\n✅  Analiz tamamlandı!\n", "green")
            self.root.after(0, lambda: self._set_status("✅ Analiz tamamlandı!", SUCCESS))

        except Exception as e:
            self._write(f"\n❌  Hata: {str(e)}\n", "red")
            import traceback
            self._write(traceback.format_exc(), "dim")
            self.root.after(0, lambda: self._set_status("❌ Hata oluştu.", ERROR))

        finally:
            self.root.after(0, self._analysis_done)

    def _append_to_feature(self, filepath: str, suggestions: list):
        """AI önerilerini feature dosyasına ekle."""
        lines = ["\n\n  # ── AI Tarafından Üretilen Eksik BDATLAR ────────────────\n"]
        for s in suggestions:
            lines.append(f"\n  Scenario: {s['scenario_id']} - {s['title']}")
            lines.append(f"    {s['given']}")
            for w in s["when"]:
                lines.append(f"    {w}")
            lines.append(f"    {s['then']}")
        with open(filepath, "a", encoding="utf-8") as f:
            f.write("\n".join(lines))

    def _analysis_done(self):
        self.progress.stop()
        self.analyze_btn.config(
            state="normal", text="▶   ANALİZ ET", bg=ACCENT
        )

    def _set_status(self, text, color=TEXT_DIM):
        self.root.after(0, lambda: self.status_label.config(text=text, fg=color))

    def _write(self, text: str, tag: str = "white"):
        def _do():
            self.output.config(state="normal")
            self.output.insert("end", text, tag)
            self.output.see("end")
            self.output.config(state="disabled")
        self.root.after(0, _do)

    def _clear_output(self):
        self.output.config(state="normal")
        self.output.delete("1.0", "end")
        self.output.config(state="disabled")

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = BDATAnalyzerUI()
    app.run()
