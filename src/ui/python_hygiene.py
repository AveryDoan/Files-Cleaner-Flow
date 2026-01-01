from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QFrame, QListWidget, QListWidgetItem, QTreeWidget, QTreeWidgetItem)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
import subprocess
import os

class PythonHygieneView(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(20)

        header = QLabel("Python Hygiene & Interpreter Analysis")
        header.setFont(QFont("Inter", 24, QFont.Bold))
        layout.addWidget(header)

        # Interpreters List
        layout.addWidget(QLabel("Discovered Interpreters"))
        self.interpreter_tree = QTreeWidget()
        self.interpreter_tree.setHeaderLabels(["Path", "Source", "Risk", "Version"])
        self.interpreter_tree.setStyleSheet("background-color: #1E1E1E; color: #FFFFFF;")
        self.interpreter_tree.itemDoubleClicked.connect(self._on_item_double_clicked)
        layout.addWidget(self.interpreter_tree)

        # Environments List
        layout.addWidget(QLabel("Virtual Environments"))
        self.env_tree = QTreeWidget()
        self.env_tree.setHeaderLabels(["Path", "Status", "Size"])
        self.env_tree.setStyleSheet("background-color: #1E1E1E; color: #FFFFFF;")
        self.env_tree.itemDoubleClicked.connect(self._on_item_double_clicked)
        layout.addWidget(self.env_tree)

    def update_interpreters(self, interpreters):
        self.interpreter_tree.clear()
        for interp in interpreters:
            item = QTreeWidgetItem(self.interpreter_tree, [
                interp['path'],
                interp['source'],
                interp['risk'],
                interp['version']
            ])
            item.setToolTip(0, "Double-click to open in Finder")
            if interp['risk'] == 'DANGEROUS':
                item.setForeground(2, Qt.red)

    def update_environments(self, envs):
        self.env_tree.clear()
        for env in envs:
            item = QTreeWidgetItem(self.env_tree, [
                env['path'],
                env['status'],
                "Calculating..."
            ])
            item.setToolTip(0, "Double-click to open in Finder")
            if env['status'] == 'Orphaned':
                item.setForeground(1, Qt.yellow)
            elif env['status'] == 'Active':
                item.setForeground(1, Qt.green)

    def _on_item_double_clicked(self, item, column):
        path = item.text(0)
        if os.path.exists(path):
            # On macOS, -R reveals the file/folder in Finder
            subprocess.run(["open", "-R", path])
