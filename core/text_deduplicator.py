import re

class TextDeduplicator:
    """段落级 / 句子级去重，保留首次出现"""
    
    @staticmethod
    def deduplicate_by_paragraph(text: str) -> tuple[str, list]:
        """按段落去重（空行分隔）"""
        # 兼容不同换行符，先统一替换为 \n
        text = text.replace('\r\n', '\n')
        paragraphs = re.split(r'\n\s*\n', text)
        seen = set()
        unique_paras = []
        removed_count = 0
        
        for p in paragraphs:
            normalized = re.sub(r'\s+', '', p)  # 去空白后比较
            if normalized and normalized not in seen:
                seen.add(normalized)
                unique_paras.append(p)
            else:
                removed_count += 1
                
        result = '\n\n'.join(unique_paras)
        changes = []
        if removed_count > 0:
            changes.append({
                "type": "DEDUP",
                "original": f"重复段落数: {removed_count}",
                "corrected": "已删除重复段落",
                "count": removed_count
            })
        return result, changes

    @staticmethod
    def deduplicate_by_line(text: str) -> tuple[str, list]:
        """按行去重（适合脚本、配置、列表类文本）"""
        lines = text.splitlines()
        seen = set()
        unique_lines = []
        removed_count = 0
        
        for line in lines:
            normalized = re.sub(r'\s+', '', line)
            if normalized and normalized not in seen:
                seen.add(normalized)
                unique_lines.append(line)
            else:
                removed_count += 1
                
        result = '\n'.join(unique_lines)
        changes = [{
            "type": "DEDUP",
            "original": f"重复行数: {removed_count}",
            "corrected": "已删除重复行",
            "count": removed_count
        }] if removed_count > 0 else []
        return result, changes
