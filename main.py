import argparse
import yaml
import sys
import logging
from core.custom_resources import CustomResources
from core.logger_reporter import LoggerReporter
from core.scheduler import Scheduler

def main():
    parser = argparse.ArgumentParser(description="狂风文档处理器 (Wind DocProcessor)")
    parser.add_argument('--config', type=str, default='config.yaml', help='Path to config file')
    args = parser.parse_args()

    # Load config
    try:
        with open(args.config, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
    except Exception as e:
        print(f"Error loading config {args.config}: {e}")
        sys.exit(1)

    # Initialize resources
    resources = CustomResources()
    if 'custom' in config:
        dict_path = config['custom'].get('dict_path')
        if dict_path:
            resources.load_custom_dict(dict_path)
            
        rules_path = config['custom'].get('rules_path')
        if rules_path:
            resources.load_custom_rules(rules_path)

    # Initialize logger/reporter
    log_file = config.get('logging', {}).get('file', './logs/corrector.log')
    report_dir = config.get('report', {}).get('output_path', './reports/')
    reporter = LoggerReporter(log_file, report_dir)

    # Set logging level
    log_level_str = config.get('logging', {}).get('level', 'INFO').upper()
    logging.getLogger().setLevel(getattr(logging, log_level_str, logging.INFO))

    # Run scheduler
    scheduler = Scheduler(config, resources, reporter)
    scheduler.run_pipeline()

if __name__ == "__main__":
    main()
