import time
import logging
from concurrent.futures import ThreadPoolExecutor
from queue import Queue

from .file_scanner import FileScanner
from .document_parser import DocumentParser
from .spell_checker import SpellChecker
from .format_cleaner import FormatCleaner

class Scheduler:
    def __init__(self, config, resources, reporter):
        self.config = config
        self.resources = resources
        self.reporter = reporter
        self.mode = config.get('mode', 'correct')  # correct / dedup / excel / all
        self.spell_checker = SpellChecker(resources)

    def worker(self, task_queue, result_queue):
        while True:
            item = task_queue.get()
            if item is None:
                task_queue.task_done()
                break
            
            file_path, file_type = item
            start_time = time.time()
            try:
                corrections = []
                if self.mode == 'excel' and file_type in ['xlsx', 'xls']:
                    from .excel_processor import ExcelProcessor
                    output_path, corrections = ExcelProcessor.deduplicate_excel(file_path)
                else:
                    # 解析 TXT/DOCX
                    text, segments, doc_obj = DocumentParser.parse_file(file_path, file_type)
                    
                    if self.mode == 'correct':
                        # 纠错与清洗
                        corrected_text, corrections = self.spell_checker.correct_text(text)
                        
                        # FormatCleaner 现在返回格式清理的详细差异，以便报告显示
                        corrected_text, format_corrections = FormatCleaner.clean_format(corrected_text)
                        if format_corrections:
                            corrections.extend(format_corrections)
                    
                    elif self.mode == 'dedup':
                        from .text_deduplicator import TextDeduplicator
                        # 默认按段落去重
                        corrected_text, corrections = TextDeduplicator.deduplicate_by_paragraph(text)
                    
                    elif self.mode == 'all':
                        # 先纠错，再格式清洗，最后去重
                        corrected_text, corrections = self.spell_checker.correct_text(text)
                        corrected_text, format_corrections = FormatCleaner.clean_format(corrected_text)
                        if format_corrections:
                            corrections.extend(format_corrections)
                        
                        from .text_deduplicator import TextDeduplicator
                        corrected_text, dedup_corrections = TextDeduplicator.deduplicate_by_paragraph(corrected_text)
                        if dedup_corrections:
                            corrections.extend(dedup_corrections)
                    
                    # 保存（带格式回写）
                    save_mode = self.config['output'].get('save_mode', 'overwrite')
                    backup_suffix = self.config['output'].get('backup_suffix', '_bak')
                    DocumentParser.save_corrected(file_path, file_type, corrected_text, segments, doc_obj, save_mode, backup_suffix)
                
                process_time = time.time() - start_time
                result_queue.put((file_path, "success", corrections, process_time))
            except Exception as e:
                process_time = time.time() - start_time
                logging.error(f"Failed on {file_path}: {e}")
                result_queue.put((file_path, "error", [], process_time))
            finally:
                task_queue.task_done()

    def run_pipeline(self):
        workers = self.config['performance']['max_workers']
        root_dir = self.config['input']['root_dir']
        extensions = list(self.config['input']['extensions'])
        
        # 根据模式动态调整扩展名
        if self.mode in ['excel', 'all']:
            if '.xlsx' not in extensions: extensions.append('.xlsx')
            if '.xls' not in extensions: extensions.append('.xls')
        
        task_q = Queue(maxsize=self.config['performance']['queue_size'])
        result_q = Queue()
        
        logging.info(f"Starting pipeline with {workers} workers on {root_dir} (Mode: {self.mode})")
        
        start_time = time.time()
        
        with ThreadPoolExecutor(max_workers=workers) as executor:
            # Submit workers
            futures = [executor.submit(self.worker, task_q, result_q) for _ in range(workers)]
            
            # Start producer in main thread
            FileScanner.scan_files(root_dir, task_q, extensions, workers)
            
            # Wait for task completion
            task_q.join()
            
            for f in futures:
                f.result()  # raise any exceptions caught in worker (though we caught them)
                
        # Collect results
        while not result_q.empty():
            file_path, status, corrections, p_time = result_q.get()
            self.reporter.record_result(file_path, status, corrections, p_time)
            
        # 批量改名处理（如果配置中有改名需求）
        rename_config = self.config.get('rename', {})
        if rename_config:
            from .file_renamer import FileRenamer
            if rename_config.get('add_prefix'):
                prefix = rename_config.get('prefix', 'processed_')
                FileRenamer.add_prefix(root_dir, prefix, extensions)
            if rename_config.get('remove_marker'):
                marker = rename_config.get('marker', '_dedup')
                FileRenamer.remove_duplicate_marker(root_dir, marker)

        total_time = time.time() - start_time
        logging.info(f"Pipeline finished in {total_time:.2f}s")
        
        # Generate report
        self.reporter.generate_html_report()
