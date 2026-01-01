import os
import shutil
from pathlib import Path
import logging
import json
from datetime import datetime

class CleaningEngine:
    def __init__(self, log_dir="logs", dry_run=True):
        self.log_dir = Path(log_dir)
        self.dry_run = dry_run
        self.log_dir.mkdir(exist_ok=True)
        self.session_log = []
        self.log_file = self.log_dir / f"clean_session_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

    def clean_item(self, item_metadata):
        """
        Delete a file or directory based on metadata.
        """
        path = Path(item_metadata['path'])
        result = {
            "timestamp": datetime.now().isoformat(),
            "path": str(path),
            "action": "DELETE",
            "dry_run": self.dry_run,
            "success": False,
            "error": None
        }

        if not path.exists():
            result["error"] = "Path does not exist"
            self.session_log.append(result)
            return result

        if self.dry_run:
            result["success"] = True
            result["action"] = "DRY_RUN_DELETE"
            self.session_log.append(result)
            return result

        try:
            if path.is_file() or path.is_symlink():
                path.unlink()
            elif path.is_dir():
                shutil.rmtree(path)
            
            result["success"] = True
        except Exception as e:
            result["error"] = str(e)
        
        self.session_log.append(result)
        return result

    def save_session_log(self):
        with open(self.log_file, 'w') as f:
            json.dump(self.session_log, f, indent=4)
        return self.log_file
