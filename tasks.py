from celery import Celery
from modules.sqlmap_handler import run_sqlmap
import os

# Create a Celery instance but don't configure it yet
celery_app = Celery('tasks', broker_connection_retry_on_startup=True)

@celery_app.task(bind=True)
def run_sqlmap_task(self, scan_id):
    """
    Celery task to run an sqlmap scan and update the database.
    The Flask app context is pushed by Celery automatically for tasks.
    """
    # We import here to avoid circular dependency
    from app import db, Scan

    scan = Scan.query.get(scan_id)
    if not scan:
        return {'status': 'FAILURE', 'error': 'Scan ID not found'}

    target_url = scan.target

    # Update status to RUNNING
    scan.status = 'RUNNING'
    db.session.commit()

    try:
        result_file, error = run_sqlmap(target_url)

        if error:
            scan.status = 'FAILURE'
            scan.result = error
        else:
            with open(result_file, 'r') as f:
                content = f.read()
            scan.status = 'SUCCESS'
            scan.result = content
            # Clean up the result file as it's now in the DB
            if os.path.exists(result_file):
                os.remove(result_file)

        db.session.commit()
        return {'status': scan.status}

    except Exception as e:
        scan.status = 'FAILURE'
        scan.result = str(e)
        db.session.commit()
        return {'status': 'FAILURE', 'error': str(e)}
