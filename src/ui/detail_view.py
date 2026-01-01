from PySide6.QtWidgets import (QWidget, QVBoxLayout, QTreeWidget, QTreeWidgetItem, 
                             QPushButton, QHBoxLayout, QLabel, QHeaderView)
from PySide6.QtCore import Qt, Signal
import subprocess
import os

class DetailView(QWidget):
    clean_requested = Signal(list) 

    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        header = QLabel("Analysis Results")
        header.setStyleSheet("font-size: 20px; font-weight: bold; margin-bottom: 10px;")
        layout.addWidget(header)

        self.tree = QTreeWidget()
        self.tree.setColumnCount(5)
        self.tree.setHeaderLabels(["Application / Item", "Size", "Risk", "Reason", "Last Modified"])
        self.tree.setSortingEnabled(True)
        self.tree.header().setSectionResizeMode(0, QHeaderView.Stretch)
        self.tree.setStyleSheet("""
            QTreeWidget {
                background-color: #1E1E1E;
                border: 1px solid #333333;
                color: #FFFFFF;
            }
            QHeaderView::section {
                background-color: #333333;
                color: #FFFFFF;
                padding: 8px;
                border: none;
            }
        """)
        self.tree.itemDoubleClicked.connect(self._on_item_double_clicked)
        layout.addWidget(self.tree)

        # Bottom Actions
        actions_layout = QHBoxLayout()
        self.clean_btn = QPushButton("Clean Selected Items")
        self.clean_btn.setFixedSize(200, 42)
        self.clean_btn.setStyleSheet("""
            QPushButton {
                background-color: #D32F2F;
                color: white;
                border-radius: 6px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #B71C1C;
            }
        """)
        self.clean_btn.clicked.connect(self._on_clean_clicked)
        actions_layout.addStretch()
        actions_layout.addWidget(self.clean_btn)
        layout.addLayout(actions_layout)

    def populate_results(self, results):
        self.tree.setSortingEnabled(False)
        self.tree.clear()
        
        # Grouping by Application
        app_nodes = {}

        for item in results:
            app_name = item['classification'].get('application_hint', 'Unknown / Shared')
            if app_name not in app_nodes:
                app_node = QTreeWidgetItem(self.tree, [app_name, "", "", "", ""])
                app_node.setCheckState(0, Qt.Unchecked)
                app_nodes[app_name] = app_node
            
            # Metadata
            meta = item['metadata']
            size_bytes = meta['size']
            size_str = f"{size_bytes / (1024*1024):.1f} MB" if size_bytes < 1024**3 else f"{size_bytes / (1024**3):.2f} GB"
            mtime_str = meta['mtime'].strftime("%Y-%m-%d")
            
            child_node = QTreeWidgetItem(app_nodes[app_name], [
                meta['path'].split('/')[-1] if not meta['is_dir'] else meta['path'],
                size_str,
                item['classification']['risk'],
                item['classification']['rule_name'],
                mtime_str
            ])
            child_node.setCheckState(0, Qt.Unchecked)
            child_node.setData(0, Qt.UserRole, item)
            child_node.setToolTip(0, "Double-click to open in Finder")

        self.tree.setSortingEnabled(True)
        self.tree.sortByColumn(1, Qt.DescendingOrder) # Sort by size

    def _on_clean_clicked(self):
        selected_items = []
        root = self.tree.invisibleRootItem()
        for i in range(root.childCount()):
            app_node = root.child(i)
            # If app node is checked, check all children
            for j in range(app_node.childCount()):
                item_node = app_node.child(j)
                if item_node.checkState(0) == Qt.Checked or app_node.checkState(0) == Qt.Checked:
                    data = item_node.data(0, Qt.UserRole)
                    if data: selected_items.append(data)
        
        if selected_items:
            self.clean_requested.emit(selected_items)

    def _on_item_double_clicked(self, item, column):
        data = item.data(0, Qt.UserRole)
        if data:
            path = data['metadata']['path']
            if os.path.exists(path):
                # On macOS, -R reveals the file/folder in Finder
                subprocess.run(["open", "-R", path])
