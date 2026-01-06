from apscheduler.schedulers.background import BackgroundScheduler
from .core import run_organizer_task
import atexit

scheduler = BackgroundScheduler()

def start():
    if not scheduler.running:
        # Check every 5 seconds, but actual execution depends on DB config
        scheduler.add_job(run_organizer_task, 'interval', seconds=5, id='organizer_task', replace_existing=True)
        scheduler.start()
        
        # Shut down the scheduler when exiting the app
        atexit.register(lambda: scheduler.shutdown(wait=False))
