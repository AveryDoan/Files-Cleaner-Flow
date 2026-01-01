# CleanFlow: System Hygiene Analyzer & Conservative Cleaner

CleanFlow is a conservative, safety-first desktop utility for macOS designed to analyze, classify, and optionally clean non-critical system data. It prioritizes transparency and user control over aggressive automation.

## 🚀 Key Features

### 1. Application-Level Classification
Users think in apps, not paths. CleanFlow maps files to their owning applications (e.g., Xcode, Spotify, Chrome) to make system health actionable.

### 2. Advanced Python Hygiene
Specifically designed for developers, CleanFlow discovers and classifies Python interpreters and virtual environments:
- **System Python**: Safely ignored and marked Dangerous to touch.
- **Global Interpreters**: (Homebrew/Conda) Analysis only.
- **Virtual Environments**: Identifies **Active**, **Dormant**, and **Orphaned** environments.

### 3. Interactive UI & "Open in Finder"
- **Dashboard**: High-level summary of reclaimable space by Application and Category.
- **Detail View**: Sortable tree view with Application -> Item hierarchy.
- **Reveal in Finder**: Double-click any path to instantly open the containing folder in Finder.

### 4. Safety & Transparency
- **Hard Exclusions**: Paths like `/System`, `/private`, and `/Volumes` are hard-coded to be skipped.
- **Rule Precedence**: Priority-based rule engine ensures specific exclusions always trump generic rules.
- **Dry-Run by Default**: Actions are logged but not executed until explicitly confirmed and safety verified.
- **Immutable Logs**: Every session produces a detailed JSON log for auditing.

## 📸 Screenshots
*(Add screenshots here)*

## 🛠 Tech Stack
- **Language**: Python 3.x
- **UI Framework**: PySide6 (Qt for Python)
- **Data Handling**: YAML for rules, JSON for session logging
- **Platform**: macOS (Apple Silicon & Intel)

## 🏁 Getting Started

### Prerequisites
- macOS
- Python 3.8+

### Installation
1. Clone the repository:
   ```bash
   git clone https://github.com/AveryDoan/Files-Cleaner-Flow.git
   cd Files-Cleaner-Flow
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Running the App
Run the application from the root directory using the module flag:
```bash
python3 -m src.ui.main
```

## 🛡 Security & Privacy
- **Local-Only**: No telemetry, no cloud dependencies, no file uploads.
- **Read-Only Scanner**: The scanner never modifies files during the analysis phase.
- **Permissions**: Elevation is only requested when strictly necessary for specific cleaning tasks.

## 📜 License
MIT License. See `LICENSE` for details.

---
*Built for the Adventure Project - CDU Semester 2*
