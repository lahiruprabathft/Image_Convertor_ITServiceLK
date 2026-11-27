from __future__ import annotations

import threading
import queue
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
from PIL import Image, ImageOps
from .converter import SUPPORTED_EXTENSIONS, convert_file, images_to_pdf
from .image_utils import image_info, human_size

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")


class ImageConverterApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("ITServiceLK Image Converter")
        self.geometry("1120x760")
        self.minsize(900, 620)
        self.files: list[Path] = []
        self.output_dir = Path.home() / "Pictures" / "ITServiceLK-Converted"
        self.events = queue.Queue()
        self.preview_image = None
        self._build_ui()
        self.after(100, self._poll_events)

    def _build_ui(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        ctk.CTkLabel(sidebar, text="ITServiceLK", font=ctk.CTkFont(size=24, weight="bold")).pack(
            anchor="w", padx=22, pady=(28, 2)
        )
        ctk.CTkLabel(sidebar, text="IMAGE CONVERTER", text_color=("gray45", "gray65"),
                     font=ctk.CTkFont(size=11, weight="bold")).pack(anchor="w", padx=23, pady=(0, 30))
        self._side_item(sidebar, "▧  Convert images", True)
        self._side_item(sidebar, "◉  Batch processing")
        self._side_item(sidebar, "⇲  Compression")
        self._side_item(sidebar, "▤  Image to PDF")
        ctk.CTkLabel(sidebar, text="LOCAL DESKTOP EDITION", text_color=("gray50", "gray60"),
                     font=ctk.CTkFont(size=10)).pack(side="bottom", anchor="w", padx=22, pady=22)

        main = ctk.CTkFrame(self, fg_color="transparent")
        main.grid(row=0, column=1, sticky="nsew", padx=26, pady=22)
        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure(2, weight=1)

        header = ctk.CTkFrame(main, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 18))
        header.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(header, text="Image Converter", font=ctk.CTkFont(size=28, weight="bold")).grid(
            row=0, column=0, sticky="w"
        )
        ctk.CTkLabel(header, text="Convert images privately on your computer.",
                     text_color=("gray45", "gray65")).grid(row=1, column=0, sticky="w", pady=(4, 0))
        self.theme_menu = ctk.CTkOptionMenu(header, values=["System", "Dark", "Light"],
                                            command=ctk.set_appearance_mode, width=110)
        self.theme_menu.set("System")
        self.theme_menu.grid(row=0, column=1, rowspan=2, padx=(10, 0))

        upload = ctk.CTkFrame(main, corner_radius=14, border_width=1, border_color=("gray75", "gray30"))
        upload.grid(row=1, column=0, sticky="ew", pady=(0, 16))
        upload.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(upload, text="＋", font=ctk.CTkFont(size=34), text_color=("gray35", "#60A5FA")).grid(
            row=0, column=0, pady=(14, 0)
        )
        ctk.CTkLabel(upload, text="Add images or PDF files", font=ctk.CTkFont(size=17, weight="bold")).grid(
            row=1, column=0, pady=(0, 3)
        )
        ctk.CTkLabel(upload, text="JPG · PNG · WebP · BMP · TIFF · PDF",
                     text_color=("gray45", "gray65")).grid(row=2, column=0)
        ctk.CTkButton(upload, text="Browse files", command=self.add_files, width=145).grid(
            row=3, column=0, pady=14
        )

        content = ctk.CTkFrame(main, fg_color="transparent")
        content.grid(row=2, column=0, sticky="nsew")
        content.grid_columnconfigure(0, weight=3)
        content.grid_columnconfigure(1, weight=2)
        content.grid_rowconfigure(0, weight=1)

        files_panel = ctk.CTkFrame(content, corner_radius=12)
        files_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        files_panel.grid_columnconfigure(0, weight=1)
        files_panel.grid_rowconfigure(1, weight=1)
        top = ctk.CTkFrame(files_panel, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", padx=16, pady=14)
        top.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(top, text="Selected files", font=ctk.CTkFont(size=16, weight="bold")).grid(
            row=0, column=0, sticky="w"
        )
        self.file_count = ctk.CTkLabel(top, text="0 files", text_color=("gray45", "gray65"))
        self.file_count.grid(row=0, column=1, padx=(8, 0))
        self.file_list = ctk.CTkScrollableFrame(files_panel, fg_color="transparent")
        self.file_list.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 8))
        actions = ctk.CTkFrame(files_panel, fg_color="transparent")
        actions.grid(row=2, column=0, sticky="ew", padx=14, pady=(0, 12))
        ctk.CTkButton(actions, text="＋ Add more", command=self.add_files, width=110,
                      fg_color=("gray80", "gray25"), text_color=("gray15", "gray90"),
                      hover_color=("gray70", "gray35")).pack(side="left")
        ctk.CTkButton(actions, text="Clear list", command=self.clear_files, width=95,
                      fg_color="transparent", border_width=1, text_color=("gray25", "gray80")).pack(
                          side="right"
                      )

        settings = ctk.CTkFrame(content, corner_radius=12)
        settings.grid(row=0, column=1, sticky="nsew")
        settings.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(settings, text="Conversion settings", font=ctk.CTkFont(size=16, weight="bold")).pack(
            anchor="w", padx=16, pady=(16, 14)
        )
        ctk.CTkLabel(settings, text="Output format", text_color=("gray45", "gray65")).pack(
            anchor="w", padx=16
        )
        self.format_menu = ctk.CTkOptionMenu(settings, values=["JPG", "PNG", "WebP", "BMP", "TIFF", "PDF"])
        self.format_menu.set("WebP")
        self.format_menu.pack(fill="x", padx=16, pady=(5, 14))

        ctk.CTkLabel(settings, text="Image quality", text_color=("gray45", "gray65")).pack(
            anchor="w", padx=16
        )
        self.quality_value = ctk.CTkLabel(settings, text="85%")
        self.quality_value.pack(anchor="e", padx=16)
        self.quality = ctk.CTkSlider(settings, from_=10, to=100, number_of_steps=90,
                                     command=self._quality_changed)
        self.quality.set(85)
        self.quality.pack(fill="x", padx=16, pady=(0, 14))

        ctk.CTkLabel(settings, text="Resize (optional)", text_color=("gray45", "gray65")).pack(
            anchor="w", padx=16
        )
        resize = ctk.CTkFrame(settings, fg_color="transparent")
        resize.pack(fill="x", padx=16, pady=(5, 14))
        self.width_entry = ctk.CTkEntry(resize, placeholder_text="Width")
        self.width_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))
        self.height_entry = ctk.CTkEntry(resize, placeholder_text="Height")
        self.height_entry.pack(side="left", fill="x", expand=True, padx=(5, 0))
        ctk.CTkLabel(settings, text="Leave both blank to keep original size.",
                     text_color=("gray45", "gray65"), font=ctk.CTkFont(size=11)).pack(anchor="w", padx=16)

        ctk.CTkLabel(settings, text="Save to", text_color=("gray45", "gray65")).pack(
            anchor="w", padx=16, pady=(17, 0)
        )
        outrow = ctk.CTkFrame(settings, fg_color="transparent")
        outrow.pack(fill="x", padx=16, pady=(5, 14))
        self.output_label = ctk.CTkLabel(outrow, text=str(self.output_dir), anchor="w",
                                         wraplength=190, justify="left")
        self.output_label.pack(side="left", fill="x", expand=True)
        ctk.CTkButton(outrow, text="Change", width=65, command=self.choose_output).pack(side="right", padx=(5, 0))

        self.progress = ctk.CTkProgressBar(settings)
        self.progress.pack(fill="x", padx=16, pady=(8, 5))
        self.progress.set(0)
        self.status = ctk.CTkLabel(settings, text="Ready", text_color=("gray45", "gray65"))
        self.status.pack(anchor="w", padx=16)

        self.convert_button = ctk.CTkButton(settings, text="Convert files", height=42,
                                            font=ctk.CTkFont(size=14, weight="bold"),
                                            command=self.start_conversion)
        self.convert_button.pack(fill="x", padx=16, pady=(16, 16))

        footer = ctk.CTkLabel(main, text="Your files stay on this computer. No cloud uploads.",
                              text_color=("gray45", "gray65"), font=ctk.CTkFont(size=11))
        footer.grid(row=3, column=0, sticky="w", pady=(12, 0))

    def _side_item(self, parent, text, active=False):
        ctk.CTkLabel(parent, text=text, anchor="w", height=38,
                     fg_color=("gray85", "#252A35") if active else "transparent",
                     corner_radius=8, padx=12).pack(fill="x", padx=12, pady=3)

    def _quality_changed(self, value):
        self.quality_value.configure(text=f"{int(value)}%")

    def add_files(self):
        paths = filedialog.askopenfilenames(
            title="Select images or PDF files",
            filetypes=[
                ("Supported files", "*.jpg *.jpeg *.png *.webp *.bmp *.tif *.tiff *.pdf"),
                ("All files", "*.*")
            ]
        )
        added = 0
        for item in paths:
            path = Path(item)
            if path.suffix.lower() in SUPPORTED_EXTENSIONS and path not in self.files:
                self.files.append(path)
                added += 1
        self.refresh_files()
        if added:
            self.status.configure(text=f"Added {added} file(s)")

    def clear_files(self):
        self.files.clear()
        self.refresh_files()
        self.status.configure(text="File list cleared")

    def remove_file(self, path):
        if path in self.files:
            self.files.remove(path)
        self.refresh_files()

    def refresh_files(self):
        for widget in self.file_list.winfo_children():
            widget.destroy()
        self.file_count.configure(text=f"{len(self.files)} file(s)")
        if not self.files:
            ctk.CTkLabel(self.file_list, text="No files selected yet.",
                         text_color=("gray50", "gray60")).pack(pady=35)
            return
        for path in self.files:
            row = ctk.CTkFrame(self.file_list, corner_radius=8)
            row.pack(fill="x", padx=3, pady=4)
            try:
                size = human_size(path.stat().st_size)
                if path.suffix.lower() == ".pdf":
                    detail = f"PDF  •  {size}"
                else:
                    w, h, fmt = image_info(path)
                    detail = f"{fmt}  •  {w} × {h}  •  {size}"
            except Exception:
                detail = "File information unavailable"
            labels = ctk.CTkFrame(row, fg_color="transparent")
            labels.pack(side="left", fill="x", expand=True, padx=10, pady=8)
            ctk.CTkLabel(labels, text=path.name, anchor="w",
                         font=ctk.CTkFont(size=12, weight="bold")).pack(fill="x")
            ctk.CTkLabel(labels, text=detail, anchor="w",
                         text_color=("gray45", "gray65"), font=ctk.CTkFont(size=10)).pack(fill="x")
            ctk.CTkButton(row, text="×", width=30, height=28, fg_color="transparent",
                          text_color=("gray30", "gray80"), hover_color=("gray80", "gray30"),
                          command=lambda p=path: self.remove_file(p)).pack(side="right", padx=8)

    def choose_output(self):
        selected = filedialog.askdirectory(title="Choose output folder",
                                           initialdir=str(self.output_dir))
        if selected:
            self.output_dir = Path(selected)
            self.output_label.configure(text=str(self.output_dir))

    def start_conversion(self):
        if not self.files:
            messagebox.showinfo("No files", "Please add at least one image or PDF file.")
            return
        output_format = self.format_menu.get().upper()
        try:
            width = int(self.width_entry.get()) if self.width_entry.get().strip() else None
            height = int(self.height_entry.get()) if self.height_entry.get().strip() else None
            if width is not None and width <= 0 or height is not None and height <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid dimensions", "Width and height must be positive whole numbers.")
            return

        files_snapshot = list(self.files)
        quality = int(self.quality.get())
        self.convert_button.configure(state="disabled", text="Converting...")
        self.progress.set(0)
        self.status.configure(text="Starting conversion...")
        threading.Thread(
            target=self._conversion_worker,
            args=(files_snapshot, output_format, quality, width, height),
            daemon=True
        ).start()

    def _conversion_worker(self, files, output_format, quality, width, height):
        successes, errors = [], []
        total = len(files)
        for index, source in enumerate(files, start=1):
            try:
                def progress(message):
                    self.events.put(("status", message))
                if output_format == "PDF":
                    # Combine the selected images/PDFs into one multi-page PDF.
                    outputs = images_to_pdf(files, self.output_dir / "converted_images.pdf")
                    # Only create the combined document once.
                    successes.extend(outputs)
                    break
                else:
                    outputs = convert_file(
                        source, self.output_dir, output_format, quality,
                        width, height, progress=progress
                    )
                    successes.extend(outputs)
            except Exception as exc:
                errors.append(f"{source.name}: {exc}")
            self.events.put(("progress", index / total))
        self.events.put(("finished", successes, errors))

    def _poll_events(self):
        try:
            while True:
                event = self.events.get_nowait()
                if event[0] == "status":
                    self.status.configure(text=event[1][:48])
                elif event[0] == "progress":
                    self.progress.set(event[1])
                elif event[0] == "finished":
                    successes, errors = event[1], event[2]
                    self.convert_button.configure(state="normal", text="Convert files")
                    self.status.configure(text=f"Finished: {len(successes)} output file(s)")
                    message = f"Conversion finished.\n\nCreated {len(successes)} file(s).\nSaved in:\n{self.output_dir}"
                    if errors:
                        message += "\n\nSome files could not be converted:\n" + "\n".join(errors[:8])
                        messagebox.showwarning("Conversion completed with errors", message)
                    else:
                        messagebox.showinfo("Conversion complete", message)
        except queue.Empty:
            pass
        self.after(100, self._poll_events)
