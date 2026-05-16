import pandas as pd
import os

class ExcelProcessor:
    """Excel 去重、清洗、排序"""
    
    @staticmethod
    def deduplicate_excel(file_path: str, output_path: str = None) -> tuple[str, list]:
        """
        对 Excel 所有列进行去重（整行重复）
        可选：对指定列去重
        """
        try:
            df = pd.read_excel(file_path)
            original_rows = len(df)
            
            # 去重（保留第一次出现）
            df_dedup = df.drop_duplicates(keep='first')
            removed_rows = original_rows - len(df_dedup)
            
            # 去除完全空白的行
            df_dedup = df_dedup.dropna(how='all')
            
            # 按第一列排序（可选）
            if len(df_dedup.columns) > 0:
                df_dedup = df_dedup.sort_values(by=df_dedup.columns[0])
            
            output_path = output_path or file_path
            
            # 检查文件是否被占用并处理属性（参考项目经验）
            if os.path.exists(output_path):
                # 尝试移除只读和隐藏属性
                try:
                    import ctypes
                    FILE_ATTRIBUTE_NORMAL = 0x80
                    ctypes.windll.kernel32.SetFileAttributesW(output_path, FILE_ATTRIBUTE_NORMAL)
                except Exception:
                    pass
            
            df_dedup.to_excel(output_path, index=False)
            
            changes = []
            if removed_rows > 0:
                changes.append({
                    "type": "EXCEL",
                    "original": f"重复行数: {removed_rows}",
                    "corrected": "已删除重复行并排序",
                    "count": removed_rows
                })
            return output_path, changes
        except PermissionError:
            raise PermissionError(f"无法保存文件 {file_path}，请检查是否被其他程序打开。")
        except Exception as e:
            raise Exception(f"处理 Excel 时出错: {str(e)}")
