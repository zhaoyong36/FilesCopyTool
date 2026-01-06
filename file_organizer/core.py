import os
import shutil
import re
import time
from django.utils import timezone
from .models import AppConfig, SourcePath, FileLog

def run_organizer_task():
    """
    Core logic to organize files.
    This function should be called by the scheduler.
    """
    config = AppConfig.load()
    if not config.is_running:
        return

    # Check interval
    if config.last_run_at:
        elapsed = (timezone.now() - config.last_run_at).total_seconds()
        if elapsed < config.interval_seconds:
            return

    config.last_run_at = timezone.now()
    config.current_status = "正在扫描..."
    config.save()

    source_paths = SourcePath.objects.filter(is_active=True)
    target_root = config.target_path

    if not os.path.exists(target_root):
        try:
            os.makedirs(target_root)
        except Exception as e:
            config.current_status = f"错误: 无法创建目标目录 {e}"
            config.save()
            return

    # Regex to find content inside 【】
    pattern = re.compile(r'【(.*?)】')

    files_to_process = []
    
    # First pass: count files to process (for progress bar)
    # This might be slow for huge directories, but good for progress UI.
    # Alternatively, just process as we go and update "processed count".
    # Let's do process as we go but maybe count first if possible? 
    # Let's just reset counters and increment.
    
    config.files_processed = 0
    config.total_files_found = 0 
    config.save()

    # Collect all files first to get a total count (optional, but better for progress)
    # For performance on large systems, maybe skip pre-counting or do it smartly.
    # I'll just increment total_files_found as I find them in a generator, 
    # but to show a progress bar "X/Y" we need Y. 
    # Let's just show "Processed X files" without a total Y if scanning is too slow.
    # But user asked for progress. I will try to count quickly first or just estimate.
    # Actually, simpler approach: Update status to "Scanning..." then "Processing..."
    
    # Let's just iterate and process.
    
    processed_count = 0
    
    for sp in source_paths:
        if not os.path.exists(sp.path):
            continue
            
        for root, dirs, files in os.walk(sp.path):
            for file in files:
                # Check if file matches pattern
                match = pattern.search(file)
                if match:
                    content = match.group(1)
                    if content: # Ensure not empty
                        full_source_path = os.path.join(root, file)
                        files_to_process.append((full_source_path, content, file))
    
    config.total_files_found = len(files_to_process)
    config.current_status = f"发现 {config.total_files_found} 个文件待处理"
    config.save()
    
    for source_file, folder_name, filename in files_to_process:
        # Check if we should stop (user might have stopped it)
        # We need to re-fetch config to check is_running flag if we want to support interrupt
        # But for simplicity, let's run the batch.
        
        target_dir = os.path.join(target_root, folder_name)
        if not os.path.exists(target_dir):
            os.makedirs(target_dir, exist_ok=True)
            
        target_file = os.path.join(target_dir, filename)
        
        try:
            # Copy file
            shutil.copy2(source_file, target_file)
            
            # Log success
            FileLog.objects.create(
                filename=filename,
                source_path=source_file,
                dest_path=target_file,
                status="Success",
                message="复制成功"
            )
        except Exception as e:
            # Log error
            FileLog.objects.create(
                filename=filename,
                source_path=source_file,
                dest_path=target_file,
                status="Error",
                message=str(e)
            )
            
        processed_count += 1
        
        # Update progress every 5 files or so to avoid too many DB writes
        if processed_count % 5 == 0 or processed_count == config.total_files_found:
            config.files_processed = processed_count
            config.current_status = f"正在处理: {processed_count}/{config.total_files_found}"
            config.save()
            
    config.current_status = "归纳完成"
    config.save()
