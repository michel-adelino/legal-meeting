import requests
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from ..cms_adapter import BaseCMSAdapter

logger = logging.getLogger(__name__)

class ClioAdapter(BaseCMSAdapter):
    """Clio CMS adapter"""
    
    def __init__(self, config: Dict):
        super().__init__(config)
        self.provider_name = "Clio"
        self.base_url = config.get('CLIO_API_URL', 'https://app.clio.com/api/v4')
        self.api_key = config.get('CLIO_API_KEY')
        self.access_token = config.get('CLIO_ACCESS_TOKEN')
        
        if not self.access_token:
            raise ValueError("Clio configuration missing access token")
        
        # Set up session with default headers
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'Bearer {self.access_token}',
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
    
    def _make_request(self, method: str, endpoint: str, data: Dict = None, params: Dict = None) -> Dict:
        """Make HTTP request to Clio API"""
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
            logger.error(f"Clio API request failed: {str(e)}")
            if hasattr(e, 'response') and e.response:
                logger.error(f"Response content: {e.response.text}")
            raise
    
    def test_connection(self) -> Dict:
        """Test Clio API connection"""
        try:
            response = self._make_request('GET', '/matters', params={'limit': 1})
            return {'success': True, 'message': 'Clio connection successful', 'provider': 'Clio'}
        except Exception as e:
            return {'success': False, 'error': str(e), 'provider': 'Clio'}
    
    # Project Management (Clio uses "matters")
    def get_projects(self, limit: int = 50, offset: int = 0) -> List[Dict]:
        """Get list of matters"""
        params = {'limit': limit, 'offset': offset}
        response = self._make_request('GET', '/matters', params=params)
        return response.get('data', [])
    
    def get_project(self, project_id: str) -> Dict:
        """Get specific matter details"""
        response = self._make_request('GET', f'/matters/{project_id}')
        return response.get('data', {})
    
    def create_project(self, project_data: Dict) -> Dict:
        """Create new matter"""
        clio_matter = {
            'display_number': project_data.get('display_number', ''),
            'description': project_data.get('description', ''),
            'status': project_data.get('status', 'Open'),
            'client': project_data.get('client', {}),
            'practice_area': project_data.get('practice_area', {}),
            'responsible_attorney': project_data.get('responsible_attorney', {})
        }
        response = self._make_request('POST', '/matters', data=clio_matter)
        return response.get('data', {})
    
    # Notes/Documents (Clio uses "notes")
    def create_note(self, note_data: Dict) -> Dict:
        """Create a new note"""
        clio_note = {
            'regarding': {'id': note_data.get('projectId'), 'type': 'Matter'},
            'subject': note_data.get('title', ''),
            'detail': note_data.get('content', note_data.get('note', '')),
            'created_at': note_data.get('createdDate', datetime.now().isoformat())
        }
        response = self._make_request('POST', '/notes', data=clio_note)
        return response.get('data', {})
    
    def get_project_notes(self, project_id: str, limit: int = 50) -> List[Dict]:
        """Get notes for a matter"""
        params = {'regarding_id': project_id, 'regarding_type': 'Matter', 'limit': limit}
        response = self._make_request('GET', '/notes', params=params)
        return response.get('data', [])
    
    # Contact Management
    def create_contact(self, contact_data: Dict) -> Dict:
        """Create new contact"""
        clio_contact = self.normalize_contact_data(contact_data)
        response = self._make_request('POST', '/contacts', data=clio_contact)
        return response.get('data', {})
    
    def get_contacts(self, limit: int = 50, offset: int = 0, search_term: str = None) -> List[Dict]:
        """Get contacts list"""
        params = {'limit': limit, 'offset': offset}
        if search_term:
            params['query'] = search_term
        response = self._make_request('GET', '/contacts', params=params)
        return response.get('data', [])
    
    def get_project_contacts(self, project_id: str) -> List[Dict]:
        """Get contacts for a matter"""
        params = {'matter_id': project_id}
        response = self._make_request('GET', '/matter_contacts', params=params)
        return response.get('data', [])
    
    def find_contact_by_email(self, email: str) -> Optional[Dict]:
        """Find contact by email address"""
        contacts = self.get_contacts(search_term=email)
        for contact in contacts:
            contact_emails = contact.get('email_addresses', [])
            for email_obj in contact_emails:
                if email_obj.get('address') == email:
                    return contact
        return None
    
    def find_contact_by_name(self, name: str) -> Optional[Dict]:
        """Find contact by name"""
        contacts = self.get_contacts(search_term=name)
        for contact in contacts:
            full_name = f"{contact.get('first_name', '')} {contact.get('last_name', '')}".strip()
            if full_name.lower() == name.lower():
                return contact
        return None
    
    # Task Management (Clio uses "tasks")
    def create_task(self, task_data: Dict) -> Dict:
        """Create a new task"""
        clio_task = {
            'name': task_data.get('title', ''),
            'description': task_data.get('description', ''),
            'due_at': task_data.get('dueDate'),
            'assignee': {'id': task_data.get('assignedTo')} if task_data.get('assignedTo') else None,
            'priority': self._map_priority_to_clio(task_data.get('priority', 'normal')),
            'status': task_data.get('status', 'pending'),
            'matter': {'id': task_data.get('projectId')} if task_data.get('projectId') else None
        }
        response = self._make_request('POST', '/tasks', data=clio_task)
        return response.get('data', {})
    
    def get_project_tasks(self, project_id: str, limit: int = 50) -> List[Dict]:
        """Get tasks for a matter"""
        params = {'matter_id': project_id, 'limit': limit}
        response = self._make_request('GET', '/tasks', params=params)
        return response.get('data', [])
    
    def update_task(self, task_id: str, task_data: Dict) -> Dict:
        """Update a task"""
        response = self._make_request('PATCH', f'/tasks/{task_id}', data=task_data)
        return response.get('data', {})
    
    # Calendar/Appointments (Clio uses "calendar_entries")
    def create_appointment(self, appointment_data: Dict) -> Dict:
        """Create new calendar entry"""
        clio_appointment = {
            'summary': appointment_data.get('title', ''),
            'description': appointment_data.get('description', ''),
            'start_at': f"{appointment_data.get('startDate')}T{appointment_data.get('startTime', '09:00')}:00",
            'end_at': self._calculate_end_time(appointment_data.get('startDate'), 
                                             appointment_data.get('startTime', '09:00'), 
                                             appointment_data.get('duration', 60)),
            'matter': {'id': appointment_data.get('projectId')} if appointment_data.get('projectId') else None,
            'type': 'Appointment'
        }
        response = self._make_request('POST', '/calendar_entries', data=clio_appointment)
        return response.get('data', {})
    
    def get_appointment(self, appointment_id: str) -> Dict:
        """Get specific calendar entry"""
        response = self._make_request('GET', f'/calendar_entries/{appointment_id}')
        return response.get('data', {})
    
    # Deadlines (Clio uses "court_dockets" for deadlines)
    def create_deadline(self, deadline_data: Dict) -> Dict:
        """Create new deadline"""
        clio_deadline = {
            'name': deadline_data.get('title', ''),
            'description': deadline_data.get('description', ''),
            'date': deadline_data.get('dueDate'),
            'matter': {'id': deadline_data.get('projectId')} if deadline_data.get('projectId') else None,
            'type': deadline_data.get('type', 'Meeting Deadline')
        }
        response = self._make_request('POST', '/court_dockets', data=clio_deadline)
        return response.get('data', {})
    
    def get_project_deadlines(self, project_id: str, limit: int = 50) -> List[Dict]:
        """Get deadlines for a matter"""
        params = {'matter_id': project_id, 'limit': limit}
        response = self._make_request('GET', '/court_dockets', params=params)
        return response.get('data', [])
    
    # Activity/Timeline (Clio uses "activities")
    def add_project_activity(self, project_id: str, activity_data: Dict) -> Dict:
        """Add activity to matter"""
        clio_activity = {
            'description': activity_data.get('description', ''),
            'type': activity_data.get('type', 'meeting'),
            'matter': {'id': project_id},
            'date': activity_data.get('date', datetime.now().isoformat()),
            'user': activity_data.get('user', {})
        }
        response = self._make_request('POST', '/activities', data=clio_activity)
        return response.get('data', {})
    
    def get_project_activity(self, project_id: str, limit: int = 50) -> List[Dict]:
        """Get matter activity"""
        params = {'matter_id': project_id, 'limit': limit}
        response = self._make_request('GET', '/activities', params=params)
        return response.get('data', [])
    
    # Document Management
    def create_document_folder(self, project_id: str, folder_name: str) -> Dict:
        """Create folder for meeting documents"""
        folder_data = {
            'name': folder_name,
            'matter': {'id': project_id},
            'description': f'Documents for {folder_name}'
        }
        response = self._make_request('POST', '/folders', data=folder_data)
        return response.get('data', {})
    
    def get_documents(self, project_id: str = None, folder_id: str = None, limit: int = 50) -> List[Dict]:
        """Get documents list"""
        params = {'limit': limit}
        if project_id:
            params['matter_id'] = project_id
        if folder_id:
            params['folder_id'] = folder_id
        response = self._make_request('GET', '/documents', params=params)
        return response.get('data', [])
    
    # Helper methods for Clio-specific formatting
    def _map_priority_to_clio(self, priority: str) -> str:
        """Map priority to Clio format"""
        priority_map = {
            'urgent': 'high',
            'high': 'high',
            'medium': 'normal',
            'normal': 'normal',
            'low': 'low'
        }
        return priority_map.get(priority, 'normal')
    
    def _calculate_end_time(self, start_date: str, start_time: str, duration_minutes: int) -> str:
        """Calculate end time from start time and duration"""
        try:
            start_datetime = datetime.fromisoformat(f"{start_date}T{start_time}:00")
            end_datetime = start_datetime + timedelta(minutes=duration_minutes)
            return end_datetime.isoformat()
        except:
            return f"{start_date}T{start_time}:00"
    
    def normalize_contact_data(self, contact_info: Dict) -> Dict:
        """Normalize contact data for Clio"""
        return {
            'first_name': contact_info.get('firstName', ''),
            'last_name': contact_info.get('lastName', ''),
            'email_addresses': [{'address': contact_info.get('email', ''), 'name': 'Work'}] if contact_info.get('email') else [],
            'phone_numbers': [{'number': contact_info.get('phone', ''), 'name': 'Work'}] if contact_info.get('phone') else [],
            'company': contact_info.get('company', ''),
            'type': 'Person'
        }
    
    def get_provider_features(self) -> Dict:
        """Get supported features for Clio"""
        return {
            'projects': True,  # Called "matters" in Clio
            'notes': True,
            'contacts': True,
            'tasks': True,
            'appointments': True,  # Called "calendar_entries"
            'deadlines': True,  # Called "court_dockets"
            'activity': True,
            'documents': True,
            'folders': True,
            'time_tracking': True,
            'billing': True
        } 