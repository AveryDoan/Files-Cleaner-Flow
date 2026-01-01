from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QFrame, QListWidget, QListWidgetItem)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont

class DashboardView(QWidget):
    scan_requested = Signal()

    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(30)

        # Header
        header = QLabel("System Health Overview")
        header.setFont(QFont("Inter", 26, QFont.Bold))
        layout.addWidget(header)

        # Stats Cards
        stats_layout = QHBoxLayout()
        self.reclaimable_card = self._create_card("Total Reclaimable", "0.0 GB", "#4CAF50")
        self.risk_card = self._create_card("High Risk Items", "0", "#F44336")
        self.last_scan_card = self._create_card("Last Scan", "Never", "#2196F3")
        stats_layout.addWidget(self.reclaimable_card)
        stats_layout.addWidget(self.risk_card)
        stats_layout.addWidget(self.last_scan_card)
        layout.addLayout(stats_layout)

        # Breakdown Area
        breakdown_layout = QHBoxLayout()
        
        # App Breakdown
        app_box = QFrame()
        app_box.setStyleSheet("background-color: #1E1E1E; border-radius: 10px; padding: 10px;")
        app_vbox = QVBoxLayout(app_box)
        app_vbox.addWidget(QLabel("By Application (Top 5)"))
        self.app_list = QListWidget()
        self.app_list.setStyleSheet("background: transparent; border: none; color: #FFFFFF;")
        app_vbox.addWidget(self.app_list)
        breakdown_layout.addWidget(app_box)

        # Category Breakdown
        cat_box = QFrame()
        cat_box.setStyleSheet("background-color: #1E1E1E; border-radius: 10px; padding: 10px;")
        cat_vbox = QVBoxLayout(cat_box)
        cat_vbox.addWidget(QLabel("By Category"))
        self.cat_list = QListWidget()
        self.cat_list.setStyleSheet("background: transparent; border: none; color: #FFFFFF;")
        cat_vbox.addWidget(self.cat_list)
        breakdown_layout.addWidget(cat_box)

        layout.addLayout(breakdown_layout)

        # Action Area
        self.scan_btn = QPushButton("Start System Analysis")
        self.scan_btn.setFixedSize(250, 55)
        self.scan_btn.setStyleSheet("""
            QPushButton {
                background-color: #007AFF;
                color: white;
                border-radius: 12px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0063CC;
            }
        """)
        self.scan_btn.clicked.connect(self.scan_requested.emit)
        layout.addWidget(self.scan_btn, alignment=Qt.AlignCenter)

    def _create_card(self, title, value, color):
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: #1E1E1E;
                border: 1px solid #333333;
                border-radius: 15px;
                padding: 15px;
            }}
        """)
        card_layout = QVBoxLayout(card)
        t_label = QLabel(title)
        t_label.setStyleSheet("color: #888888; font-size: 13px;")
        card_layout.addWidget(t_label)
        v_label = QLabel(value)
        v_label.setStyleSheet(f"color: {color}; font-size: 28px; font-weight: bold;")
        card_layout.addWidget(v_label)
        card.set_value = v_label.setText
        return card

    def update_stats(self, results):
        total_size = sum(r['metadata']['size'] for r in results)
        high_risk = sum(1 for r in results if r['classification']['risk'] == 'REVIEW')
        
        self.reclaimable_card.set_value(f"{total_size / (1024**3):.2f} GB")
        self.risk_card.set_value(str(high_risk))
        self.last_scan_card.set_value("Just Now")

        # Update App Breakdown
        self.app_list.clear()
        apps = {}
        for r in results:
            app = r['classification'].get('application_hint', 'Unknown')
            apps[app] = apps.get(app, 0) + r['metadata']['size']
        
        sorted_apps = sorted(apps.items(), key=lambda x: x[1], reverse=True)[:5]
        for app, size in sorted_apps:
            item = QListWidgetItem(f"{app}: {size / (1024*1024):.1f} MB")
            self.app_list.addItem(item)

        # Update Category Breakdown
        self.cat_list.clear()
        cats = {}
        for r in results:
            cat = r['classification']['category']
            cats[cat] = cats.get(cat, 0) + r['metadata']['size']
        
        for cat, size in cats.items():
            self.cat_list.addItem(f"{cat}: {size / (1024*1024):.1f} MB")
