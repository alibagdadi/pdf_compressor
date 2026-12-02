"""Bilingual Tkinter interface for PDF Compressor."""

from __future__ import annotations

import locale
import os
import queue
import threading
from pathlib import Path
from tkinter import Tk, StringVar, filedialog, messagebox, simpledialog, ttk

from .compressor import (
    PROFILES,
    CompressionError,
    InvalidPasswordError,
    compress_pdf,
    default_output_path,
    pymupdf,
)


TEXT = {
    "en": {
        "app_title": "PDF Compressor",
        "subtitle": "Reduce PDF file size while keeping text and vector content sharp.",
        "language": "Language",
        "about": "About",
        "about_message": (
            "PDF Compressor 1.0.0\n"
            "Copyright (C) 2026 PDF Compressor contributors.\n\n"
            "License: GNU Affero General Public License v3.0 only (AGPL-3.0-only). "
            "You may copy, modify, and redistribute this software under the terms of that license. "
            "See the LICENSE file in the project source or visit https://www.gnu.org/licenses/agpl-3.0.html.\n\n"
            "This software is provided as-is, without warranty of any kind.\n\n"
            "PDF processing is performed locally on this computer."
        ),
        "source_pdf": "Source PDF",
        "output_file": "Save compressed PDF as",
        "browse": "Browse...",
        "choose_location": "Choose...",
        "compression_level": "Compression level",
        "compress_button": "Compress PDF",
        "ready": "Choose a PDF file to get started.",
        "ready_detail": "Text and vector content stay sharp. Embedded images are optimized.",
        "profile_quality": "Preserve quality",
        "profile_balanced": "Balanced (Recommended)",
        "profile_maximum": "Maximum compression",
        "profile_quality_desc": "Highest image quality with lighter compression.",
        "profile_balanced_desc": "A practical balance between image quality and file size.",
        "profile_maximum_desc": "Smaller files; image quality loss may be more noticeable.",
        "select_pdf_title": "Select a PDF file",
        "save_pdf_title": "Save compressed PDF",
        "pdf_files": "PDF files",
        "all_files": "All files",
        "default_output": "compressed.pdf",
        "source_ready": "PDF selected.",
        "source_size": "Source file size: {size}",
        "warning_title": "PDF Compressor",
        "error_title": "PDF Compressor - Error",
        "warning_select": "Please select a valid PDF file first.",
        "warning_extension": "The selected source file is not a PDF.",
        "warning_output": "Please choose where to save the compressed PDF.",
        "warning_same_path": "The output file must be different from the source file.",
        "warning_overwrite": "This file already exists. Do you want to replace it?",
        "warning_invalid_pdf": "The selected file could not be opened as a PDF:\n{error}",
        "password_prompt": "Enter the PDF password:",
        "working": "Compressing PDF...",
        "working_detail": "Processing images and optimizing the PDF structure. Large files may take longer.",
        "success": "Compression completed.",
        "success_detail": "Before: {before}   |   After: {after}   |   Saved: {percent:.1f}% ({saved})",
        "no_change": "The file size did not change: {size}. The PDF may already be optimized.",
        "original_kept": "No smaller result was produced. The original PDF was copied without changes ({size}).",
        "done_title": "Compression complete",
        "done_message": "Compression completed.\n\n{detail}\n\nPages: {pages}\nSaved to:\n{path}",
        "failed": "Compression failed.",
        "error_missing_dependency": "PyMuPDF is not installed. Run: python -m pip install -r requirements.txt",
        "error_prefix": "Could not complete compression:\n{error}",
        "language_english": "English",
        "language_turkish": "Türkçe",
        "footer": "Your original PDF is never overwritten.",
        "password_error": "The password is missing or incorrect.",
    },
    "tr": {
        "app_title": "PDF Sıkıştırıcı",
        "subtitle": "Metin ve vektör netliğini koruyarak PDF dosya boyutunu azaltın.",
        "language": "Dil",
        "about": "Hakkında",
        "about_message": (
            "PDF Sıkıştırıcı 1.0.0\n"
            "Copyright (C) 2026 PDF Compressor contributors.\n\n"
            "Lisans: GNU Affero General Public License v3.0 only (AGPL-3.0-only). "
            "Bu yazılımı ilgili lisans koşullarıyla kopyalayabilir, değiştirebilir ve "
            "yeniden dağıtabilirsiniz. Proje kaynaklarındaki LICENSE dosyasına veya https://www.gnu.org/licenses/agpl-3.0.html adresine bakın.\n\n"
            "Bu yazılım olduğu gibi sunulur; hiçbir garanti verilmez.\n\n"
            "PDF işlemleri bu bilgisayarda yerel olarak gerçekleştirilir."
        ),
        "source_pdf": "Kaynak PDF",
        "output_file": "Sıkıştırılmış PDF'nin kaydedileceği yer",
        "browse": "Gözat...",
        "choose_location": "Konum seç...",
        "compression_level": "Sıkıştırma seviyesi",
        "compress_button": "PDF'yi sıkıştır",
        "ready": "Başlamak için bir PDF dosyası seçin.",
        "ready_detail": "Metin ve vektör içerikler netliğini korur. Gömülü görseller optimize edilir.",
        "profile_quality": "Kaliteyi koru",
        "profile_balanced": "Dengeli (Önerilen)",
        "profile_maximum": "Maksimum sıkıştırma",
        "profile_quality_desc": "Daha hafif sıkıştırma ile en yüksek görsel kalitesi.",
        "profile_balanced_desc": "Görsel kalitesi ve dosya boyutu arasında dengeli tercih.",
        "profile_maximum_desc": "Daha küçük dosyalar; görsellerde kalite kaybı daha belirgin olabilir.",
        "select_pdf_title": "PDF dosyası seçin",
        "save_pdf_title": "Sıkıştırılmış PDF'yi kaydedin",
        "pdf_files": "PDF dosyaları",
        "all_files": "Tüm dosyalar",
        "default_output": "compressed.pdf",
        "source_ready": "PDF seçildi.",
        "source_size": "Kaynak dosya boyutu: {size}",
        "warning_title": "PDF Sıkıştırıcı",
        "error_title": "PDF Sıkıştırıcı - Hata",
        "warning_select": "Lütfen önce geçerli bir PDF dosyası seçin.",
        "warning_extension": "Seçilen kaynak dosya PDF değil.",
        "warning_output": "Lütfen sıkıştırılmış PDF'nin kaydedileceği konumu seçin.",
        "warning_same_path": "Çıktı dosyası kaynak dosyadan farklı olmalıdır.",
        "warning_overwrite": "Bu dosya zaten mevcut. Üzerine yazmak istiyor musunuz?",
        "warning_invalid_pdf": "Seçilen dosya PDF olarak açılamadı:\n{error}",
        "password_prompt": "PDF parolasını girin:",
        "working": "PDF sıkıştırılıyor...",
        "working_detail": "Görseller işleniyor ve PDF yapısı optimize ediliyor. Büyük dosyalar daha uzun sürebilir.",
        "success": "Sıkıştırma tamamlandı.",
        "success_detail": "Önce: {before}   |   Sonra: {after}   |   Kazanım: %{percent:.1f} ({saved})",
        "no_change": "Dosya boyutu değişmedi: {size}. PDF zaten optimize edilmiş olabilir.",
        "original_kept": "Daha küçük bir sonuç elde edilemedi. Orijinal PDF değiştirilmeden kopyalandı ({size}).",
        "done_title": "Sıkıştırma tamamlandı",
        "done_message": "Sıkıştırma tamamlandı.\n\n{detail}\n\nSayfa: {pages}\nKaydedildi:\n{path}",
        "failed": "Sıkıştırma başarısız.",
        "error_missing_dependency": (
            "PyMuPDF kurulu değil. Şu komutu çalıştırın: "
            "python -m pip install -r requirements.txt"
        ),
        "error_prefix": "Sıkıştırma tamamlanamadı:\n{error}",
        "language_english": "English",
        "language_turkish": "Türkçe",
        "footer": "Orijinal PDF dosyanızın üzerine hiçbir zaman yazılmaz.",
        "password_error": "Parola eksik veya hatalı.",
    },
}


