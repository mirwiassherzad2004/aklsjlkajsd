from flask import Flask, render_template, request, redirect, url_for, jsonify
import os
from flask_sqlalchemy import SQLAlchemy
from tasks import celery_app
import tasks

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///scans.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Celery configuration
app.config['CELERY_BROKER_URL'] = 'redis://localhost:6379/0'
app.config['CELERY_RESULT_BACKEND'] = 'redis://localhost:6379/0'

# Update Celery config
celery_app.conf.update(app.config)

db = SQLAlchemy(app)

# Define the Scan model
class Scan(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.String(128), unique=True, nullable=False)
    target = db.Column(db.String(256), nullable=False)
    scan_type = db.Column(db.String(64), nullable=False)
    status = db.Column(db.String(64), nullable=False, default='PENDING')
    result = db.Column(db.Text, nullable=True)

    def __repr__(self):
        return f'<Scan {self.id} - {self.target}>'

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/scan', methods=['POST'])
def scan():
    target = request.form.get('target')
    scan_types = request.form.getlist('scan_type')

    if not target:
        return "Error: Target is required.", 400

    if 'sqli' in scan_types:
        # Create a placeholder scan record in the DB
        new_scan = Scan(target=target, scan_type='sqli', task_id='temp') # temp task_id
        db.session.add(new_scan)
        db.session.commit()

        # Dispatch the task to Celery, passing the new scan's ID
        task = tasks.run_sqlmap_task.delay(new_scan.id)

        # Update the scan record with the actual task_id
        new_scan.task_id = task.id
        db.session.commit()

        # Redirect to the results page, which will now also serve as the status page
        return redirect(url_for('view_results', scan_id=new_scan.id))

    return "Scan type not implemented yet.", 501

@app.route('/status/<int:scan_id>')
def scan_status(scan_id):
    """
    JSON endpoint for the frontend to poll for scan status from the database.
    """
    scan = Scan.query.get_or_404(scan_id)
    return jsonify({
        'status': scan.status,
        'result': scan.result,
        'target': scan.target,
        'scan_type': scan.scan_type
    })

@app.route('/results/<int:scan_id>')
def view_results(scan_id):
    """
    Shows the status and results of a scan.
    This page will poll the /status/<scan_id> endpoint.
    """
    scan = Scan.query.get_or_404(scan_id)
    return render_template('results.html', scan=scan)


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
