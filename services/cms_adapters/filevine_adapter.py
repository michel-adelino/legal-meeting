import requests
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
from ..cms_adapter import BaseCMSAdapter

logger = logging.getLogger(__name__)

class FileVineAdapter(BaseCMSAdapter):
    """FileVine CMS adapter"""
    
    def __init__(self, config: Dict):
        super().__init__(config)
        self.provider_name = "FileVine"
        self.base_url = config.get('FILEVINE_API_URL', 'https://api.filevineapp.ca')
        self.api_key = config.get('FILEVINE_API_KEY')
        self.org_id = config.get('FILEVINE_ORG_ID')
        self.user_id = config.get('FILEVINE_USER_ID')
        
        if not all([self.api_key, self.org_id, self.user_id]):
            raise ValueError("FileVine configuration missing required fields")
        
        # Set up session with default headers
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json',
            'x-fv-orgid': str(self.org_id),
            'x-fv-userid': str(self.user_id)
        })
    
    def _make_request(self, method: str, endpoint: str, data: Dict = None, params: Dict = None) -> Dict:
        """Make HTTP request to FileVine API"""
        url = f"{self.base_url}{endpoint}"
        
        try:
            response = self.session.request(
                method=method,
                url=url,
                json=data,
                params=params
            )
            response.raise_for_status()
            return response.json() if response.content else {}
        except requests.exceptions.RequestException as e:
            logger.error(f"FileVine API request failed: {str(e)}")
            if hasattr(e, 'response') and e.response:
                logger.error(f"Response content: {e.response.text}")
            raise
    
    def test_connection(self) -> Dict:
        """Test FileVine API connection"""
        try:
            projects = self._make_request('GET', '/fv-app/v2/Projects', params={'limit': 1})
            return {'success': True, 'message': 'FileVine connection successful', 'provider': 'FileVine'}
        except Exception as e:
            return {'success': False, 'error': str(e), 'provider': 'FileVine'}
    
    # Project Management
    def get_projects(self, limit: int = 50, offset: int = 0) -> List[Dict]:
        """Get list of projects"""
        params = {'limit': limit, 'offset': offset}
        response = self._make_request('GET', '/fv-app/v2/Projects', params=params)
        return response.get('items', [])
    
    def get_project(self, project_id: str) -> Dict:
        """Get specific project details"""
        return self._make_request('GET', f'/fv-app/v2/Projects/{project_id}')
    
    def create_project(self, project_data: Dict) -> Dict:
        """Create new project"""
        return self._make_request('POST', '/fv-app/v2/Projects', data=project_data)
    
    # Notes/Documents
    def create_note(self, note_data: Dict) -> Dict:
        """Create a new note"""
        filevine_note = {
            'projectId': note_data.get('projectId'),
            'title': note_data.get('title', ''),
            'note': note_data.get('content', note_data.get('note', '')),
            'noteType': note_data.get('noteType', 'Meeting'),
            'isPrivate': note_data.get('isPrivate', False),
            'hashtags': note_data.get('hashtags', []),
            'createdDate': note_data.get('createdDate', datetime.now().strftime('%Y-%m-%d'))
        }
        return self._make_request('POST', '/fv-app/v2/Notes', data=filevine_note)
    
    def get_project_notes(self, project_id: str, limit: int = 50) -> List[Dict]:
        """Get notes for a project"""
        params = {'projectId': project_id, 'limit': limit}
        response = self._make_request('GET', '/fv-app/v2/Notes', params=params)
        return response.get('items', [])
    
    # Contact Management
    def create_contact(self, contact_data: Dict) -> Dict:
        """Create new contact"""
        filevine_contact = self.normalize_contact_data(contact_data)
        return self._make_request('POST', '/fv-app/v2/Contacts', data=filevine_contact)
    
    def get_contacts(self, limit: int = 50, offset: int = 0, search_term: str = None) -> List[Dict]:
        """Get contacts list"""
        params = {'limit': limit, 'offset': offset}
        if search_term:
            params['searchTerm'] = search_term
        response = self._make_request('GET', '/fv-app/v2/Contacts', params=params)
        return response.get('items', [])
    
    def get_project_contacts(self, project_id: str) -> List[Dict]:
        """Get contacts for a project"""
        response = self._make_request('GET', f'/fv-app/v2/Contacts/{project_id}/projects')
        return response.get('items', [])
    
    def find_contact_by_email(self, email: str) -> Optional[Dict]:
        """Find contact by email address"""
        contacts = self.get_contacts(search_term=email)
        for contact in contacts:
            if contact.get('email') == email:
                return contact
        return None
    
    def find_contact_by_name(self, name: str) -> Optional[Dict]:
        """Find contact by name"""
        contacts = self.get_contacts(search_term=name)
        for contact in contacts:
            full_name = f"{contact.get('firstName', '')} {contact.get('lastName', '')}".strip()
            if full_name.lower() == name.lower():
                return contact
        return None
    
    # Task Management
    def create_task(self, task_data: Dict) -> Dict:
        """Create a new task"""
        filevine_task = self.normalize_task_data(task_data)
        filevine_task.update({
            'projectId': task_data.get('projectId'),
            'category': task_data.get('category', 'Meeting Action Item'),
            'hashtags': task_data.get('hashtags', [])
        })
        return self._make_request('POST', '/fv-app/v2/Task', data=filevine_task)
    
    def get_project_tasks(self, project_id: str, limit: int = 50) -> List[Dict]:
        """Get tasks for a project"""
        params = {'projectId': project_id, 'limit': limit}
        response = self._make_request('GET', '/fv-app/v2/Task', params=params)
        return response.get('items', [])
    
    def update_task(self, task_id: str, task_data: Dict) -> Dict:
        """Update a task"""
        return self._make_request('PATCH', f'/fv-app/v2/Task/{task_id}', data=task_data)
    
    # Calendar/Appointments
    def create_appointment(self, appointment_data: Dict) -> Dict:
        """Create new appointment"""
        filevine_appointment = {
            'projectId': appointment_data.get('projectId'),
            'title': appointment_data.get('title', ''),
            'description': appointment_data.get('description', ''),
            'startDate': appointment_data.get('startDate'),
            'startTime': appointment_data.get('startTime', '09:00'),
            'duration': appointment_data.get('duration', 60),
            'participants': appointment_data.get('participants', []),
            'hashtags': appointment_data.get('hashtags', [])
        }
        return self._make_request('POST', '/fv-app/v2/Appointments', data=filevine_appointment)
    
    def get_appointment(self, appointment_id: str) -> Dict:
        """Get specific appointment"""
        return self._make_request('GET', f'/fv-app/v2/Appointments/{appointment_id}')
    
    # Deadlines
    def create_deadline(self, deadline_data: Dict) -> Dict:
        """Create new deadline"""
        filevine_deadline = self.normalize_deadline_data(deadline_data)
        filevine_deadline.update({
            'projectId': deadline_data.get('projectId'),
            'type': deadline_data.get('type', 'Meeting Deadline'),
            'hashtags': deadline_data.get('hashtags', [])
        })
        return self._make_request('POST', '/fv-app/v2/Project Deadlines', data=filevine_deadline)
    
    def get_project_deadlines(self, project_id: str, limit: int = 50) -> List[Dict]:
        """Get project deadlines"""
        params = {'projectId': project_id, 'limit': limit}
        response = self._make_request('GET', '/fv-app/v2/Project Deadlines', params=params)
        return response.get('items', [])
    
    # Activity/Timeline
    def add_project_activity(self, project_id: str, activity_data: Dict) -> Dict:
        """Add activity to project"""
        return self._make_request('POST', f'/fv-app/v2/projects/{project_id}/activity', data=activity_data)
    
    def get_project_activity(self, project_id: str, limit: int = 50) -> List[Dict]:
        """Get project activity"""
        params = {'limit': limit}
        response = self._make_request('GET', f'/fv-app/v2/projects/{project_id}/activity', params=params)
        return response.get('items', [])
    
    # Document Management
    def create_document_folder(self, project_id: str, folder_name: str) -> Dict:
        """Create folder for meeting documents"""
        folder_data = {
            'name': folder_name,
            'projectId': project_id,
            'description': f'Documents for {folder_name}'
        }
        return self._make_request('POST', '/fv-app/v2/Folders', data=folder_data)
    
    def get_documents(self, project_id: str = None, folder_id: str = None, limit: int = 50) -> List[Dict]:
        """Get documents list"""
        params = {'limit': limit}
        if project_id:
            params['projectId'] = project_id
        if folder_id:
            params['folderId'] = folder_id
        response = self._make_request('GET', '/fv-app/v2/Documents', params=params)
        return response.get('items', [])
    
    # Override normalization methods for FileVine-specific format
    def normalize_contact_data(self, contact_info: Dict) -> Dict:
        """Normalize contact data for FileVine"""
        return {
            'firstName': contact_info.get('firstName', ''),
            'lastName': contact_info.get('lastName', ''),
            'email': contact_info.get('email', ''),
            'phone': contact_info.get('phone', ''),
            'company': contact_info.get('company', ''),
            'personTypes': contact_info.get('personTypes', ['Contact'])
        }
    
    def get_provider_features(self) -> Dict:
        """Get supported features for FileVine"""
        return {
            'projects': True,
            'notes': True,
            'contacts': True,
            'tasks': True,
            'appointments': True,
            'deadlines': True,
            'activity': True,
            'documents': True,
            'folders': True,
            'webhooks': True
        } 