class PDFCompressorApp:
    def __init__(self, root: Tk) -> None:
        self.root = root
        self.language_code = self._detect_language()
        self.input_var = StringVar()
        self.output_var = StringVar()
        self.language_var = StringVar()
        self.profile_var = StringVar()
        self.profile_id = "balanced"
        self.status_var = StringVar()
        self.detail_var = StringVar()
        self.events: queue.Queue[tuple] = queue.Queue()
        self.busy = False
        self.last_output_path: str | None = None

        self._build_ui()
        self.root.after(120, self._process_events)

    @staticmethod
    def _detect_language() -> str:
        try:
            language_name = (locale.getlocale()[0] or "").lower()
        except (ValueError, TypeError):
            language_name = ""
        return "tr" if language_name.startswith("tr") else "en"

    def t(self, key: str) -> str:
        return TEXT[self.language_code][key]

    def _language_label(self, code: str) -> str:
        key = "language_turkish" if code == "tr" else "language_english"
        return self.t(key)

    def _build_ui(self) -> None:
        for child in self.root.winfo_children():
            child.destroy()

        self.root.title(self.t("app_title"))
        self.root.geometry("760x590")
        self.root.minsize(700, 550)
        self.root.configure(bg="#f3f5f8")

        self.status_var.set(self.t("ready"))
        self.detail_var.set(self.t("ready_detail"))

        self._setup_style()
        outer = ttk.Frame(self.root, padding=(28, 24))
        outer.pack(fill="both", expand=True)

        header = ttk.Frame(outer)
        header.pack(fill="x", pady=(0, 20))
        title_area = ttk.Frame(header)
        title_area.pack(side="left", fill="x", expand=True)
        ttk.Label(title_area, text=self.t("app_title"), style="Title.TLabel").pack(anchor="w")
        ttk.Label(title_area, text=self.t("subtitle"), style="Subtitle.TLabel").pack(anchor="w", pady=(5, 0))

        language_area = ttk.Frame(header)
        language_area.pack(side="right", anchor="ne", padx=(12, 0))
        ttk.Label(language_area, text=self.t("language"), style="Small.TLabel").pack(anchor="w", pady=(0, 4))
        language_values = [self.t("language_english"), self.t("language_turkish")]
        self.language_var.set(self._language_label(self.language_code))
        self.language_combo = ttk.Combobox(
            language_area,
            textvariable=self.language_var,
            values=language_values,
            state="readonly",
            width=12,
        )
        self.language_combo.pack(anchor="e")
        self.language_combo.bind("<<ComboboxSelected>>", self._on_language_changed)
        self.about_button = ttk.Button(language_area, text=self.t("about"), command=self._show_about)
        self.about_button.pack(anchor="e", pady=(7, 0))

        card = ttk.Frame(outer, style="Card.TFrame", padding=22)
        card.pack(fill="both", expand=True)

        ttk.Label(card, text=self.t("source_pdf"), style="Field.TLabel").pack(anchor="w")
        source_row = ttk.Frame(card, style="Card.TFrame")
        source_row.pack(fill="x", pady=(7, 18))
        self.input_entry = ttk.Entry(source_row, textvariable=self.input_var)
        self.input_entry.pack(side="left", fill="x", expand=True, ipady=7)
        self.browse_input_button = ttk.Button(source_row, text=self.t("browse"), command=self._browse_input)
        self.browse_input_button.pack(side="left", padx=(10, 0))

        ttk.Label(card, text=self.t("output_file"), style="Field.TLabel").pack(anchor="w")
        output_row = ttk.Frame(card, style="Card.TFrame")
        output_row.pack(fill="x", pady=(7, 18))
        self.output_entry = ttk.Entry(output_row, textvariable=self.output_var)
        self.output_entry.pack(side="left", fill="x", expand=True, ipady=7)
        self.browse_output_button = ttk.Button(output_row, text=self.t("choose_location"), command=self._browse_output)
        self.browse_output_button.pack(side="left", padx=(10, 0))

        ttk.Label(card, text=self.t("compression_level"), style="Field.TLabel").pack(anchor="w")
        profile_values = [self.t(f"profile_{profile_id}") for profile_id in PROFILES]
        self.profile_name_to_id = {
            self.t(f"profile_{profile_id}"): profile_id for profile_id in PROFILES
        }
        profile_row = ttk.Frame(card, style="Card.TFrame")
        profile_row.pack(fill="x", pady=(7, 0))
        self.profile_var.set(self.t(f"profile_{self.profile_id}"))
        self.profile_combo = ttk.Combobox(
            profile_row,
            textvariable=self.profile_var,
            values=profile_values,
            state="readonly",
        )
        self.profile_combo.pack(fill="x", expand=True)
        self.profile_combo.bind("<<ComboboxSelected>>", self._on_profile_changed)
        self.profile_description = ttk.Label(
            card,
            text=self.t(f"profile_{self.profile_id}_desc"),
            style="Help.TLabel",
            wraplength=650,
        )
        self.profile_description.pack(anchor="w", pady=(6, 20))

        action_row = ttk.Frame(card, style="Card.TFrame")
        action_row.pack(fill="x", pady=(2, 0))
        self.compress_button = ttk.Button(
            action_row,
            text=self.t("compress_button"),
            style="Accent.TButton",
            command=self._start_compression,
        )
        self.compress_button.pack(side="left")
        self.progress = ttk.Progressbar(action_row, mode="indeterminate", length=240)
        self.progress.pack(side="left", fill="x", expand=True, padx=(18, 0), pady=8)

        ttk.Label(outer, textvariable=self.status_var, style="Status.TLabel").pack(anchor="w", pady=(15, 4))
        ttk.Label(outer, textvariable=self.detail_var, style="Small.TLabel", wraplength=700).pack(anchor="w")
        ttk.Label(outer, text=self.t("footer"), style="Footer.TLabel").pack(anchor="w", pady=(12, 0))

        if pymupdf is None:
            self.status_var.set(self.t("error_missing_dependency"))
            self.compress_button.configure(state="disabled")

    def _setup_style(self) -> None:
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure("TFrame", background="#f3f5f8")
        style.configure("Card.TFrame", background="#ffffff")
        style.configure("TLabel", background="#f3f5f8", foreground="#18212b", font=("Segoe UI", 10))
        style.configure("Title.TLabel", background="#f3f5f8", foreground="#121926", font=("Segoe UI", 22, "bold"))
        style.configure("Subtitle.TLabel", background="#f3f5f8", foreground="#667085", font=("Segoe UI", 9))
        style.configure("Small.TLabel", background="#f3f5f8", foreground="#667085", font=("Segoe UI", 9))
        style.configure("Footer.TLabel", background="#f3f5f8", foreground="#8a94a3", font=("Segoe UI", 8))
        style.configure("Field.TLabel", background="#ffffff", foreground="#202939", font=("Segoe UI", 10, "bold"))
        style.configure("Help.TLabel", background="#ffffff", foreground="#667085", font=("Segoe UI", 9))
        style.configure("Status.TLabel", background="#f3f5f8", foreground="#18212b", font=("Segoe UI", 10, "bold"))
        style.configure("TButton", font=("Segoe UI", 9), padding=(13, 8))
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"), padding=(18, 11))
        style.configure("TCombobox", padding=7)
        style.configure("Horizontal.TProgressbar", troughcolor="#e6ebf1", background="#3478d4")

    def _on_language_changed(self, _event=None) -> None:
        selected = self.language_var.get()
        self.language_code = "tr" if selected == "Türkçe" else "en"
        self._build_ui()

    def _on_profile_changed(self, _event=None) -> None:
        self.profile_id = self.profile_name_to_id.get(self.profile_var.get(), "balanced")
        self.profile_description.configure(text=self.t(f"profile_{self.profile_id}_desc"))

    def _show_about(self) -> None:
        messagebox.showinfo(self.t("about"), self.t("about_message"), parent=self.root)

    def _browse_input(self) -> None:
        path = filedialog.askopenfilename(
            parent=self.root,
            title=self.t("select_pdf_title"),
            filetypes=[(self.t("pdf_files"), "*.pdf"), (self.t("all_files"), "*.*")],
        )
        if path:
            self.input_var.set(path)
            self.output_var.set(str(default_output_path(path)))
            self.status_var.set(self.t("source_ready"))
            self.detail_var.set(self.t("source_size").format(size=self._format_size(Path(path).stat().st_size)))

    def _browse_output(self) -> None:
        initial_name = Path(self.output_var.get()).name if self.output_var.get() else self.t("default_output")
        path = filedialog.asksaveasfilename(
            parent=self.root,
            title=self.t("save_pdf_title"),
            defaultextension=".pdf",
            initialfile=initial_name,
            filetypes=[(self.t("pdf_files"), "*.pdf")],
        )
        if path:
            self.output_var.set(path)

    @staticmethod
    def _format_size(size: int) -> str:
        value = float(size)
        for unit in ("B", "KB", "MB", "GB", "TB"):
            if value < 1024 or unit == "TB":
                return f"{int(value)} {unit}" if unit == "B" else f"{value:.2f} {unit}"
            value /= 1024
        return f"{value:.2f} TB"

    def _start_compression(self) -> None:
        if self.busy:
            return

        source = self.input_var.get().strip()
        output = self.output_var.get().strip()

        if not source or not Path(source).is_file():
            messagebox.showwarning(self.t("warning_title"), self.t("warning_select"), parent=self.root)
            return
        if Path(source).suffix.lower() != ".pdf":
            messagebox.showwarning(self.t("warning_title"), self.t("warning_extension"), parent=self.root)
            return
        if not output:
            messagebox.showwarning(self.t("warning_title"), self.t("warning_output"), parent=self.root)
            return
        if Path(output).suffix.lower() != ".pdf":
            output += ".pdf"
            self.output_var.set(output)
        if Path(source).resolve() == Path(output).resolve():
            messagebox.showwarning(self.t("warning_title"), self.t("warning_same_path"), parent=self.root)
            return
        if Path(output).exists() and not messagebox.askyesno(
            self.t("warning_title"), self.t("warning_overwrite"), parent=self.root
        ):
            return

        password = None
        try:
            with pymupdf.open(source) as probe:
                needs_password = probe.needs_pass
        except Exception as exc:
            messagebox.showerror(
                self.t("error_title"),
                self.t("warning_invalid_pdf").format(error=exc),
                parent=self.root,
            )
            return

        if needs_password:
            password = simpledialog.askstring(
                self.t("warning_title"), self.t("password_prompt"), show="*", parent=self.root
            )
            if password is None:
                return

        self.busy = True
        self._set_controls_enabled(False)
        self.progress.start(12)
        self.status_var.set(self.t("working"))
        self.detail_var.set(self.t("working_detail"))

        worker = threading.Thread(
            target=self._compression_worker,
            args=(source, output, self.profile_id, password),
            daemon=True,
        )
        worker.start()

    def _compression_worker(
        self, source: str, output: str, profile_id: str, password: str | None
    ) -> None:
        try:
            result = compress_pdf(source, output, profile_id, password)
            self.events.put(("success", output, result))
        except InvalidPasswordError:
            self.events.put(("error", self.t("password_error")))
        except CompressionError as exc:
            self.events.put(("error", str(exc)))
        except Exception as exc:  # Last-resort protection for unexpected worker errors.
            self.events.put(("error", str(exc)))

    def _process_events(self) -> None:
        try:
            while True:
                event = self.events.get_nowait()
                self.progress.stop()
                self.busy = False
                self._set_controls_enabled(True)

                if event[0] == "success":
                    _, output, result = event
                    self.last_output_path = output
                    before = self._format_size(result.source_size)
                    after = self._format_size(result.output_size)

                    if result.original_kept:
                        detail = self.t("original_kept").format(size=after)
                        self.status_var.set(self.t("success"))
                    elif result.saved_bytes > 0:
                        detail = self.t("success_detail").format(
                            before=before,
                            after=after,
                            percent=result.saved_percent,
                            saved=self._format_size(result.saved_bytes),
                        )
                        self.status_var.set(self.t("success"))
                    else:
                        detail = self.t("no_change").format(size=after)
                        self.status_var.set(self.t("success"))

                    self.detail_var.set(detail)
                    messagebox.showinfo(
                        self.t("done_title"),
                        self.t("done_message").format(
                            detail=detail,
                            pages=result.page_count,
                            path=output,
                        ),
                        parent=self.root,
                    )
                elif event[0] == "error":
                    error_text = event[1]
                    self.status_var.set(self.t("failed"))
                    self.detail_var.set(error_text)
                    messagebox.showerror(
                        self.t("error_title"),
                        self.t("error_prefix").format(error=error_text),
                        parent=self.root,
                    )
        except queue.Empty:
            pass
        self.root.after(120, self._process_events)

    def _set_controls_enabled(self, enabled: bool) -> None:
        state = "normal" if enabled else "disabled"
        for widget_name in (
            "input_entry",
            "output_entry",
            "browse_input_button",
            "browse_output_button",
            "compress_button",
            "language_combo",
        ):
            widget = getattr(self, widget_name, None)
            if widget is not None:
                try:
                    widget.configure(state=state)
                except Exception:
                    pass
        profile_combo = getattr(self, "profile_combo", None)
        if profile_combo is not None:
            profile_combo.configure(state="readonly" if enabled else "disabled")


def main() -> None:
    root = Tk()
    PDFCompressorApp(root)
    root.mainloop()
