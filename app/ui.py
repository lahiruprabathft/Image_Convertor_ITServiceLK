from __future__ import annotations
import threading, queue
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
from PIL import Image, ImageOps
from .converter import SUPPORTED_EXTENSIONS, convert_file, images_to_pdf
from .image_utils import image_info, human_size

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

# Design palette inspired by the redesign concept: deep navy surfaces and vivid blue accents.
av = {
    "bg": "#071426", "sidebar": "#091B32", "panel": "#10243F", "panel2": "#132B4A",
    "border": "#29466A", "accent": "#1687F8", "accent_hover": "#0E6DD0", "cyan": "#22C5F6",
    "muted": "#9BB1CA", "text": "#F4F8FF", "green": "#30D17C", "danger": "#F16C7D"
}


class ImageConverterApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("ITServiceLK Image Converter")
        self.geometry("1360x860")
        self.minsize(1050, 720)
        self.configure(fg_color=av["bg"])
        self.files: list[Path] = []
        self.output_dir = Path.home() / "Pictures" / "ITServiceLK-Converted"
        self.events = queue.Queue()
        self.preview_refs = []
        self.mode = "convert"
        self._build_ui()
        self.refresh_files()
        self.after(100, self._poll_events)

    def _build_ui(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        # Sidebar
        sidebar = ctk.CTkFrame(self, width=235, fg_color=av["sidebar"], corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)
        brand = ctk.CTkFrame(sidebar, fg_color="transparent")
        brand.pack(fill="x", padx=22, pady=(27, 28))
        ctk.CTkLabel(brand, text="ITServiceLK", font=ctk.CTkFont(size=27, weight="bold"), text_color=av["text"]).pack(anchor="w")
        ctk.CTkLabel(brand, text="IMAGE CONVERTER", font=ctk.CTkFont(size=11, weight="bold"), text_color=av["cyan"]).pack(anchor="w", pady=(3, 0))
        self.nav_buttons = {}
        self._nav(sidebar, "convert", "▣", "Convert Images")
        self._nav(sidebar, "batch", "▰", "Batch Processing")
        self._nav(sidebar, "compression", "⇲", "Compression")
        self._nav(sidebar, "pdf", "▤", "Image to PDF")
        spacer = ctk.CTkFrame(sidebar, fg_color="transparent")
        spacer.pack(fill="both", expand=True)
        ctk.CTkFrame(sidebar, height=1, fg_color=av["border"]).pack(fill="x", padx=24, pady=(0, 14))
        ctk.CTkLabel(sidebar, text="◉  About", text_color=av["muted"], anchor="w").pack(fill="x", padx=25, pady=(0, 10))
        ctk.CTkLabel(sidebar, text="Simple. Fast. Offline.", text_color=av["muted"], font=ctk.CTkFont(size=12, slant="italic")).pack(anchor="w", padx=25, pady=(0, 22))
        ctk.CTkLabel(sidebar, text="ITServiceLK", font=ctk.CTkFont(size=18, weight="bold"), text_color=av["cyan"]).pack(anchor="w", padx=25, pady=(0, 4))
        ctk.CTkLabel(sidebar, text="IT Solutions for a Smarter Tomorrow", font=ctk.CTkFont(size=9), text_color=av["muted"]).pack(anchor="w", padx=25, pady=(0, 18))

        # Main content
        main = ctk.CTkFrame(self, fg_color=av["bg"], corner_radius=0)
        main.grid(row=0, column=1, sticky="nsew", padx=(0, 18), pady=14)
        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure(2, weight=1)
        header = ctk.CTkFrame(main, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(2, 15))
        header.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(header, text="✦  Image Converter", font=ctk.CTkFont(size=30, weight="bold"), text_color=av["text"]).grid(row=0, column=0, sticky="w")
        self.subtitle = ctk.CTkLabel(header, text="Convert images quickly and easily on your computer.", text_color=av["muted"])
        self.subtitle.grid(row=1, column=0, sticky="w", pady=(3, 0))
        self.theme_menu = ctk.CTkOptionMenu(header, values=["Dark", "Light", "System"], command=self._change_theme,
                                             width=115, fg_color=av["panel2"], button_color=av["accent"], button_hover_color=av["accent_hover"])
        self.theme_menu.set("Dark")
        self.theme_menu.grid(row=0, column=1, rowspan=2, padx=(10, 0))

        # File intake panel
        upload = ctk.CTkFrame(main, fg_color=av["panel"], corner_radius=14, border_width=1, border_color=av["border"])
        upload.grid(row=1, column=0, sticky="ew", pady=(0, 16))
        upload.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(upload, text="⇧", font=ctk.CTkFont(size=42, weight="bold"), text_color=av["cyan"]).grid(row=0, column=0, pady=(10, 0))
        ctk.CTkLabel(upload, text="Add images or PDF files", font=ctk.CTkFont(size=18, weight="bold"), text_color=av["text"]).grid(row=1, column=0, pady=(0, 3))
        ctk.CTkLabel(upload, text="Browse files from your computer  ·  JPG  PNG  WEBP  BMP  TIFF  PDF", text_color=av["muted"]).grid(row=2, column=0)
        ctk.CTkButton(upload, text="＋  Browse files", command=self.add_files, width=160, height=36,
                       corner_radius=8, fg_color=av["accent"], hover_color=av["accent_hover"]).grid(row=3, column=0, pady=(12, 15))

        content = ctk.CTkFrame(main, fg_color="transparent")
        content.grid(row=2, column=0, sticky="nsew")
        content.grid_columnconfigure(0, weight=3, uniform="panels")
        content.grid_columnconfigure(1, weight=2, uniform="panels")
        content.grid_rowconfigure(0, weight=1)

        # Selected file cards
        files_panel = ctk.CTkFrame(content, fg_color=av["panel"], corner_radius=14, border_width=1, border_color=av["border"])
        files_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        files_panel.grid_columnconfigure(0, weight=1)
        files_panel.grid_rowconfigure(1, weight=1)
        top = ctk.CTkFrame(files_panel, fg_color=av["panel2"], corner_radius=12)
        top.grid(row=0, column=0, sticky="ew", padx=1, pady=1)
        top.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(top, text="▣  Selected Files", font=ctk.CTkFont(size=17, weight="bold"), text_color=av["text"]).grid(row=0, column=0, sticky="w", padx=15, pady=13)
        self.file_count = ctk.CTkLabel(top, text="0 files", text_color=av["muted"])
        self.file_count.grid(row=0, column=1, padx=15)
        self.file_list = ctk.CTkScrollableFrame(files_panel, fg_color="transparent")
        self.file_list.grid(row=1, column=0, sticky="nsew", padx=10, pady=9)
        actions = ctk.CTkFrame(files_panel, fg_color="transparent")
        actions.grid(row=2, column=0, sticky="ew", padx=14, pady=(0, 13))
        ctk.CTkButton(actions, text="＋  Add More Files", command=self.add_files, width=145, height=34,
                      fg_color=av["panel2"], hover_color=av["border"], text_color=av["text"]).pack(side="left")
        ctk.CTkButton(actions, text="Clear All", command=self.clear_files, width=95, height=34,
                      fg_color="transparent", hover_color=av["border"], text_color=av["muted"]).pack(side="right")

        # Settings
        settings = ctk.CTkFrame(content, fg_color=av["panel"], corner_radius=14, border_width=1, border_color=av["border"])
        settings.grid(row=0, column=1, sticky="nsew")
        settings.grid_columnconfigure(0, weight=1)
        settings.grid_rowconfigure(0, weight=1)
        self.settings_scroll = ctk.CTkScrollableFrame(settings, fg_color="transparent")
        self.settings_scroll.grid(row=0, column=0, sticky="nsew", padx=2, pady=(2, 0))
        body = self.settings_scroll
        ctk.CTkLabel(body, text="⚙  Conversion Settings", font=ctk.CTkFont(size=17, weight="bold"), text_color=av["text"]).pack(anchor="w", padx=15, pady=(13, 12))
        self._section_label(body, "Output Format")
        self.format_menu = ctk.CTkOptionMenu(body, values=["JPG", "PNG", "WebP", "BMP", "TIFF", "PDF"], height=36,
                                            fg_color=av["panel2"], button_color=av["accent"], button_hover_color=av["accent_hover"])
        self.format_menu.set("JPG")
        self.format_menu.pack(fill="x", padx=14, pady=(5, 12))
        quality_header = ctk.CTkFrame(body, fg_color="transparent")
        quality_header.pack(fill="x", padx=14)
        ctk.CTkLabel(quality_header, text="Image Quality", text_color=av["muted"]).pack(side="left")
        self.quality_value = ctk.CTkLabel(quality_header, text="85%", text_color=av["cyan"], font=ctk.CTkFont(weight="bold"))
        self.quality_value.pack(side="right")
        self.quality = ctk.CTkSlider(body, from_=10, to=100, number_of_steps=90, command=self._quality_changed,
                                   progress_color=av["accent"], button_color=av["cyan"], button_hover_color=av["accent"])
        self.quality.set(85)
        self.quality.pack(fill="x", padx=14, pady=(1, 12))
        self._section_label(body, "Resize (Optional)")
        resize = ctk.CTkFrame(body, fg_color="transparent")
        resize.pack(fill="x", padx=14, pady=(5, 4))
        self.width_entry = ctk.CTkEntry(resize, placeholder_text="Width (px)", height=36, fg_color=av["panel2"], border_color=av["border"])
        self.width_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))
        self.height_entry = ctk.CTkEntry(resize, placeholder_text="Height (px)", height=36, fg_color=av["panel2"], border_color=av["border"])
        self.height_entry.pack(side="left", fill="x", expand=True, padx=(5, 0))
        ctk.CTkLabel(body, text="Keep proportions · leave blank to preserve original size", text_color=av["muted"], font=ctk.CTkFont(size=11)).pack(anchor="w", padx=14, pady=(0, 12))
        self._section_label(body, "Save To")
        outrow = ctk.CTkFrame(body, fg_color=av["panel2"], corner_radius=8)
        outrow.pack(fill="x", padx=14, pady=(5, 12))
        self.output_label = ctk.CTkLabel(outrow, text=str(self.output_dir), anchor="w", text_color=av["text"], wraplength=250, justify="left")
        self.output_label.pack(side="left", fill="x", expand=True, padx=10, pady=10)
        ctk.CTkButton(outrow, text="Browse", width=70, height=32, command=self.choose_output,
                      fg_color=av["accent"], hover_color=av["accent_hover"]).pack(side="right", padx=7, pady=6)
        ctk.CTkLabel(body, text="✔  Files stay on this computer", text_color=av["green"], font=ctk.CTkFont(size=12)).pack(anchor="w", padx=15, pady=(0, 14))

        # Fixed bottom controls so Convert is always visible
        footer_controls = ctk.CTkFrame(settings, fg_color=av["panel2"], corner_radius=12)
        footer_controls.grid(row=1, column=0, sticky="ew", padx=9, pady=9)
        footer_controls.grid_columnconfigure(0, weight=1)
        self.progress = ctk.CTkProgressBar(footer_controls, height=8, progress_color=av["accent"], fg_color=av["border"])
        self.progress.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 4))
        self.progress.set(0)
        self.status = ctk.CTkLabel(footer_controls, text="Ready to convert", text_color=av["muted"], anchor="w")
        self.status.grid(row=1, column=0, sticky="ew", padx=10, pady=(2, 6))
        self.convert_button = ctk.CTkButton(footer_controls, text="⟳   Convert Files     ›", height=48,
            font=ctk.CTkFont(size=16, weight="bold"), corner_radius=9, command=self.start_conversion,
            fg_color=av["accent"], hover_color=av["accent_hover"])
        self.convert_button.grid(row=2, column=0, sticky="ew", padx=8, pady=(0, 9))

        bottom = ctk.CTkFrame(main, fg_color="transparent")
        bottom.grid(row=3, column=0, sticky="ew", pady=(11, 0))
        bottom.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(bottom, text="Your files stay on this computer. No cloud uploads.", text_color=av["muted"], font=ctk.CTkFont(size=11)).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(bottom, text="ITServiceLK Image Converter  ·  Local Edition", text_color=av["muted"], font=ctk.CTkFont(size=10)).grid(row=0, column=1, sticky="e")

    def _nav(self, parent, mode, icon, label):
        btn = ctk.CTkButton(parent, text=f"{icon}   {label}", anchor="w", height=46, corner_radius=9,
            font=cttk_font(14), fg_color=av["accent"] if mode == "convert" else "transparent",
            hover_color=av["panel2"], text_color=av["text"], command=lambda m=mode: self.switch_mode(m))
        btn.pack(fill="x", padx=11, pady=4)
        self.nav_buttons[mode] = btn

    def switch_mode(self, mode):
        self.mode = mode
        labels = {"convert": "Convert images quickly and easily on your computer.",
                  "batch": "Select and convert multiple files in a single workflow.",
                  "compression": "Optimize image size by adjusting quality and output format.",
                  "pdf": "Combine selected images into a single PDF document."}
        for key, btn in self.nav_buttons.items():
            btn.configure(fg_color=av["accent"] if key == mode else "transparent")
        self.subtitle.configure(text=labels[mode])
        if mode == "compression": self.format_menu.set("WebP")
        elif mode == "pdf": self.format_menu.set("PDF")
        elif mode in ("convert", "batch") and self.format_menu.get() == "PDF": self.format_menu.set("JPG")
        self.status.configure(text=f"{labels[mode]}"[:45])

    def _section_label(self, parent, text):
        ctk.CTkLabel(parent, text=text, text_color=av["muted"], font=ctk.CTkFont(size=12)).pack(anchor="w", padx=14)
    def _change_theme(self, value):
        ctk.set_appearance_mode(value)
    def _quality_changed(self, value): self.quality_value.configure(text=f"{int(value)}%")

    def add_files(self):
        paths = filedialog.askopenfilenames(title="Select images or PDF files", filetypes=[
            ("Supported files", "*.jpg *.jpeg *.png *.webp *.bmp *.tif *.tiff *.pdf"), ("All files", "*.*")])
        added = 0
        for item in paths:
            path = Path(item)
            if path.suffix.lower() in SUPPORTED_EXTENSIONS and path not in self.files:
                self.files.append(path); added += 1
        self.refresh_files()
        if added: self.status.configure(text=f"Added {added} file(s) to the list")
    def clear_files(self):
        self.files.clear(); self.refresh_files(); self.status.configure(text="File list cleared")
    def remove_file(self, path):
        if path in self.files: self.files.remove(path)
        self.refresh_files()

    def refresh_files(self):
        for widget in self.file_list.winfo_children(): widget.destroy()
        self.preview_refs.clear()
        self.file_count.configure(text=f"{len(self.files)} file(s)")
        if not self.files:
            empty = ctk.CTkFrame(self.file_list, fg_color="transparent")
            empty.pack(fill="both", expand=True, pady=38)
            ctk.CTkLabel(empty, text="▧", font=ctk.CTkFont(size=40), text_color=av["muted"]).pack()
            ctk.CTkLabel(empty, text="No files selected yet", font=ctk.CTkFont(size=15, weight="bold"), text_color=av["muted"]).pack(pady=(8, 2))
            ctk.CTkLabel(empty, text="Use Browse files above to add images or PDFs", text_color=av["muted"]).pack()
            return
        total_bytes = 0
        for path in self.files:
            row = ctk.CTkFrame(self.file_list, fg_color=av["panel2"], corner_radius=9, border_width=1, border_color=av["border"])
            row.pack(fill="x", padx=3, pady=4)
            preview = ctk.CTkLabel(row, text="PDF" if path.suffix.lower() == ".pdf" else "IMG", width=72, height=58,
                               fg_color="#1D3C60", corner_radius=8, text_color=av["cyan"], font=ctk.CTkFont(size=14, weight="bold"))
            try:
                if path.suffix.lower() != ".pdf":
                    with Image.open(path) as image:
                        image.thumbnail((72, 58))
                        preview_img = ctk.CTkImage(light_image=image.copy(), dark_image=image.copy(), size=image.size)
                    preview.configure(image=preview_img, text="")
                    self.preview_refs.append(preview_img)
            except Exception: pass
            preview.pack(side="left", padx=9, pady=8)
            labels = ctk.CTkFrame(row, fg_color="transparent")
            labels.pack(side="left", fill="x", expand=True, padx=(0, 6), pady=8)
            ctk.CTkLabel(labels, text=path.name, anchor="w", text_color=av["text"], font=ctk.CTkFont(size=13, weight="bold")).pack(fill="x")
            try:
                size = path.stat().st_size; total_bytes += size
                if path.suffix.lower() == ".pdf": detail = f"PDF document  ·  {human_size(size)}"
                else:
                    w, h, fmt = image_info(path); detail = f"{fmt}  ·  {w} × {h}  ·  {human_size(size)}"
            except Exception: detail = "File details unavailable"
            ctk.CTkLabel(labels, text=detail, anchor="w", text_color=av["muted"], font=ctk.CTkFont(size=11)).pack(fill="x")
            ctk.CTkButton(row, text="×", width=30, height=30, fg_color="transparent", text_color=av["muted"],
                          hover_color=av["danger"], command=lambda p=path: self.remove_file(p)).pack(side="right", padx=8)
        self.file_count.configure(text=f"{len(self.files)} files  ·  {human_size(total_bytes)}")


    def choose_output(self):
        selected = filedialog.askdirectory(title="Choose output folder", initialdir=str(self.output_dir))
        if selected:
            self.output_dir = Path(selected); self.output_label.configure(text=str(self.output_dir))
    def start_conversion(self):
        if not self.files:
            messagebox.showinfo("No files", "Please add at least one image or PDF file."); return
        output_format = self.format_menu.get().upper()
        try:
            width = int(self.width_entry.get()) if self.width_entry.get().strip() else None
            height = int(self.height_entry.get()) if self.height_entry.get().strip() else None
            if (width is not None and width <= 0) or (height is not None and height <= 0): raise ValueError
        except ValueError:
            messagebox.showerror("Invalid dimensions", "Width and height must be positive whole numbers."); return
        files_snapshot = list(self.files); quality = int(self.quality.get())
        self.convert_button.configure(state="disabled", text="Processing files…")
        self.progress.set(0); self.status.configure(text="Preparing conversion…")
        threading.Thread(target=self._conversion_worker, args=(files_snapshot, output_format, quality, width, height), daemon=True).start()
    def _conversion_worker(self, files, output_format, quality, width, height):
        successes, errors = [], []; total = len(files)
        for index, source in enumerate(files, start=1):
            try:
                def progress(message): self.events.put(("status", message))
                if output_format == "PDF":
                    outputs = images_to_pdf(files, self.output_dir / "converted_images.pdf")
                    successes.extend(outputs); self.events.put(("progress", 1.0)); break
                else:
                    outputs = convert_file(source, self.output_dir, output_format, quality, width, height, progress=progress)
                    successes.extend(outputs)
            except Exception as exc: errors.append(f"{source.name}: {exc}")
            self.events.put(("progress", index / total))
        self.events.put(("finished", successes, errors))
    def _poll_events(self):
        try:
            while True:
                event = self.events.get_nowait()
                if event[0] == "status": self.status.configure(text=event[1][:48])
                elif event[0] == "progress": self.progress.set(event[1])
                elif event[0] == "finished":
                    successes, errors = event[1], event[2]
                    self.convert_button.configure(state="normal", text="⟳   Convert Files     ›")
                    self.status.configure(text=f"Completed · {len(successes)} output file(s)")
                    message = f"Conversion finished.\n\nCreated {len(successes)} file(s).\nSaved in:\n{self.output_dir}"
                    if errors:
                        message += "\n\nSome files could not be converted:\n" + "\n".join(errors[:8])
                        messagebox.showwarning("Conversion completed with errors", message)
                    else: messagebox.showinfo("Conversion complete", message)
        except queue.Empty: pass
        self.after(100, self._poll_events)

def cttk_font(size):
    return ctk.CTkFont(size=size, weight="bold")
