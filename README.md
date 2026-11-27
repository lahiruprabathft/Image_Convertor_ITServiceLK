# ITServiceLK Image Converter

A local Windows desktop image converter. Image files are processed on your computer; there are no conversion APIs or cloud uploads.

## Included features

- JPG/JPEG, PNG, WebP, BMP and TIFF input/output
- PDF pages to JPG, PNG, WebP, BMP or TIFF
- Combine selected images, TIFF frames and existing PDFs into one multi-page PDF
- Multiple-file batch conversion
- Quality setting for JPG and WebP
- Optional proportional resizing
- Choose an output folder
- Light, dark and system appearance

## Requirements

- Windows 10 or Windows 11
- Python 3.10 or newer (Python 3.12 recommended)
- Internet connection for the first setup only, to install Python packages

## Run

1. Extract the ZIP file to a folder.
2. Install Python 3.12+ from https://www.python.org/downloads/ if it is not already installed. During installation, enable **Add Python to PATH**.
3. Double-click `setup.bat`. It creates a private virtual environment, installs dependencies and launches the app.
4. For later launches, double-click `run.bat`.

After the first setup, normal use is offline. The `venv` folder contains the installed libraries.

## Output folder

By default, converted files are saved to:

`%USERPROFILE%\Pictures\ITServiceLK-Converted`

You can change this inside the app.

## Notes and limitations

- PDF input is rendered locally with PyMuPDF. Password-protected PDFs may require a password and are not currently supported by the interface.
- PDF-to-image output renders every PDF page.
- Multi-page TIFF input is exported as one output file per frame, except PDF output where each frame becomes a PDF page.
- JPG does not support transparency. Transparent pixels are placed on a white background.
- Quality controls apply to JPG and WebP. PNG uses lossless compression.
- Resizing preserves aspect ratio. Entering both width and height fits the image within that box; it does not crop.
- The application currently provides a standard file picker. Drag-and-drop is planned for a later build. The included `build_exe.bat` can package the application as a Windows executable on a Windows PC.

## Troubleshooting

If `setup.bat` says Python cannot be found, install Python and make sure the Python launcher (`py`) is available.

If package installation fails, check your internet connection and run `setup.bat` again.

## Project layout

- `main.py` - application entry point
- `app/ui.py` - desktop interface
- `app/converter.py` - image and PDF conversion logic
- `app/image_utils.py` - image information helpers
- `app/pdf_handler.py` - PDF helper exports

Contact Us : https://itservicelk.com/ 


