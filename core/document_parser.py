import os
import chardet
from docx import Document

class DocumentParser:
    @staticmethod
    def parse_file(file_path: str, file_type: str) -> tuple[str, list, object]:
        """
        Parses the document and returns full_text, segments, and doc_obj (for docx).
        segments is a list of tuples: (start, end, p_idx, r_idx)
        """
        if file_type == 'txt':
            return DocumentParser.parse_txt(file_path)
        elif file_type == 'docx':
            return DocumentParser.parse_docx(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")

    @staticmethod
    def parse_txt(file_path: str):
        with open(file_path, 'rb') as f:
            raw = f.read()
            det = chardet.detect(raw)
            enc = det['encoding'] or 'utf-8'
        text = raw.decode(enc)
        segments = []
        pos = 0
        for para in text.splitlines():
            start = pos
            end = start + len(para)
            segments.append((start, end, None, None))
            pos = end + 1  # For the newline
        return text, segments, None

    @staticmethod
    def parse_docx(file_path: str):
        doc = Document(file_path)
        full_text = []
        segments = []
        pos = 0
        for p_idx, para in enumerate(doc.paragraphs):
            for r_idx, run in enumerate(para.runs):
                text = run.text
                if text:
                    start = pos
                    end = start + len(text)
                    segments.append((start, end, p_idx, r_idx))
                    full_text.append(text)
                    pos = end
            full_text.append('\n')
            pos += 1
        return ''.join(full_text), segments, doc

    @staticmethod
    def save_corrected(file_path: str, file_type: str, corrected_text: str, segments: list, doc_obj: object, save_mode: str, backup_suffix: str):
        """
        Save the corrected text back to the file.
        For TXT, simply write the corrected_text.
        For DOCX, we need to map back the text to runs. Since text length might change,
        a simplified approach is to clear the paragraph runs and insert the new text, 
        but to preserve formatting, we should try to replace text in runs based on proportional lengths or just replace the whole paragraph's text in the first run.
        The design says: '保存（带格式回写）'.
        Since correcting might change length, the simplest robust way for docx:
        Reconstruct paragraph texts from corrected_text using '\n' as separator,
        then assign it to paragraphs.
        """
        out_path = file_path
        if save_mode == "backup":
            out_path = file_path + backup_suffix
            
        if file_type == 'txt':
            with open(out_path, 'w', encoding='utf-8') as f:
                f.write(corrected_text)
        elif file_type == 'docx':
            paras_text = corrected_text.split('\n')
            for p_idx, para in enumerate(doc_obj.paragraphs):
                if p_idx < len(paras_text):
                    # Clear existing runs
                    for r in para.runs:
                        r.text = ''
                    # Put all text in the first run if exists, else add a run
                    if para.runs:
                        para.runs[0].text = paras_text[p_idx]
                    else:
                        para.add_run(paras_text[p_idx])
            doc_obj.save(out_path)
