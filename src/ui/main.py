import sys
from pathlib import Path
from datetime import datetime
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QLabel, QStackedWidget, QListWidget,
                             QMessageBox, QProgressDialog)
from PySide6.QtCore import Qt, QSize, QThread, Signal
from PySide6.QtGui import QIcon, QFont

from src.engine.scanner import FileSystemScanner
from src.engine.rules import RulesEngine
from src.engine.python_detector import PythonDetector
from src.engine.cleaner import CleaningEngine
from src.ui.dashboard import DashboardView
from src.ui.detail_view import DetailView
from src.ui.python_hygiene import PythonHygieneView

class ScanThread(QThread):
    progress = Signal(str)
    finished = Signal(dict)

    def __init__(self, scanner, rules_engine, python_detector, search_paths):
        super().__init__()
        self.scanner = scanner
        self.rules_engine = rules_engine
        self.python_detector = python_detector
        self.search_paths = search_paths

    def run(self):
        results = []
        
        # 1. File System Scanning
        for path in self.search_paths:
            self.progress.emit(f"Scanning {path}...")
            for metadata in self.scanner.scan_directory(path):
                classification = self.rules_engine.classify(metadata)
                if classification['risk'] != 'DANGEROUS':
                    results.append({
                        "metadata": metadata,
                        "classification": classification
                    })
        
        # 2. Python Specific Detection
        self.progress.emit("Analyzing Python Environments...")
        interpreters = self.python_detector.discover_interpreters()
        
        # Add orphaned envs to results
        dev_roots = ["~", "~/Documents", "~/Desktop", "/opt"]
        envs = self.python_detector.find_environments(dev_roots)
        for env in envs:
            if env['status'] == 'Orphaned':
                p = Path(env['path'])
                stat = p.stat()
                results.append({
                    "metadata": {
                        "path": str(p),
                        "size": self.scanner.get_recursive_size(str(p)),
                        "atime": datetime.fromtimestamp(stat.st_atime),
                        "mtime": datetime.fromtimestamp(stat.st_mtime),
                        "is_dir": True
                    },
                    "classification": {
                        "category": "Development Artifacts",
                        "risk": "REVIEW",
                        "action": "CLEAN",
                        "rule_name": "Orphaned venv",
                        "application_hint": "Python"
                    }
                })
        
        self.finished.emit({
            "results": results,
            "interpreters": interpreters,
            "envs": envs
        })

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("CleanFlow - System Hygiene Analyzer")
        self.setMinimumSize(1100, 750)
        
        # Initialize Engine Components
        self.scanner = FileSystemScanner()
        self.rules_engine = RulesEngine("config/rules.yaml")
        self.python_detector = PythonDetector()
        self.cleaner = CleaningEngine()
        self.scan_thread = None
        
        # Setup basic layout
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        self.layout = QHBoxLayout(main_widget)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(0)

        # Sidebar
        self.sidebar = QWidget()
        self.sidebar.setFixedWidth(240)
        self.sidebar.setObjectName("sidebar")
        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(15, 35, 15, 35)
        
        title_label = QLabel("CleanFlow")
        title_label.setFont(QFont("Inter", 24, QFont.Bold))
        title_label.setStyleSheet("color: #007AFF; margin-bottom: 40px;")
        sidebar_layout.addWidget(title_label)

        self.nav_list = QListWidget()
        self.nav_list.addItem("Dashboard")
        self.nav_list.addItem("Scan Results")
        self.nav_list.addItem("Python Hygiene")
        self.nav_list.setObjectName("navList")
        self.nav_list.currentRowChanged.connect(self.display_page)
        sidebar_layout.addWidget(self.nav_list)
        
        sidebar_layout.addStretch()
        
        self.layout.addWidget(self.sidebar)

        # Main Content Area
        self.pages = QStackedWidget()
        self.layout.addWidget(self.pages)

        # Dashboard Page
        self.dashboard_view = DashboardView()
        self.dashboard_view.scan_requested.connect(self.start_scan)
        self.pages.addWidget(self.dashboard_view)

        # Results Page
        self.detail_view = DetailView()
        self.detail_view.clean_requested.connect(self.confirm_cleaning)
        self.pages.addWidget(self.detail_view)

        # Python Hygiene Page
        self.python_view = PythonHygieneView()
        self.pages.addWidget(self.python_view)

        self.apply_styles()
        self.nav_list.setCurrentRow(0)

    def display_page(self, index):
        self.pages.setCurrentIndex(index)

    def start_scan(self):
        # Paths to scan
        search_paths = [
            "~/Library/Caches",
            "~/Library/Logs",
            "~/Library/Developer/Xcode/DerivedData",
            "~/Library/Application Support"
        ]
        
        self.progress = QProgressDialog("Analyzing system...", "Cancel", 0, 0, self)
        self.progress.setWindowModality(Qt.WindowModal)
        self.progress.setMinimumDuration(0)
        self.progress.show()

        self.scan_thread = ScanThread(self.scanner, self.rules_engine, self.python_detector, search_paths)
        self.scan_thread.progress.connect(self.progress.setLabelText)
        self.scan_thread.finished.connect(self._on_scan_finished)
        self.scan_thread.start()

    def closeEvent(self, event):
        if self.scan_thread and self.scan_thread.isRunning():
            self.scan_thread.terminate()
            self.scan_thread.wait()
        event.accept()

    def _on_scan_finished(self, data):
        self.progress.close()
        results = data['results']
        
        self.detail_view.populate_results(results)
        self.dashboard_view.update_stats(results)
        
        self.python_view.update_interpreters(data['interpreters'])
        self.python_view.update_environments(data['envs'])
        
        self.nav_list.setCurrentRow(1) 
        QMessageBox.information(self, "Analysis Complete", f"Found {len(results)} reviewable items across your applications.")

    def confirm_cleaning(self, items_to_clean):
        total_size = sum(i['metadata']['size'] for i in items_to_clean)
        msg = f"Reclaimable: {total_size / (1024*1024):.1f} MB from {len(items_to_clean)} items.\n\nProceed with conservative cleaning (Dry-run by default unless safety confirmed)?"
        
        reply = QMessageBox.warning(self, "Confirm Clean", msg, QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            self.cleaner.dry_run = True # SAFETY FIRST
            for item in items_to_clean:
                self.cleaner.clean_item(item['metadata'])
            
            self.cleaner.save_session_log()
            QMessageBox.information(self, "Cleaning Complete", "Applied cleanup rules. Refer to logs for details.")
            self.start_scan()

    def apply_styles(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: #121212;
            }
            #sidebar {
                background-color: #1E1E1E;
                border-right: 1px solid #333333;
            }
            #navList {
                background: transparent;
                border: none;
                color: #BBBBBB;
                font-size: 15px;
                outline: none;
            }
            #navList::item {
                padding: 12px;
                border-radius: 8px;
                margin-bottom: 5px;
            }
            #navList::item:selected {
                background-color: #2D2D2D;
                color: #007AFF;
                font-weight: bold;
            }
            QLabel {
                color: #FFFFFF;
                font-family: 'Inter', sans-serif;
            }
        """)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
