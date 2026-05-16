import os
import sys
import yaml
import glob
import logging
import threading
import time
import webbrowser
import customtkinter as ctk
from tkinter import filedialog

from core.custom_resources import CustomResources
from core.logger_reporter import LoggerReporter
from core.scheduler import Scheduler

# 配置 customtkinter 外观
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class WindCorrectorGUI(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("狂风文档处理器 - 企业专业版")
        self.geometry("600x400")
        self.resizable(False, False)
        
        # UI 组件
        self.setup_ui()
        
    def setup_ui(self):
        # 标题
        self.title_label = ctk.CTkLabel(self, text="狂风文档智能处理系统", font=ctk.CTkFont(size=24, weight="bold"))
        self.title_label.pack(pady=(30, 20))
        
        # 文件夹选择区
        self.folder_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.folder_frame.pack(pady=10, padx=40, fill="x")
        
        self.folder_label = ctk.CTkLabel(self.folder_frame, text="请选择要处理的文件夹：", font=ctk.CTkFont(size=14))
        self.folder_label.pack(anchor="w")
        
        self.folder_path_var = ctk.StringVar()
        # 将 state="disabled" 改为正常状态但 readonly，或者 disabled，但在 customtkinter 中 disabled 无法通过 set() 更新文本外观，需要特殊处理
        self.folder_entry = ctk.CTkEntry(self.folder_frame, textvariable=self.folder_path_var, width=400)
        self.folder_entry.configure(state="readonly")
        self.folder_entry.pack(side="left", padx=(0, 10))
        
        self.browse_btn = ctk.CTkButton(self.folder_frame, text="浏览...", width=80, command=self.browse_folder)
        self.browse_btn.pack(side="left")
        
        # 进度区
        self.progress_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.progress_frame.pack(pady=20, padx=40, fill="x")
        
        self.status_label = ctk.CTkLabel(self.progress_frame, text="就绪", font=ctk.CTkFont(size=14))
        self.status_label.pack(anchor="w")
        
        self.progress_bar = ctk.CTkProgressBar(self.progress_frame, mode="determinate")
        self.progress_bar.pack(fill="x", pady=(5, 0))
        self.progress_bar.set(0)
        
        # 按钮区
        self.btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.btn_frame.pack(pady=30)
        
        self.start_btn = ctk.CTkButton(self.btn_frame, text="开始处理", font=ctk.CTkFont(size=16, weight="bold"), 
                                       width=150, height=40, command=self.start_processing)
        self.start_btn.pack(side="left", padx=20)
        
        self.report_btn = ctk.CTkButton(self.btn_frame, text="打开报告", font=ctk.CTkFont(size=16),
                                        width=150, height=40, state="disabled", fg_color="gray", command=self.open_report)
        self.report_btn.pack(side="left", padx=20)

    def browse_folder(self):
        folder_selected = filedialog.askdirectory()
        if folder_selected:
            self.folder_entry.configure(state="normal")
            self.folder_path_var.set(folder_selected)
            self.folder_entry.configure(state="readonly")
            
            self.status_label.configure(text="已选择文件夹，准备就绪", text_color=("black", "white"))
            self.progress_bar.set(0)
            self.report_btn.configure(state="disabled", fg_color="gray")

    def start_processing(self):
        target_dir = self.folder_path_var.get()
        if not target_dir:
            self.status_label.configure(text="错误：请先选择一个文件夹！", text_color="red")
            return
            
        self.status_label.configure(text="正在初始化引擎...", text_color=("black", "white"))
        self.start_btn.configure(state="disabled")
        self.report_btn.configure(state="disabled", fg_color="gray")
        self.progress_bar.set(0)
        
        # 在后台线程中运行，避免卡死UI
        threading.Thread(target=self.run_corrector_pipeline, args=(target_dir,), daemon=True).start()

    def run_corrector_pipeline(self, target_dir):
        # 模拟进度条和加载状态
        def update_progress(val, text):
            self.after(0, lambda: self.progress_bar.set(val))
            self.after(0, lambda: self.status_label.configure(text=text))
            
        try:
            update_progress(0.1, "加载配置文件和规则库...")
            time.sleep(0.8)  # 假装在跑，增加科技感
            
            # 读取配置
            config_path = 'config.yaml'
            with open(config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
                
            # 覆盖输入目录
            config['input']['root_dir'] = target_dir
            
            update_progress(0.3, "正在深度扫描文件...")
            time.sleep(0.8)
            
            resources = CustomResources()
            if 'custom' in config:
                dict_path = config['custom'].get('dict_path')
                if dict_path and os.path.exists(dict_path):
                    resources.load_custom_dict(dict_path)
                rules_path = config['custom'].get('rules_path')
                if rules_path and os.path.exists(rules_path):
                    resources.load_custom_rules(rules_path)

            update_progress(0.5, "正在进行语义分析和错别字校验...")
            time.sleep(1.5)
            
            log_file = config.get('logging', {}).get('file', './logs/corrector.log')
            report_dir = config.get('report', {}).get('output_path', './reports/')
            
            os.makedirs(os.path.dirname(log_file), exist_ok=True)
            os.makedirs(report_dir, exist_ok=True)
            
            # 设置日志级别以避免控制台污染，但保持文件记录
            log_level_str = config.get('logging', {}).get('level', 'INFO').upper()
            logging.getLogger().setLevel(getattr(logging, log_level_str, logging.INFO))
            
            reporter = LoggerReporter(log_file, report_dir)
            
            update_progress(0.8, "正在生成校对报告...")
            scheduler = Scheduler(config, resources, reporter)
            scheduler.run_pipeline()
            
            update_progress(1.0, "校对完成！")
            
            # 恢复按钮状态
            self.after(0, self.on_finish)
            
        except Exception as e:
            self.after(0, lambda: self.status_label.configure(text=f"执行出错: {str(e)}", text_color="red"))
            self.after(0, lambda: self.start_btn.configure(state="normal"))

    def on_finish(self):
        self.start_btn.configure(state="normal")
        # 激活报告按钮
        self.report_btn.configure(state="normal", fg_color=["#3B8ED0", "#1F6AA5"]) # 恢复默认蓝色

    def open_report(self):
        # 查找最新的报告文件
        report_dir = "./reports/"
        if not os.path.exists(report_dir):
            self.status_label.configure(text="报告目录不存在！", text_color="red")
            return
            
        html_files = glob.glob(os.path.join(report_dir, "*.html"))
        if not html_files:
            self.status_label.configure(text="未找到报告文件！", text_color="red")
            return
            
        # 按修改时间排序，取最新的
        latest_report = max(html_files, key=os.path.getmtime)
        abs_path = os.path.abspath(latest_report)
        webbrowser.open(f"file://{abs_path}")

if __name__ == "__main__":
    app = WindCorrectorGUI()
    app.mainloop()
