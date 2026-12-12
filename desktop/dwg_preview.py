import os
import time
from pathlib import Path

import win32com.client
import pymupdf


ACAD_PATH = r"C:\Program Files\Autodesk\AutoCAD 2022\acad.exe"

PDF_PLOTTER = os.path.join(
    os.environ["APPDATA"],
    "Autodesk",
    "AutoCAD 2022",
    "R24.1",
    "enu",
    "Plotters",
    "DWG To PDF.pc3"
)


def generate_dwg_preview(file_path):
    """Convert a DWG drawing into a PNG preview using AutoCAD."""

    file_path = Path(file_path).resolve()

    if not file_path.exists():
        print("DWG file not found:", file_path)
        return None

    if not os.path.exists(PDF_PLOTTER):
        print("AutoCAD PDF plotter not found.")
        return None

    try:
        acad = win32com.client.Dispatch(
            "AutoCAD.Application.24.1"
        )

        acad.Visible = True

        # Reuse the document if it is already open.
        doc = None

        for opened_doc in acad.Documents:
            if os.path.normcase(opened_doc.FullName) == os.path.normcase(str(file_path)):
                doc = opened_doc
                break

        if doc is None:
            doc = acad.Documents.Open(str(file_path))

        # Activate the correct DWG document before plotting.
        doc.Activate()
        time.sleep(3)

        acad.ActiveDocument = doc
        time.sleep(2)

        print("Requested DWG:", file_path)
        print("Active AutoCAD DWG:", acad.ActiveDocument.FullName)

        # Prepare the PDF output folder.
        preview_dir = file_path.parent / "previews"
        preview_dir.mkdir(exist_ok=True)

        pdf_path = preview_dir / f"{file_path.stem}.pdf"
        png_path = preview_dir / f"{file_path.stem}.png"

        if pdf_path.exists():
            pdf_path.unlink()

        # Configure the Model layout for PDF plotting.
        try:
            layout = doc.Layouts.Item("Model")
        except Exception:
            print("Could not access Model layout.")
            return None

        layout.ConfigName = PDF_PLOTTER
        layout.RefreshPlotDeviceInfo()

        # Select an available A4 paper size when possible.
        media_names = list(layout.GetCanonicalMediaNames())

        a4_media = next(
            (name for name in media_names if "A4" in name.upper()),
            None
        )

        if a4_media:
            layout.CanonicalMediaName = a4_media

        # Plot the complete drawing.
        layout.PlotType = 1
        layout.CenterPlot = True
        layout.UseStandardScale = True
        layout.StandardScale = 0
        layout.PlotRotation = 0

        doc.Regen(1)

        doc.SetVariable("BACKGROUNDPLOT", 0)

        success = doc.Plot.PlotToFile(
            str(pdf_path),
            PDF_PLOTTER
        )

        if not success:
            print("AutoCAD PDF plotting failed.")
            return None

        # Wait for PDF creation to finish.
        for _ in range(60):
            if pdf_path.exists() and pdf_path.stat().st_size > 0:
                break
            time.sleep(1)
        else:
            print("PDF file was not generated.")
            return None

        # Convert the first PDF page into a PNG image.
        pdf_document = pymupdf.open(str(pdf_path))
        page = pdf_document[0]

        pixmap = page.get_pixmap(
            matrix=pymupdf.Matrix(2, 2),
            alpha=False
        )

        pixmap.save(str(png_path))
        pdf_document.close()

        print("DWG preview generated:", png_path)

        return str(png_path)

    except Exception as error:
        print("DWG preview generation error:", error)
        return None