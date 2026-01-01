import os
from pathlib import Path
from datetime import datetime
import logging

EXCLUDED_PATHS = [
    "/System",
    "/private/var/db",
    "/Volumes",
    "/dev",
    "/proc",
    "/sys",
    "/Library/SystemSerialNumber"
]

class FileSystemScanner:
    def __init__(self, exclude_list=None):
        self.exclude_list = EXCLUDED_PATHS + (exclude_list or [])
        self.logger = logging.getLogger(__name__)

    def is_excluded(self, path):
        path_str = str(path)
        return any(path_str.startswith(exclude) for exclude in self.exclude_list)

    def get_recursive_size(self, path):
        """
        Calculate the total size of a directory recursively.
        """
        total_size = 0
        try:
            for dirpath, dirnames, filenames in os.walk(path):
                if self.is_excluded(dirpath):
                    continue
                for f in filenames:
                    fp = os.path.join(dirpath, f)
                    try:
                        total_size += os.path.getsize(fp)
                    except (OSError, PermissionError):
                        continue
        except (OSError, PermissionError):
            pass
        return total_size

    def scan_directory(self, root_path):
        """
        Recursively scan a directory and yield metadata for each file.
        """
        root = Path(root_path).expanduser().resolve()
        
        if not root.exists():
            self.logger.error(f"Directory does not exist: {root}")
            return

        if self.is_excluded(root):
            self.logger.info(f"Root path {root} is excluded. Skipping.")
            return

        for path in root.rglob('*'):
            try:
                # Check exclusion list
                if self.is_excluded(path):
                    continue

                if path.is_file() or path.is_symlink():
                    stat = path.stat()
                    yield {
                        "path": str(path),
                        "size": stat.st_size,
                        "atime": datetime.fromtimestamp(stat.st_atime),
                        "mtime": datetime.fromtimestamp(stat.st_mtime),
                        "is_dir": False
                    }
                elif path.is_dir():
                    stat = path.stat()
                    yield {
                        "path": str(path),
                        "size": 0,  # Directories will have size calculated on demand or in processing
                        "atime": datetime.fromtimestamp(stat.st_atime),
                        "mtime": datetime.fromtimestamp(stat.st_mtime),
                        "is_dir": True
                    }
            except PermissionError:
                continue
            except Exception as e:
                self.logger.warning(f"Error scanning {path}: {e}")

if __name__ == "__main__":
    # Quick sanity check
    scanner = FileSystemScanner()
    count = 0
    for item in scanner.scan_directory("~/Downloads"):
        count += 1
        if count > 10: break
        print(f"Found: {item['path']} ({item['size']} bytes)")
