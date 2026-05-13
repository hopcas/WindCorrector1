# 狂风校对器 (WindCorrector)

基于 Python 多线程并行处理的高速文档校对系统。支持批量扫描 `.txt` 和 `.docx` 文件，自动完成错别字纠正、标点规范化、中英文间距调整。

## 功能特性
- 多线程高并发处理
- 支持 `.txt` 和 `.docx`
- 错别字修正、标点规范化、格式清洗
- 自定义词库（白名单）和自定义正则规则
- 生成详细的 HTML 校对报告和运行日志

## 安装依赖
确保您已安装 Python 3.9+，然后运行：
```bash
pip install -r requirements.txt
```

## 目录结构
- `wind_corrector.py`: 主程序入口
- `core/`: 核心模块代码
- `config.yaml`: 配置文件
- `custom_dict.csv`: 自定义词典（白名单）
- `custom_rules.json`: 自定义正则规则
- `test_docs/`: 待测试文档目录
- `logs/`: 日志目录
- `reports/`: HTML报告目录

## 运行方式
执行以下命令启动校对流水线：
```bash
python wind_corrector.py --config config.yaml
```

## 配置说明 (config.yaml)
可在 `config.yaml` 中配置输入目录、最大线程数、自定义字典路径、日志和报告的输出位置等。
