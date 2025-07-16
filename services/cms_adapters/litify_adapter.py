import requests
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
from ..cms_adapter import BaseCMSAdapter

logger = logging.getLogger(__name__)

class LitifyAdapter(BaseCMSAdapter):
    """Litify CMS adapter"""
    
    def __init__(self, config: Dict):
        super().__init__(config)
        self.provider_name = "Litify"
        self.base_url = config.get('LITIFY_API_URL', 'https://api.litify.com/v1')
        self.api_key = config.get('LITIFY_API_KEY')
        self.org_id = config.get('LITIFY_ORG_ID')
        
        if not all([self.api_key, self.org_id]):
            raise ValueError("Litify configuration missing required fields")
        
        # Set up session with default headers
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'X-Org-ID': str(self.org_id)
        })
    
    def _make_request(self, method: str, endpoint: str, data: Dict = None, params: Dict = None) -> Dict:
        """Make HTTP request to Litify API"""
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
            logger.error(f"Litify API request failed: {str(e)}")
            if hasattr(e, 'response') and e.response:
                logger.error(f"Response content: {e.response.text}")
            raise
    
    def test_connection(self) -> Dict:
        """Test Litify API connection"""
        try:
            response = self._make_request('GET', '/matters', params={'limit': 1})
            return {'success': True, 'message': 'Litify connection successful', 'provider': 'Litify'}
        except Exception as e:
            return {'success': False, 'error': str(e), 'provider': 'Litify'}
    
    # Project Management (Litify uses "matters")
    def get_projects(self, limit: int = 50, offset: int = 0) -> List[Dict]:
        """Get list of matters"""
        params = {'limit': limit, 'offset': offset}
        response = self._make_request('GET', '/matters', params=params)
        return response.get('records', [])
    
    def get_project(self, project_id: str) -> Dict:
        """Get specific matter details"""
        response = self._make_request('GET', f'/matters/{project_id}')
        return response.get('record', {})
    
    def create_project(self, project_data: Dict) -> Dict:
        """Create new matter"""
        litify_matter = {
            'Name': project_data.get('name', ''),
            'Description__c': project_data.get('description', ''),
            'Status__c': project_data.get('status', 'Open'),
            'Client__c': project_data.get('client_id', ''),
            'Practice_Area__c': project_data.get('practice_area', ''),
            'Responsible_Attorney__c': project_data.get('responsible_attorney', '')
        }
        response = self._make_request('POST', '/matters', data=litify_matter)
        return response.get('record', {})
    
    # Notes/Documents (Litify uses "notes")
    def create_note(self, note_data: Dict) -> Dict:
        """Create a new note"""
        litify_note = {
            'Matter__c': note_data.get('projectId'),
            'Subject__c': note_data.get('title', ''),
            'Content__c': note_data.get('content', note_data.get('note', '')),
            'Note_Type__c': note_data.get('noteType', 'Meeting'),
            'Is_Private__c': note_data.get('isPrivate', False),
            'Created_Date__c': note_data.get('createdDate', datetime.now().isoformat())
        }
        response = self._make_request('POST', '/notes', data=litify_note)
        return response.get('record', {})
    
    def get_project_notes(self, project_id: str, limit: int = 50) -> List[Dict]:
        """Get notes for a matter"""
        params = {'Matter__c': project_id, 'limit': limit}
        response = self._make_request('GET', '/notes', params=params)
        return response.get('records', [])
    
    # Contact Management
    def create_contact(self, contact_data: Dict) -> Dict:
        """Create new contact"""
        litify_contact = self.normalize_contact_data(contact_data)
        response = self._make_request('POST', '/contacts', data=litify_contact)
        return response.get('record', {})
    
    def get_contacts(self, limit: int = 50, offset: int = 0, search_term: str = None) -> List[Dict]:
        """Get contacts list"""
        params = {'limit': limit, 'offset': offset}
        if search_term:
            params['q'] = search_term
        response = self._make_request('GET', '/contacts', params=params)
        return response.get('records', [])
    
    def get_project_contacts(self, project_id: str) -> List[Dict]:
        """Get contacts for a matter"""
        params = {'Matter__c': project_id}
        response = self._make_request('GET', '/matter_contacts', params=params)
        return response.get('records', [])
    
    def find_contact_by_email(self, email: str) -> Optional[Dict]:
        """Find contact by email address"""
        contacts = self.get_contacts(search_term=email)
        for contact in contacts:
            if contact.get('Email') == email:
                return contact
        return None
    
    def find_contact_by_name(self, name: str) -> Optional[Dict]:
        """Find contact by name"""
        contacts = self.get_contacts(search_term=name)
        for contact in contacts:
            full_name = f"{contact.get('FirstName', '')} {contact.get('LastName', '')}".strip()
            if full_name.lower() == name.lower():
                return contact
        return None
    
    # Task Management (Litify uses "tasks")
    def create_task(self, task_data: Dict) -> Dict:
        """Create a new task"""
        litify_task = {
            'Subject': task_data.get('title', ''),
            'Description': task_data.get('description', ''),
            'ActivityDate': task_data.get('dueDate'),
            'OwnerId': task_data.get('assignedTo'),
            'Priority': self._map_priority_to_litify(task_data.get('priority', 'normal')),
            'Status': task_data.get('status', 'Not Started'),
            'Matter__c': task_data.get('projectId'),
            'Type': 'Meeting Action Item'
        }
        response = self._make_request('POST', '/tasks', data=litify_task)
        return response.get('record', {})
    
    def get_project_tasks(self, project_id: str, limit: int = 50) -> List[Dict]:
        """Get tasks for a matter"""
        params = {'Matter__c': project_id, 'limit': limit}
        response = self._make_request('GET', '/tasks', params=params)
        return response.get('records', [])
    
    def update_task(self, task_id: str, task_data: Dict) -> Dict:
        """Update a task"""
        response = self._make_request('PATCH', f'/tasks/{task_id}', data=task_data)
        return response.get('record', {})
    
    # Calendar/Appointments (Litify uses "events")
    def create_appointment(self, appointment_data: Dict) -> Dict:
        """Create new event"""
        litify_appointment = {
            'Subject': appointment_data.get('title', ''),
            'Description': appointment_data.get('description', ''),
            'StartDateTime': f"{appointment_data.get('startDate')}T{appointment_data.get('startTime', '09:00')}:00",
            'EndDateTime': self._calculate_end_time(appointment_data.get('startDate'), 
                                                  appointment_data.get('startTime', '09:00'), 
                                                  appointment_data.get('duration', 60)),
            'Matter__c': appointment_data.get('projectId'),
            'Type': 'Meeting'
        }
        response = self._make_request('POST', '/events', data=litify_appointment)
        return response.get('record', {})
    
    def get_appointment(self, appointment_id: str) -> Dict:
        """Get specific event"""
        response = self._make_request('GET', f'/events/{appointment_id}')
        return response.get('record', {})
    
    # Deadlines (Litify uses "deadlines")
    def create_deadline(self, deadline_data: Dict) -> Dict:
        """Create new deadline"""
        litify_deadline = {
            'Name': deadline_data.get('title', ''),
            'Description__c': deadline_data.get('description', ''),
            'Due_Date__c': deadline_data.get('dueDate'),
            'Matter__c': deadline_data.get('projectId'),
            'Assigned_To__c': deadline_data.get('assignedTo'),
            'Priority__c': self._map_priority_to_litify(deadline_data.get('priority', 'normal')),
            'Type__c': deadline_data.get('type', 'Meeting Deadline'),
            'Status__c': 'Open'
        }
        response = self._make_request('POST', '/deadlines', data=litify_deadline)
        return response.get('record', {})
    
    def get_project_deadlines(self, project_id: str, limit: int = 50) -> List[Dict]:
        """Get deadlines for a matter"""
        params = {'Matter__c': project_id, 'limit': limit}
        response = self._make_request('GET', '/deadlines', params=params)
        return response.get('records', [])
    
    # Activity/Timeline (Litify uses "activities")
    def add_project_activity(self, project_id: str, activity_data: Dict) -> Dict:
        """Add activity to matter"""
        litify_activity = {
            'Subject': activity_data.get('title', ''),
            'Description': activity_data.get('description', ''),
            'Type': activity_data.get('type', 'meeting'),
            'Matter__c': project_id,
            'ActivityDate': activity_data.get('date', datetime.now().isoformat()),
            'Status': 'Completed'
        }
        response = self._make_request('POST', '/activities', data=litify_activity)
        return response.get('record', {})
    
    def get_project_activity(self, project_id: str, limit: int = 50) -> List[Dict]:
        """Get matter activity"""
        params = {'Matter__c': project_id, 'limit': limit}
        response = self._make_request('GET', '/activities', params=params)
        return response.get('records', [])
    
    # Document Management
    def create_document_folder(self, project_id: str, folder_name: str) -> Dict:
        """Create folder for meeting documents"""
        folder_data = {
            'Name': folder_name,
            'Matter__c': project_id,
            'Description__c': f'Documents for {folder_name}',
            'Type__c': 'Folder'
        }
        response = self._make_request('POST', '/document_folders', data=folder_data)
        return response.get('record', {})
    
    def get_documents(self, project_id: str = None, folder_id: str = None, limit: int = 50) -> List[Dict]:
        """Get documents list"""
        params = {'limit': limit}
        if project_id:
            params['Matter__c'] = project_id
        if folder_id:
            params['Folder__c'] = folder_id
        response = self._make_request('GET', '/documents', params=params)
        return response.get('records', [])
    
    # Helper methods for Litify-specific formatting
    def _map_priority_to_litify(self, priority: str) -> str:
        """Map priority to Litify format"""
        priority_map = {
            'urgent': 'High',
            'high': 'High',
            'medium': 'Normal',
            'normal': 'Normal',
            'low': 'Low'
        }
        return priority_map.get(priority, 'Normal')
    
    def _calculate_end_time(self, start_date: str, start_time: str, duration_minutes: int) -> str:
        """Calculate end time from start time and duration"""
        try:
            from datetime import timedelta
            start_datetime = datetime.fromisoformat(f"{start_date}T{start_time}:00")
            end_datetime = start_datetime + timedelta(minutes=duration_minutes)
            return end_datetime.isoformat()
        except:
            return f"{start_date}T{start_time}:00"
    
    def normalize_contact_data(self, contact_info: Dict) -> Dict:
        """Normalize contact data for Litify"""
        return {
            'FirstName': contact_info.get('firstName', ''),
            'LastName': contact_info.get('lastName', ''),
            'Email': contact_info.get('email', ''),
            'Phone': contact_info.get('phone', ''),
            'Company': contact_info.get('company', ''),
            'Type__c': 'Person'
        }
    
    def get_provider_features(self) -> Dict:
        """Get supported features for Litify"""
        return {
            'projects': True,  # Called "matters" in Litify
            'notes': True,
            'contacts': True,
            'tasks': True,
            'appointments': True,  # Called "events"
            'deadlines': True,
            'activity': True,
            'documents': True,
            'folders': True,
            'case_management': True,
            'intake': True,
            'reporting': True
        } 