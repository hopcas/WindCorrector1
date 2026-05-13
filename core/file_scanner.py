import os
from queue import Queue

class FileScanner:
    @staticmethod
    def scan_files(root_dir: str, task_queue: Queue, extensions: list, worker_count: int):
        """
        Recursively scans directory for target files and puts them in task_queue.
        Finally puts sentinel values to stop workers.
        """
        for dirpath, _, filenames in os.walk(root_dir):
            for f in filenames:
                if f.startswith('.'):
                    continue  # Ignore hidden files
                ext = os.path.splitext(f)[1].lower()
                if ext in extensions:
                    full_path = os.path.join(dirpath, f)
                    task_queue.put((full_path, ext[1:]))  # 'txt' or 'docx'
                    
        # Sentinel: notify workers to stop
        for _ in range(worker_count):
            task_queue.put(None)
