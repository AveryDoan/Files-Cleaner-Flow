from pathlib import Path
import os
import sys
import subprocess
from datetime import datetime

class PythonDetector:
    def __init__(self):
        self.interpreters = []

    def discover_interpreters(self):
        """
        Discovery of Python interpreters on the system.
        """
        found = set()
        
        # 1. which -a
        try:
            output = subprocess.check_output(["which", "-a", "python3"], text=True)
            for line in output.splitlines():
                found.add(Path(line.strip()).resolve())
        except subprocess.CalledProcessError:
            pass

        # 2. Known paths
        common_paths = [
            "/usr/bin/python3",
            "/opt/homebrew/bin/python3",
            "/usr/local/bin/python3",
            "~/anaconda3/bin/python",
            "~/miniconda3/bin/python"
        ]
        for p in common_paths:
            path = Path(p).expanduser().resolve()
            if path.exists():
                found.add(path)

        self.interpreters = []
        for p in found:
            self.interpreters.append(self.classify_interpreter(p))
        
        return self.interpreters

    def classify_interpreter(self, path):
        path_str = str(path)
        source = "Unknown"
        risk = "REVIEW"

        if path_str.startswith("/usr/bin"):
            source = "SYSTEM"
            risk = "DANGEROUS"
        elif "homebrew" in path_str or path_str.startswith("/opt/homebrew"):
            source = "GLOBAL (Brew)"
            risk = "DANGEROUS"
        elif "conda" in path_str or "anaconda" in path_str:
            source = "GLOBAL (Conda)"
            risk = "DANGEROUS"
        elif ".venv" in path_str or "venv" in path_str or "/env/" in path_str:
            source = "ENV_LOCAL"
            risk = "SAFE" # Safe to delete if the venv is orphaned

        return {
            "path": path_str,
            "source": source,
            "risk": risk,
            "version": self._get_version(path_str)
        }

    def _get_version(self, path):
        try:
            output = subprocess.check_output([path, "--version"], stderr=subprocess.STDOUT, text=True)
            return output.strip()
        except:
            return "Unknown"

    def analyze_venv(self, env_path):
        """
        Detailed analysis of a virtual environment.
        """
        path = Path(env_path)
        if not path.is_dir():
            return None

        # Check for pyvenv.cfg (standard venv)
        cfg = path / "pyvenv.cfg"
        has_cfg = cfg.exists()
        
        # Interpreter check
        bin_path = path / "bin" / "python"
        if not bin_path.exists():
            bin_path = path / "Scripts" / "python.exe"
        
        if not bin_path.exists() and not has_cfg:
            return None

        # Status Logic
        # 1. Active: Is it the current running one?
        if str(path) in sys.executable:
            return "Active"

        # 2. Dormant: Check for project indicators in parent
        indicators = ["pyproject.toml", "requirements.txt", "setup.py", ".git"]
        has_project = any((path.parent / i).exists() for i in indicators)
        
        # Check mtime of bin/python as a fallback for atime
        mtime = datetime.fromtimestamp(path.stat().st_mtime)
        days_since_mod = (datetime.now() - mtime).days

        if has_project and days_since_mod < 90:
            return "Dormant"
        
        # 3. Orphaned: No project or very old
        return "Orphaned"

    def find_environments(self, search_roots):
        results = []
        for root in search_roots:
            p = Path(root).expanduser()
            if not p.exists(): continue
            
            try:
                for item in p.rglob('*'):
                    if item.is_dir() and item.name in ['venv', '.venv', 'env']:
                        status = self.analyze_venv(item)
                        if status:
                            results.append({
                                "path": str(item),
                                "type": "venv",
                                "status": status
                            })
                    if len(results) > 200: break
            except PermissionError:
                continue
        return results
