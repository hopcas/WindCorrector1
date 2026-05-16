import json
import logging
import logging.handlers
import os
from datetime import datetime
from jinja2 import Template

class LoggerReporter:
    def __init__(self, log_file: str, report_dir: str):
        self.report_dir = report_dir
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
        os.makedirs(report_dir, exist_ok=True)
        
        # Configure logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s [%(levelname)s] %(message)s',
            handlers=[
                logging.handlers.RotatingFileHandler(
                    log_file, maxBytes=10485760, backupCount=5, encoding='utf-8'
                ),
                logging.StreamHandler()
            ]
        )
        self.results = []

    def record_result(self, file_path: str, status: str, corrections: list, process_time: float):
        record = {
            "timestamp": datetime.now().isoformat(),
            "file": file_path,
            "status": status,
            "modifications": corrections,
            "processing_time_sec": process_time
        }
        self.results.append(record)
        if status == "error":
            logging.error(f"Error processing {file_path}")
        else:
            logging.info(f"Processed {file_path} in {process_time:.2f}s with {len(corrections)} corrections.")

    def generate_html_report(self):
        """Generates an HTML report summarizing the corrections."""
        template_str = """
        <!DOCTYPE html>
        <html lang="zh-CN">
        <head>
            <meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1">
            <title>狂风文档处理器 - 智能处理报告</title>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
            <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.10.5/font/bootstrap-icons.css">
            <style>
                body { background-color: #f4f6f9; font-family: 'Segoe UI', 'Microsoft YaHei', sans-serif; }
                .report-header { background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%); color: white; padding: 40px 0; margin-bottom: 30px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
                .stat-card { background: white; border-radius: 10px; padding: 20px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); border-left: 5px solid #1e3c72; transition: transform 0.2s; }
                .stat-card:hover { transform: translateY(-5px); }
                .stat-value { font-size: 2.5rem; font-weight: bold; color: #333; }
                .stat-label { color: #6c757d; font-size: 1.1rem; font-weight: 500; }
                .file-card { background: white; border-radius: 10px; margin-bottom: 20px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); overflow: hidden; }
                .file-header { background-color: #fff; border-bottom: 1px solid #edf2f9; padding: 15px 20px; display: flex; justify-content: space-between; align-items: center; }
                .file-title { font-size: 1.2rem; font-weight: 600; color: #2c3e50; margin: 0; }
                .table { margin-bottom: 0; }
                .table th { border-top: none; background-color: #f8f9fa; color: #495057; font-weight: 600; }
                .table td { vertical-align: middle; }
                .badge-success { background-color: #d4edda; color: #155724; }
                .badge-error { background-color: #f8d7da; color: #721c24; }
                .err-text { color: #dc3545; text-decoration: line-through; font-weight: bold; background-color: #f8d7da; padding: 2px 6px; border-radius: 4px; margin-right: 8px;}
                .corr-text { color: #198754; font-weight: bold; background-color: #d1e7dd; padding: 2px 6px; border-radius: 4px; }
                .type-badge { font-size: 0.8rem; padding: 4px 8px; }
            </style>
        </head>
        <body>
            <!-- Header -->
            <div class="report-header text-center">
                <div class="container">
                    <h1 class="display-5 fw-bold mb-3"><i class="bi bi-shield-check me-3"></i>狂风文档智能处理报告</h1>
                    <p class="lead mb-0">自动检测并修复了错别字、重复内容及格式错误，为您的专业形象保驾护航。</p>
                    <p class="mt-2 text-white-50"><small>生成时间: {{ generate_time }}</small></p>
                </div>
            </div>

            <div class="container">
                <!-- Summary Stats -->
                <div class="row mb-5">
                    <div class="col-md-4 mb-3">
                        <div class="stat-card border-primary">
                            <div class="stat-label">处理文件总数</div>
                            <div class="stat-value text-primary">{{ total_files }} <small class="text-muted fs-6">份</small></div>
                        </div>
                    </div>
                    <div class="col-md-4 mb-3">
                        <div class="stat-card border-success" style="border-left-color: #198754;">
                            <div class="stat-label">自动纠正错误</div>
                            <div class="stat-value text-success">{{ total_corrections }} <small class="text-muted fs-6">处</small></div>
                        </div>
                    </div>
                    <div class="col-md-4 mb-3">
                        <div class="stat-card border-info" style="border-left-color: #0dcaf0;">
                            <div class="stat-label">综合耗时</div>
                            <div class="stat-value text-info">{{ "%.2f"|format(total_time) }} <small class="text-muted fs-6">秒</small></div>
                        </div>
                    </div>
                </div>

                <h3 class="mb-4 text-secondary"><i class="bi bi-file-earmark-text me-2"></i>详细处理记录</h3>

                {% if results %}
                    {% for r in results %}
                    <div class="file-card">
                        <div class="file-header">
                            <h4 class="file-title">
                                <i class="bi bi-file-earmark-word text-primary me-2"></i>
                                {{ r.file }}
                            </h4>
                            <div>
                                {% if r.status == 'success' %}
                                    <span class="badge badge-success px-3 py-2 fs-6"><i class="bi bi-check-circle me-1"></i> 处理成功</span>
                                {% else %}
                                    <span class="badge badge-error px-3 py-2 fs-6"><i class="bi bi-x-circle me-1"></i> 处理失败</span>
                                {% endif %}
                                <span class="text-muted ms-3 fs-6"><i class="bi bi-clock me-1"></i> {{ "%.2f"|format(r.processing_time_sec) }}s</span>
                            </div>
                        </div>
                        
                        {% if r.modifications %}
                        <div class="table-responsive">
                            <table class="table table-hover mb-0">
                                <thead>
                                    <tr>
                                        <th width="15%" class="ps-4">处理类型</th>
                                        <th width="40%">原文/操作说明</th>
                                        <th width="5%"><i class="bi bi-arrow-right text-muted"></i></th>
                                        <th width="40%">处理结果</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {% for mod in r.modifications %}
                                    <tr>
                                        <td class="ps-4">
                                            {% if mod.type == 'SPELL' %}
                                                <span class="badge bg-danger type-badge">错别字</span>
                                            {% elif mod.type == 'FORMAT' %}
                                                <span class="badge bg-warning text-dark type-badge">格式清洗</span>
                                            {% elif mod.type == 'DEDUP' %}
                                                <span class="badge bg-info text-dark type-badge">内容去重</span>
                                            {% elif mod.type == 'EXCEL' %}
                                                <span class="badge bg-success type-badge">Excel 整理</span>
                                            {% else %}
                                                <span class="badge bg-secondary type-badge">{{ mod.type }}</span>
                                            {% endif %}
                                        </td>
                                        <td>
                                            <span class="err-text">{{ mod.original }}</span>
                                        </td>
                                        <td><i class="bi bi-arrow-right-circle text-primary"></i></td>
                                        <td>
                                            <span class="corr-text">{{ mod.corrected }}</span>
                                        </td>
                                    </tr>
                                    {% endfor %}
                                </tbody>
                            </table>
                        </div>
                        {% else %}
                        <div class="p-4 text-center text-muted">
                            <i class="bi bi-shield-check fs-1 text-success opacity-50"></i>
                            <p class="mt-2 mb-0">该文档已是最新状态，未发现需要处理的内容。</p>
                        </div>
                        {% endif %}
                    </div>
                    {% endfor %}
                {% else %}
                    <div class="alert alert-info text-center py-5">
                        <i class="bi bi-info-circle fs-1"></i>
                        <p class="mt-3 lead mb-0">本次任务未扫描到任何文件或未产生有效结果。</p>
                    </div>
                {% endif %}
                
                <footer class="text-center text-muted mt-5 mb-4 border-top pt-4">
                    <p>&copy; 2026 狂风文档处理系统 - 为企业级文档质量护航</p>
                </footer>
            </div>
        </body>
        </html>
        """
        template = Template(template_str)
        
        total_files = len(self.results)
        total_corrections = sum(len(r.get("modifications", [])) for r in self.results)
        total_time = sum(r.get("processing_time_sec", 0) for r in self.results)
        
        html_content = template.render(
            generate_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            total_files=total_files,
            total_corrections=total_corrections,
            total_time=total_time,
            results=self.results
        )
        
        report_path = os.path.join(self.report_dir, f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html")
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        logging.info(f"Report generated at {report_path}")
