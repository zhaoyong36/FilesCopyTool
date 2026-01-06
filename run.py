import os
import sys
import webbrowser
import threading
import time
from waitress import serve
from django.core.wsgi import get_wsgi_application
from django.core.management import call_command

# Set up Django environment
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "FilesCopyProject.settings")

# Handle PyInstaller path issues
if getattr(sys, 'frozen', False):
    # Running as compiled exe (onedir mode)
    # exe_dir is the directory containing the .exe file
    exe_dir = os.path.dirname(sys.executable)
    
    # CRITICAL STRATEGY CHANGE:
    # Instead of relying on internal PYZ paths, we mount the external directory.
    # We will copy the 'file_organizer' folder to sit RIGHT NEXT TO the exe.
    # By adding exe_dir to sys.path[0], 'import file_organizer' will find the 
    # folder on disk, not the one inside the PYZ.
    # This allows Django to see standard file system paths for migrations/templates.
    sys.path.insert(0, exe_dir)
    
    base_dir = exe_dir
    os.chdir(exe_dir)
else:
    # Running as script
    base_dir = os.path.dirname(os.path.abspath(__file__))

# Initialize Django
application = get_wsgi_application()

def open_browser():
    time.sleep(1.5)  # Wait a bit for server to start
    webbrowser.open('http://127.0.0.1:8000')

if __name__ == '__main__':
    print("Starting Files Organizer...")
    
    # Auto migrate database
    print("Checking database...")
    try:
        call_command('migrate')
    except Exception as e:
        print(f"Database migration failed: {e}")
        # Continue anyway, maybe it works partially or it's just a warning
    
    # Start browser in a separate thread
    threading.Thread(target=open_browser).start()
    
    # Run server
    # threads=4 is good for simple usage
    print("Server running at http://127.0.0.1:8000")
    serve(application, host='127.0.0.1', port=8000, threads=4)
