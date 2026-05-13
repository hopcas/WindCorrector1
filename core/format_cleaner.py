import re

class FormatCleaner:
    @staticmethod
    def fix_chinese_english_spacing(text: str) -> tuple[str, list]:
        """Add space between Chinese characters and English/Numbers. Returns corrected text and list of changes."""
        corrections = []
        original_text = text
        
        # 记录中英文之间的空格修复
        def repl_ce(match):
            return f"{match.group(1)} {match.group(2)}"
            
        def repl_ec(match):
            return f"{match.group(1)} {match.group(2)}"

        # 汉字+英文/数字之间加空格
        new_text = re.sub(r'([\u4e00-\u9fff])([a-zA-Z0-9])', repl_ce, text)
        if new_text != text:
            # 简单记录这种类型的错误，为了报告美观，这里不列出所有细节，只提取典型例子
            corrections.append({
                "type": "FORMAT",
                "original": "中英文/数字之间缺少空格",
                "corrected": "已自动补充规范空格",
                "confidence": 1.0
            })
            text = new_text

        new_text = re.sub(r'([a-zA-Z0-9])([\u4e00-\u9fff])', repl_ec, text)
        if new_text != text and not any(c["original"] == "中英文/数字之间缺少空格" for c in corrections):
            corrections.append({
                "type": "FORMAT",
                "original": "中英文/数字之间缺少空格",
                "corrected": "已自动补充规范空格",
                "confidence": 1.0
            })
            text = new_text

        # 去除多余空格
        new_text = re.sub(r'([\u4e00-\u9fff]) {2,}([a-zA-Z0-9])', r'\1 \2', text)
        new_text = re.sub(r'([a-zA-Z0-9]) {2,}([\u4e00-\u9fff])', r'\1 \2', new_text)
        if new_text != text:
             corrections.append({
                "type": "FORMAT",
                "original": "中英文/数字之间存在多余连续空格",
                "corrected": "已自动压缩为单个标准空格",
                "confidence": 1.0
            })
             text = new_text
             
        return text, corrections

    @staticmethod
    def compress_blank_lines(text: str) -> tuple[str, list]:
        """Compress 3 or more blank lines into 2 blank lines."""
        corrections = []
        new_text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)
        if new_text != text:
            corrections.append({
                "type": "FORMAT",
                "original": "存在过多连续的空白行",
                "corrected": "已压缩为标准段落间距",
                "confidence": 1.0
            })
        return new_text, corrections

    @staticmethod
    def strip_line_whitespace(text: str) -> tuple[str, list]:
        """Remove trailing/leading spaces for each line."""
        corrections = []
        lines = text.splitlines()
        new_lines = [line.strip() for line in lines]
        
        has_changes = any(orig != new for orig, new in zip(lines, new_lines))
        
        result = '\n'.join(new_lines)
        if text.endswith('\n') and not result.endswith('\n'):
            result += '\n'
            
        if has_changes:
            corrections.append({
                "type": "FORMAT",
                "original": "段落首尾存在多余的空白字符",
                "corrected": "已自动清理行首行尾空白",
                "confidence": 1.0
            })
            
        return result, corrections

    @classmethod
    def clean_format(cls, text: str) -> tuple[str, list]:
        """Execute the format cleaning pipeline and collect all format corrections."""
        all_corrections = []
        
        text, corrections = cls.fix_chinese_english_spacing(text)
        all_corrections.extend(corrections)
        
        text, corrections = cls.strip_line_whitespace(text)
        all_corrections.extend(corrections)
        
        text, corrections = cls.compress_blank_lines(text)
        all_corrections.extend(corrections)
        
        return text, all_corrections
