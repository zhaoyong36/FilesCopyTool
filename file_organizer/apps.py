from django.apps import AppConfig
import os

class FileOrganizerConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'file_organizer'

    def ready(self):
        # Start scheduler only in the child process (reloader)
        # or if not using reloader (production/simple run)
        # Note: 'RUN_MAIN' is set to 'true' by Django's autoreloader in the child process.
        
        # When using run.py (Waitress) or PyInstaller, RUN_MAIN might not be set like dev server.
        # But we only run one process in Waitress (single worker usually or threads).
        # We need to avoid double starting if reloader is present, but here we don't use reloader.
        # Just start it.
        
        # Check if we are in main thread/process to avoid duplicates if possible?
        # Actually, standard Django runserver with --noreload or Waitress doesn't set RUN_MAIN.
        # We can just check a flag or assume it's safe if we don't use reloader.
        
        # Simple lock mechanism using a global variable won't work across processes, 
        # but will work for threads.
        
        import sys
        if getattr(sys, 'frozen', False) or 'runserver' not in sys.argv:
             # Production/Exe mode
             from . import scheduler
             scheduler.start()
        elif os.environ.get('RUN_MAIN', None) == 'true':
             # Dev mode with reloader
             from . import scheduler
             scheduler.start()
