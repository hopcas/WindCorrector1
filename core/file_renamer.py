import os
import re

class FileRenamer:
    """批量重命名文件"""
    
    @staticmethod
    def _safe_rename(old_path: str, new_path: str):
        """处理同名冲突的重命名"""
        if old_path == new_path:
            return
        
        base, ext = os.path.splitext(new_path)
        counter = 1
        final_path = new_path
        
        while os.path.exists(final_path):
            final_path = f"{base}({counter}){ext}"
            counter += 1
            
        os.rename(old_path, final_path)

    @staticmethod
    def add_prefix(folder_path: str, prefix: str, extensions: list = None):
        """为文件添加前缀"""
        for filename in os.listdir(folder_path):
            if extensions and not any(filename.lower().endswith(ext.lower()) for ext in extensions):
                continue
            old_path = os.path.join(folder_path, filename)
            if os.path.isfile(old_path):
                new_name = f"{prefix}{filename}"
                new_path = os.path.join(folder_path, new_name)
                FileRenamer._safe_rename(old_path, new_path)
                
    @staticmethod
    def remove_duplicate_marker(folder_path: str, marker: str = "_dedup"):
        """移除文件名中的去重标记"""
        for filename in os.listdir(folder_path):
            if marker in filename:
                old_path = os.path.join(folder_path, filename)
                new_name = filename.replace(marker, "")
                new_path = os.path.join(folder_path, new_name)
                FileRenamer._safe_rename(old_path, new_path)
