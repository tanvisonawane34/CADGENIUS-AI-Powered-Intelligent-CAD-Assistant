import sys
import subprocess
import requests
from pathlib import Path


from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget,
    QLabel, QPushButton, QVBoxLayout,
    QHBoxLayout, QGridLayout, QFrame,
    QMessageBox, QFileDialog,
    QDialog, QScrollArea
)

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QPixmap

# Add CADGENIUS project root to Python path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from backend.autocad.autocad_connector import open_autocad
from desktop.drawing_preview import generate_dxf_preview
from desktop.dwg_preview import generate_dwg_preview
from backend.modules.design_guard.design_guard_ai import analyze_dxf, analyze_dwg


class DWGAnalysisWorker(QThread):
    result_ready = Signal(object)

    def __init__(self, file_path):
        super().__init__()
        self.file_path = file_path

    def run(self):
        try:
            result = analyze_dwg(self.file_path)
        except Exception as error:
            result = {
                "status": "error",
                "message": f"DWG analysis failed: {error}",
                "issues": []
            }

        self.result_ready.emit(result)

class CADGENIUS(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("CADGENIUS - AI Powered CAD Assistant")
        self.resize(1200, 750)

        self.setStyleSheet("""
            QMainWindow {
                background-color: #101827;
            }

            QLabel {
                color: white;
            }

            QMessageBox {
                background-color: white;
            }

            QMessageBox QLabel {
                color: #111827;
                font-size: 14px;
            }

            QPushButton {
                background-color: #243449;
                color: white;
                border: none;
                padding: 12px;
                border-radius: 6px;
                text-align: left;
                font-size: 14px;
            }

            QPushButton:hover {
                background-color: #2563eb;
            }

            QFrame#card {
                background-color: #1c2a3d;
                border-radius: 12px;
            }
        """)

        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Sidebar
        sidebar = QWidget()
        sidebar.setFixedWidth(230)
        sidebar.setStyleSheet("background-color: #0b1220;")

        side_layout = QVBoxLayout(sidebar)

        logo = QLabel("CADGENIUS")
        logo.setStyleSheet(
            "font-size: 25px; font-weight: bold; color: #38bdf8;"
        )
        side_layout.addWidget(logo)

        side_layout.addSpacing(25)

        menu_items = [
            "Home Dashboard",
            "DesignGuardAI",
            "Smart Sketch Clarification",
            "CAD SyncTalk",
            "Voice & Visual Commands",
            "AI Record Tracker"
        ]

        for item in menu_items:
            button = QPushButton(item)
            side_layout.addWidget(button)
            if item == "DesignGuardAI":
                button.clicked.connect(self.open_design_guard)

        side_layout.addStretch()

        version = QLabel("CADGENIUS v1.0")
        version.setStyleSheet("color: #94a3b8;")
        side_layout.addWidget(version)

        # Main content
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(30, 25, 30, 25)

        heading = QLabel("Welcome to CADGENIUS")
        heading.setStyleSheet(
            "font-size: 30px; font-weight: bold;"
        )
        content_layout.addWidget(heading)

        subtitle = QLabel(
            "Your AI-Powered Intelligent CAD Assistant"
        )
        subtitle.setStyleSheet(
            "font-size: 15px; color: #94a3b8;"
        )
        content_layout.addWidget(subtitle)

        # Open AutoCAD Button
        open_button = QPushButton("Open AutoCAD 2022")
        open_button.setFixedWidth(220)
        open_button.setStyleSheet("""
            QPushButton {
                background-color: #0284c7;
                color: white;
                padding: 14px;
                border-radius: 8px;
                font-size: 15px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #0369a1;
            }
        """)
        open_button.clicked.connect(self.handle_open_autocad)
        content_layout.addWidget(open_button)

        # Upload CAD Drawing Button
        upload_button = QPushButton("Upload CAD Drawing")
        upload_button.setFixedWidth(220)
        upload_button.clicked.connect(self.upload_cad_file)
        content_layout.addWidget(upload_button)

        # View Uploaded Drawings Button
        view_button = QPushButton("View Uploaded Drawings")
        view_button.setFixedWidth(220)
        view_button.clicked.connect(self.view_uploaded_files)
        content_layout.addWidget(view_button)

        content_layout.addSpacing(30)

        section_title = QLabel("Our Intelligent Modules")
        section_title.setStyleSheet(
            "font-size: 21px; font-weight: bold;"
        )
        content_layout.addWidget(section_title)

        # Module cards
        grid = QGridLayout()
        grid.setSpacing(18)

        modules = [
            ("01", "DesignGuardAI",
             "Detect drawing errors and geometry issues."),

            ("02", "Smart Sketch Clarification",
             "Identify missing dimensions and unclear sketches."),

            ("03", "CAD SyncTalk",
             "Manage drawing comments and voice notes."),

            ("04", "Voice & Visual Commands",
             "Interact with CAD using voice commands."),

            ("05", "AI Record Tracker",
             "Track drawing modifications and history.")
        ]

        for index, (number, name, description) in enumerate(modules):

            card = QFrame()
            card.setObjectName("card")

            card_layout = QVBoxLayout(card)

            number_label = QLabel(number)
            number_label.setStyleSheet(
                "font-size: 14px; color: #38bdf8;"
            )

            name_label = QLabel(name)
            name_label.setStyleSheet(
                "font-size: 17px; font-weight: bold;"
            )
            name_label.setWordWrap(True)

            description_label = QLabel(description)
            description_label.setStyleSheet(
                "font-size: 13px; color: #cbd5e1;"
            )
            description_label.setWordWrap(True)

            card_layout.addWidget(number_label)
            card_layout.addWidget(name_label)
            card_layout.addWidget(description_label)
            card_layout.addStretch()

            grid.addWidget(card, index // 2, index % 2)

        content_layout.addLayout(grid)
        content_layout.addStretch()

        footer = QLabel(
            "CADGENIUS | Intelligent CAD Assistance"
        )
        footer.setStyleSheet("color: #64748b;")
        content_layout.addWidget(footer)

        main_layout.addWidget(sidebar)
        main_layout.addWidget(content)

    # Open AutoCAD
    def handle_open_autocad(self):

        try:
            result = open_autocad()

            if result == "AutoCAD launched successfully!":
                QMessageBox.information(
                    self,
                    "Success",
                    "AutoCAD 2022 opened successfully!"
                )
            else:
                QMessageBox.warning(
                    self,
                    "AutoCAD Error",
                    result
                )

        except Exception as e:
            QMessageBox.critical(
                self,
                "Error",
                str(e)
            )

    # Upload CAD Drawing
    def upload_cad_file(self):

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select CAD Drawing",
            "",
            "CAD Files (*.dwg *.dxf)"
        )

        if not file_path:
            return

        try:
            with open(file_path, "rb") as file:

                response = requests.post(
                    "http://127.0.0.1:8000/upload",
                    files={
                        "file": (
                            Path(file_path).name,
                            file,
                            "application/octet-stream"
                        )
                    },
                    timeout=120
                )

            response.raise_for_status()
            data = response.json()

            QMessageBox.information(
                self,
                "Upload Successful",
                data["message"] +
                "\nFilename: " + data["filename"]
            )

            # Automatically open drawing gallery
            self.view_uploaded_files()

        except requests.exceptions.ConnectionError:

            QMessageBox.critical(
                self,
                "Connection Error",
                "Backend server is not running.\n"
                "Please start the FastAPI server first."
            )

        except Exception as e:

            QMessageBox.critical(
                self,
                "Upload Error",
                str(e)
            )

    # View Uploaded Drawings Gallery
    def view_uploaded_files(self):

        upload_dir = PROJECT_ROOT / "backend" / "uploads"

        if not upload_dir.exists():

            QMessageBox.warning(
                self,
                "Folder Error",
                "Uploads folder not found!"
            )
            return

        files = sorted(
            [
                file for file in upload_dir.iterdir()
                if file.is_file()
                and file.suffix.lower() in [".dwg", ".dxf"]
            ],
            key=lambda file: file.stat().st_mtime,
            reverse=True
        )

        if not files:

            QMessageBox.information(
                self,
                "Uploaded Drawings",
                "No CAD drawings uploaded yet."
            )
            return

        # Gallery window
        gallery = QDialog(self)
        gallery.setWindowTitle(
            "CADGENIUS - Uploaded Drawings"
        )
        gallery.resize(950, 650)

        gallery.setStyleSheet("""
            QDialog {
                background-color: #101827;
            }

            QLabel {
                color: white;
            }

            QFrame#drawing_card {
                background-color: #1c2a3d;
                border-radius: 10px;
            }

            QPushButton {
                background-color: #0284c7;
                color: white;
                padding: 10px;
                border-radius: 6px;
            }

            QPushButton:hover {
                background-color: #0369a1;
            }
        """)

        main_layout = QVBoxLayout(gallery)

        heading = QLabel("Uploaded Drawings")
        heading.setStyleSheet(
            "font-size: 25px; font-weight: bold; color: #38bdf8;"
        )
        main_layout.addWidget(heading)

        count_label = QLabel(
            f"Total Drawings: {len(files)}"
        )
        main_layout.addWidget(count_label)

        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)

        container = QWidget()
        gallery_layout = QVBoxLayout(container)

        for file_path in files:

            card = QFrame()
            card.setObjectName("drawing_card")

            card_layout = QHBoxLayout(card)

            # Drawing preview
            preview_label = QLabel()
            preview_label.setFixedSize(220, 150)
            preview_label.setAlignment(Qt.AlignCenter)

            preview_label.setStyleSheet(
                "background-color: #0b1220; border-radius: 6px;"
            )

            if file_path.suffix.lower() == ".dxf":

                preview_path = generate_dxf_preview(file_path)

                if preview_path and Path(preview_path).exists():

                    pixmap = QPixmap(preview_path)

                    preview_label.setPixmap(
                        pixmap.scaled(
                            210,
                            140,
                            Qt.KeepAspectRatio,
                            Qt.SmoothTransformation
                        )
                    )

                else:
                    preview_label.setText(
                        "Preview unavailable"
                    )

            else:

                preview_label.setText("Generating DWG preview...")

                preview_path = generate_dwg_preview(file_path)

                if preview_path and Path(preview_path).exists():

                    pixmap = QPixmap(preview_path)

                    preview_label.setPixmap(
                        pixmap.scaled(
                            210,
                            140,
                            Qt.KeepAspectRatio,
                            Qt.SmoothTransformation
                        )
                    )

                else:

                    preview_label.setText(
                        "DWG Preview unavailable"
                    )

            card_layout.addWidget(preview_label)

            # File information
            info_layout = QVBoxLayout()

            name_label = QLabel(file_path.name)
            name_label.setStyleSheet(
                "font-size: 17px; font-weight: bold;"
            )
            name_label.setWordWrap(True)

            type_label = QLabel(
                f"File Type: {file_path.suffix.upper()[1:]}"
            )

            status_label = QLabel(
                "Uploaded Successfully"
            )
            status_label.setStyleSheet(
                "color: #22c55e;"
            )

            info_layout.addWidget(name_label)
            info_layout.addWidget(type_label)
            info_layout.addWidget(status_label)
            info_layout.addStretch()

            card_layout.addLayout(info_layout)

            # Open in AutoCAD button
            open_button = QPushButton("Open in AutoCAD")

            open_button.clicked.connect(
                lambda checked=False, path=file_path:
                self.open_uploaded_drawing(path)
            )

            card_layout.addWidget(open_button)

            gallery_layout.addWidget(card)

        gallery_layout.addStretch()

        scroll.setWidget(container)
        main_layout.addWidget(scroll)

        gallery.exec()

    # Open selected drawing in AutoCAD
    def open_uploaded_drawing(self, file_path):

        acad_path = (
            r"C:\Program Files\Autodesk\AutoCAD 2022\acad.exe"
        )

        if not Path(acad_path).exists():

            QMessageBox.critical(
                self,
                "AutoCAD Error",
                "AutoCAD 2022 executable not found!"
            )
            return

        try:

            subprocess.Popen([
                acad_path,
                str(file_path)
            ])

        except Exception as e:

            QMessageBox.critical(
                self,
                "AutoCAD Error",
                str(e)
            )


    # DesignGuardAI module
    def open_design_guard(self):

        dialog = QDialog(self)
        dialog.setWindowTitle("DesignGuardAI - Drawing Validation")
        dialog.resize(750, 550)

        layout = QVBoxLayout(dialog)

        title = QLabel("DesignGuardAI")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #172033;")

        description = QLabel(
            "Select a DWG or DXF drawing for basic design validation."
        )
        description.setStyleSheet("color: #334155; font-size: 14px;")

        dxf_button = QPushButton("Upload DXF for Analysis")
        dwg_button = QPushButton("Upload DWG for Analysis")

        result_label = QLabel("No drawing analyzed yet.")
        result_label.setWordWrap(True)
        result_label.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        result_label.setStyleSheet(
            "color: #172033; background-color: #f1f5f9; "
            "padding: 12px; border-radius: 8px;"
        )

        report_scroll = QScrollArea()
        report_scroll.setWidgetResizable(True)
        report_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        report_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        report_scroll.setWidget(result_label)

        layout.addWidget(title)
        layout.addWidget(description)
        layout.addWidget(dxf_button)
        layout.addWidget(dwg_button)
        layout.addWidget(report_scroll, 1)

        def show_report(result):

            if result["status"] == "success":

                issues = result.get("issues", [])
                total = result.get("total_entities", 0)

                critical = []
                warnings = []
                info = []

                for issue in issues:
                    if "Invalid" in issue and "radius" in issue:
                        critical.append(issue)
                    elif "Zero-length" in issue or "no entities" in issue or "duplicate LINE" in issue:
                        warnings.append(issue)
                    else:
                        info.append(issue)

                if critical:
                    status = "CRITICAL ISSUES FOUND"
                elif warnings:
                    status = "VALIDATION WARNINGS FOUND"
                else:
                    status = "DRAWING PASSED BASIC VALIDATION"

                report = (
                    "================================\n"
                    "       DESIGNGUARD AI REPORT\n"
                    "================================\n\n"
                    f"Status: {status}\n"
                    f"Message: {result['message']}\n\n"
                    "DRAWING STATISTICS\n"
                    "--------------------------------\n"
                    f"Total entities: {total:,}\n\n"
                    "ENTITY DETAILS\n"
                    "--------------------------------\n"
                )

                for entity, count in result.get("entity_counts", {}).items():
                    report += f"{entity}: {count:,}\n"

                report += (
                    "\nISSUE SUMMARY\n"
                    "--------------------------------\n"
                    f"Critical: {len(critical)}\n"
                    f"Warnings: {len(warnings)}\n"
                    f"Information: {len(info)}\n"
                    f"Total issues: {len(issues)}\n"
                )

                for heading, items in [
                    ("CRITICAL ISSUES", critical),
                    ("WARNINGS", warnings),
                    ("INFORMATION", info)
                ]:
                    report += f"\n{heading}\n"
                    report += "--------------------------------\n"

                    if items:
                        for index, issue in enumerate(items, start=1):
                            report += f"{index}. {issue}\n"
                    else:
                        report += "None\n"

                result_label.setText(report)

            else:
                result_label.setText(
                    "ANALYSIS FAILED\n\n" + result["message"]
                )

        def select_dxf():

            file_path, _ = QFileDialog.getOpenFileName(
                dialog,
                "Select DXF Drawing",
                "",
                "DXF Files (*.dxf)"
            )

            if not file_path:
                return

            result_label.setText("Analyzing DXF drawing...")
            result = analyze_dxf(file_path)
            show_report(result)

        def select_dwg():

            file_path, _ = QFileDialog.getOpenFileName(
                dialog,
                "Select DWG Drawing",
                "",
                "DWG Files (*.dwg)"
            )

            if not file_path:
                return

            result_label.setText(
                "Analyzing DWG through AutoCAD...\nPlease wait."
            )

            dwg_button.setEnabled(False)

            dialog.dwg_worker = DWGAnalysisWorker(file_path)
            dialog.dwg_worker.result_ready.connect(show_report)
            dialog.dwg_worker.result_ready.connect(
                lambda result: dwg_button.setEnabled(True)
            )
            dialog.dwg_worker.start()
        dxf_button.clicked.connect(select_dxf)
        dwg_button.clicked.connect(select_dwg)

        dialog.exec()


if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = CADGENIUS()
    window.show()

    sys.exit(app.exec())





