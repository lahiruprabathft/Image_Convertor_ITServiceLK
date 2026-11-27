# ITServiceLK Image Converter — UI Redesign

A redesigned local Windows desktop image converter with a dark navy/blue interface. Conversion logic remains local: files are not uploaded to cloud conversion services.


## Features
- JPG/JPEG, PNG, WebP, BMP, TIFF image input/output
- PDF pages to image files
- Combine images, TIFF frames and existing PDF pages into a multi-page PDF
- Multiple file conversion
- JPG/WebP quality control
- Optional proportional resizing
- Choose output directory
- Dark, light and system appearance modes
- File list with preview thumbnails, dimensions and sizes

## Requirements
- Windows 10 or 11
- Python 3.10+ (3.12 recommended)
- Internet connection for first setup to install packages

## Setup
1. Extract this project folder.
2. Install Python if needed (enable Python Launcher/`py` during installation).
3. Double-click `setup.bat`. It creates the virtual environment, installs packages and starts the application.
4. Later, launch using `run.bat`.

## Build EXE
On a Windows PC after setup, run `build_exe.bat`. The PyInstaller build output is created under `dist`.

## Processing
All image conversion happens on your local PC. No online API or cloud upload is used. Output defaults to `%USERPROFILE%\Pictures\ITServiceLK-Converted` and can be changed in the app.


## Notes
- The sidebar modes change presets: Batch is for selecting several files in one run; Compression presets WebP; Image to PDF selects PDF output.
- PDF input renders each page to images. PDF output combines the selected images and PDF pages.
- Quality controls apply to JPG and WebP. PNG is lossless.
- Resizing preserves aspect ratio and fits within the entered dimensions; it does not crop.
- The app uses a standard file picker; drag and drop is not implemented.
