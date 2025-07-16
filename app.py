from flask import Flask, request, jsonify, render_template, flash, redirect, url_for
from werkzeug.utils import secure_filename
import os
import logging
from datetime import datetime
import json
import base64
import mimetypes

from services.gemini_service import GeminiService
from services.cms_manager import CMSManager
from services.meeting_processor import MeetingProcessor
from config import Config

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize services
gemini_service = GeminiService()
cms_manager = CMSManager(Config.get_config_dict())
meeting_processor = MeetingProcessor(gemini_service, cms_manager)

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')

@app.route('/upload', methods=['GET', 'POST'])
def upload_meeting():
    """Upload and process meeting recording"""
    if request.method == 'GET':
        return render_template('upload.html')
    
    try:
        # Check if file was uploaded
        if 'meeting_file' not in request.files:
            flash('No file uploaded')
            return redirect(request.url)
        
        file = request.files['meeting_file']
        if file.filename == '':
            flash('No file selected')
            return redirect(request.url)
        
        # Get form data
        project_id = request.form.get('project_id')
        meeting_title = request.form.get('meeting_title', 'Meeting Recording')
        meeting_date = request.form.get('meeting_date')
        participants = request.form.get('participants', '')
        
        # Validate required fields
        if not project_id:
            flash('Project ID is required')
            return redirect(request.url)
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{timestamp}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Process meeting
        result = meeting_processor.process_meeting(
            filepath=filepath,
            project_id=project_id,
            meeting_title=meeting_title,
            meeting_date=meeting_date,
            participants=participants
        )
        
        if result['success']:
            flash('Meeting processed successfully!')
            return redirect(url_for('meeting_result', result_id=result['result_id']))
        else:
            flash(f'Error processing meeting: {result["error"]}')
            return redirect(request.url)
            
    except Exception as e:
        logger.error(f"Error in upload_meeting: {str(e)}")
        flash('An error occurred while processing the meeting')
        return redirect(request.url)

@app.route('/meeting/<result_id>')
def meeting_result(result_id):
    """Display meeting processing results"""
    try:
        result = meeting_processor.get_result(result_id)
        if not result:
            flash('Meeting result not found')
            return redirect(url_for('index'))
        
        return render_template('meeting_result.html', result=result)
    except Exception as e:
        logger.error(f"Error in meeting_result: {str(e)}")
        flash('Error retrieving meeting result')
        return redirect(url_for('index'))

@app.route('/projects')
def list_projects():
    """List available CMS projects"""
    try:
        projects = cms_manager.get_projects()
        return render_template('projects.html', projects=projects)
    except Exception as e:
        logger.error(f"Error in list_projects: {str(e)}")
        flash('Error retrieving projects')
        return redirect(url_for('index'))

@app.route('/project/<project_id>')
def project_detail(project_id):
    """Show project details and recent meetings"""
    try:
        project = cms_manager.get_project(project_id)
        meetings = meeting_processor.get_project_meetings(project_id)
        return render_template('project_detail.html', project=project, meetings=meetings)
    except Exception as e:
        logger.error(f"Error in project_detail: {str(e)}")
        flash('Error retrieving project details')
        return redirect(url_for('list_projects'))

@app.route('/api/process_text', methods=['POST'])
def api_process_text():
    """API endpoint to process transcript text directly"""
    try:
        data = request.get_json()
        
        if not data or 'transcript' not in data:
            return jsonify({'error': 'Transcript text is required'}), 400
        
        transcript = data['transcript']
        project_id = data.get('project_id')
        meeting_title = data.get('meeting_title', 'Meeting Recording')
        meeting_date = data.get('meeting_date')
        participants = data.get('participants', '')
        
        if not project_id:
            return jsonify({'error': 'Project ID is required'}), 400
        
        # Process transcript
        result = meeting_processor.process_transcript(
            transcript=transcript,
            project_id=project_id,
            meeting_title=meeting_title,
            meeting_date=meeting_date,
            participants=participants
        )
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error in api_process_text: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/projects', methods=['GET'])
def api_get_projects():
    """API endpoint to get projects"""
    try:
        projects = cms_manager.get_projects()
        return jsonify(projects)
    except Exception as e:
        logger.error(f"Error in api_get_projects: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/project/<project_id>/contacts', methods=['GET'])
def api_get_project_contacts(project_id):
    """API endpoint to get project contacts"""
    try:
        contacts = cms_manager.get_project_contacts(project_id)
        return jsonify(contacts)
    except Exception as e:
        logger.error(f"Error in api_get_project_contacts: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/webhook/cms', methods=['POST'])
def cms_webhook():
    """Handle CMS webhook notifications"""
    try:
        data = request.get_json()
        logger.info(f"Received CMS webhook: {data}")
        
        # Process webhook data
        event_type = data.get('eventType')
        if event_type == 'project.created':
            # Handle new project creation
            pass
        elif event_type == 'task.completed':
            # Handle task completion
            pass
        
        return jsonify({'status': 'success'})
    except Exception as e:
        logger.error(f"Error in cms_webhook: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/settings')
def settings():
    """Settings page for configuration"""
    return render_template('settings.html')

@app.route('/api/test_connection', methods=['POST'])
def test_connection():
    """Test CMS API connections"""
    try:
        result = cms_manager.test_all_connections()
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error in test_connection: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/providers', methods=['GET'])
def api_get_providers():
    """API endpoint to get available CMS providers"""
    try:
        provider_info = cms_manager.get_provider_info()
        return jsonify(provider_info)
    except Exception as e:
        logger.error(f"Error in api_get_providers: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/providers/<provider_name>/projects', methods=['GET'])
def api_get_provider_projects(provider_name):
    """API endpoint to get projects from specific provider"""
    try:
        projects = cms_manager.get_projects(provider_name=provider_name)
        return jsonify(projects)
    except Exception as e:
        logger.error(f"Error in api_get_provider_projects: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/providers/<provider_name>/test', methods=['POST'])
def api_test_provider_connection(provider_name):
    """API endpoint to test specific provider connection"""
    try:
        adapter = cms_manager.get_adapter(provider_name)
        result = adapter.test_connection()
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error in api_test_provider_connection: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Internal server error: {str(error)}")
    return render_template('500.html'), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000) 