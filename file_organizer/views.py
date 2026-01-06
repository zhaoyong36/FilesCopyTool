from django.shortcuts import render, redirect
from django.http import JsonResponse
from .models import AppConfig, SourcePath, FileLog
from django.views.decorators.csrf import csrf_exempt
import json

def index(request):
    config = AppConfig.load()
    return render(request, 'file_organizer/index.html', {'config': config})

def settings(request):
    config = AppConfig.load()
    paths = SourcePath.objects.all()
    
    if request.method == 'POST':
        # Update config
        config.target_path = request.POST.get('target_path', config.target_path)
        config.interval_seconds = int(request.POST.get('interval_seconds', config.interval_seconds))
        config.save()
        
        # Update paths
        # This is a bit complex in a simple POST, let's assume we handle add/delete via API or separate actions
        # For now, just simple config update
        return redirect('index')
        
    return render(request, 'file_organizer/settings.html', {'config': config, 'paths': paths})

def add_path(request):
    if request.method == 'POST':
        path_val = request.POST.get('path')
        if path_val:
            SourcePath.objects.create(path=path_val)
    return redirect('settings')

def delete_path(request, path_id):
    SourcePath.objects.filter(id=path_id).delete()
    return redirect('settings')

def api_status(request):
    config = AppConfig.load()
    logs = FileLog.objects.all()[:10]
    logs_data = [{
        'filename': l.filename,
        'status': l.status,
        'time': l.created_at.strftime('%Y-%m-%d %H:%M:%S'),
        'message': l.message
    } for l in logs]
    
    return JsonResponse({
        'is_running': config.is_running,
        'status_text': config.current_status,
        'files_processed': config.files_processed,
        'total_files': config.total_files_found,
        'last_run': config.last_run_at.strftime('%Y-%m-%d %H:%M:%S') if config.last_run_at else '从未运行',
        'logs': logs_data
    })

@csrf_exempt
def api_toggle(request):
    if request.method == 'POST':
        config = AppConfig.load()
        data = json.loads(request.body)
        action = data.get('action')
        
        if action == 'start':
            config.is_running = True
        elif action == 'stop':
            config.is_running = False
            config.current_status = "已停止"
            
        config.save()
        return JsonResponse({'status': 'ok', 'is_running': config.is_running})
    return JsonResponse({'status': 'error'}, status=400)
