import requests
import logging
from typing import Dict, List, Optional, Any
import json
from datetime import datetime
from config import Config

logger = logging.getLogger(__name__)

class FileVineService:
    """Service class for FileVine API integration"""
    
    def __init__(self):
        self.base_url = Config.FILEVINE_API_URL
        self.api_key = Config.FILEVINE_API_KEY
        self.org_id = Config.FILEVINE_ORG_ID
        self.user_id = Config.FILEVINE_USER_ID
        
        # Validate configuration
        Config.validate_config()
        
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
            return {'success': True, 'message': 'Connection successful'}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    # =============================================================================
    # PHASE 1 (MVP) ENDPOINTS
    # =============================================================================
    
    # Projects API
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
    
    def update_project(self, project_id: str, project_data: Dict) -> Dict:
        """Update project"""
        return self._make_request('PATCH', f'/fv-app/v2/Projects/{project_id}', data=project_data)
    
    # Notes API
    def create_note(self, note_data: Dict) -> Dict:
        """Create a new note"""
        return self._make_request('POST', '/fv-app/v2/Notes', data=note_data)
    
    def get_project_notes(self, project_id: str, limit: int = 50) -> List[Dict]:
        """Get notes for a project"""
        params = {'projectId': project_id, 'limit': limit}
        response = self._make_request('GET', '/fv-app/v2/Notes', params=params)
        return response.get('items', [])
    
    def update_note(self, note_id: str, note_data: Dict) -> Dict:
        """Update a note"""
        return self._make_request('PATCH', f'/fv-app/v2/Notes/{note_id}', data=note_data)
    
    # Contacts API
    def get_contacts(self, limit: int = 50, offset: int = 0, search_term: str = None) -> List[Dict]:
        """Get contacts list"""
        params = {'limit': limit, 'offset': offset}
        if search_term:
            params['searchTerm'] = search_term
        response = self._make_request('GET', '/fv-app/v2/Contacts', params=params)
        return response.get('items', [])
    
    def get_contact(self, contact_id: str) -> Dict:
        """Get specific contact"""
        return self._make_request('GET', f'/fv-app/v2/Contacts/{contact_id}')
    
    def create_contact(self, contact_data: Dict) -> Dict:
        """Create new contact"""
        return self._make_request('POST', '/fv-app/v2/Contacts', data=contact_data)
    
    def update_contact(self, contact_id: str, contact_data: Dict) -> Dict:
        """Update contact"""
        return self._make_request('PATCH', f'/fv-app/v2/Contacts/{contact_id}', data=contact_data)
    
    def get_project_contacts(self, project_id: str) -> List[Dict]:
        """Get contacts for a project"""
        response = self._make_request('GET', f'/fv-app/v2/Contacts/{project_id}/projects')
        return response.get('items', [])
    
    # Task API
    def create_task(self, task_data: Dict) -> Dict:
        """Create a new task"""
        return self._make_request('POST', '/fv-app/v2/Task', data=task_data)
    
    def get_project_tasks(self, project_id: str, limit: int = 50) -> List[Dict]:
        """Get tasks for a project"""
        params = {'projectId': project_id, 'limit': limit}
        response = self._make_request('GET', '/fv-app/v2/Task', params=params)
        return response.get('items', [])
    
    def update_task(self, task_id: str, task_data: Dict) -> Dict:
        """Update a task"""
        return self._make_request('PATCH', f'/fv-app/v2/Task/{task_id}', data=task_data)
    
    def complete_task(self, task_id: str) -> Dict:
        """Mark task as complete"""
        return self._make_request('POST', f'/fv-app/v2/Task/{task_id}/complete')
    
    # =============================================================================
    # PHASE 2 (CORE FEATURES) ENDPOINTS
    # =============================================================================
    
    # Project Activity API
    def add_project_activity(self, project_id: str, activity_data: Dict) -> Dict:
        """Add activity to project"""
        return self._make_request('POST', f'/fv-app/v2/projects/{project_id}/activity', data=activity_data)
    
    def get_project_activity(self, project_id: str, limit: int = 50) -> List[Dict]:
        """Get project activity"""
        params = {'limit': limit}
        response = self._make_request('GET', f'/fv-app/v2/projects/{project_id}/activity', params=params)
        return response.get('items', [])
    
    def add_email_to_project(self, project_id: str, email_data: Dict) -> Dict:
        """Add email to project activity"""
        return self._make_request('POST', f'/fv-app/v2/projects/{project_id}/emails', data=email_data)
    
    # Appointments API
    def create_appointment(self, appointment_data: Dict) -> Dict:
        """Create new appointment"""
        return self._make_request('POST', '/fv-app/v2/Appointments', data=appointment_data)
    
    def get_appointment(self, appointment_id: str) -> Dict:
        """Get specific appointment"""
        return self._make_request('GET', f'/fv-app/v2/Appointments/{appointment_id}')
    
    def update_appointment(self, appointment_id: str, appointment_data: Dict) -> Dict:
        """Update appointment"""
        return self._make_request('PATCH', f'/fv-app/v2/Appointments/{appointment_id}', data=appointment_data)
    
    def delete_appointment(self, appointment_id: str) -> Dict:
        """Delete appointment"""
        return self._make_request('DELETE', f'/fv-app/v2/Appointments/{appointment_id}')
    
    # Documents API
    def create_document_upload_url(self, document_data: Dict) -> Dict:
        """Create document upload URL"""
        return self._make_request('POST', '/fv-app/v2/Documents', data=document_data)
    
    def get_documents(self, project_id: str = None, folder_id: str = None, limit: int = 50) -> List[Dict]:
        """Get documents list"""
        params = {'limit': limit}
        if project_id:
            params['projectId'] = project_id
        if folder_id:
            params['folderId'] = folder_id
        response = self._make_request('GET', '/fv-app/v2/Documents', params=params)
        return response.get('items', [])
    
    def get_document(self, document_id: str) -> Dict:
        """Get specific document"""
        return self._make_request('GET', f'/fv-app/v2/Documents/{document_id}')
    
    def update_document(self, document_id: str, document_data: Dict) -> Dict:
        """Update document"""
        return self._make_request('PATCH', f'/fv-app/v2/Documents/{document_id}', data=document_data)
    
    # Folders API
    def create_folder(self, folder_data: Dict) -> Dict:
        """Create new folder"""
        return self._make_request('POST', '/fv-app/v2/Folders', data=folder_data)
    
    def get_folders(self, project_id: str = None, parent_id: str = None) -> List[Dict]:
        """Get folders list"""
        params = {}
        if project_id:
            params['projectId'] = project_id
        if parent_id:
            params['parentId'] = parent_id
        response = self._make_request('GET', '/fv-app/v2/Folders', params=params)
        return response.get('items', [])
    
    # Project Deadlines API
    def create_deadline(self, deadline_data: Dict) -> Dict:
        """Create new deadline"""
        return self._make_request('POST', '/fv-app/v2/Project Deadlines', data=deadline_data)
    
    def get_project_deadlines(self, project_id: str, limit: int = 50) -> List[Dict]:
        """Get project deadlines"""
        params = {'projectId': project_id, 'limit': limit}
        response = self._make_request('GET', '/fv-app/v2/Project Deadlines', params=params)
        return response.get('items', [])
    
    def update_deadline(self, deadline_id: str, deadline_data: Dict) -> Dict:
        """Update deadline"""
        return self._make_request('PATCH', f'/fv-app/v2/Project Deadlines/{deadline_id}', data=deadline_data)
    
    # =============================================================================
    # HELPER METHODS
    # =============================================================================
    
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
    
    def get_or_create_contact(self, contact_info: Dict) -> Dict:
        """Get existing contact or create new one"""
        # Try to find existing contact
        if contact_info.get('email'):
            existing = self.find_contact_by_email(contact_info['email'])
            if existing:
                return existing
        
        if contact_info.get('name'):
            existing = self.find_contact_by_name(contact_info['name'])
            if existing:
                return existing
        
        # Create new contact
        contact_data = {
            'firstName': contact_info.get('firstName', ''),
            'lastName': contact_info.get('lastName', ''),
            'email': contact_info.get('email', ''),
            'phone': contact_info.get('phone', ''),
            'company': contact_info.get('company', ''),
            'personTypes': contact_info.get('personTypes', [])
        }
        
        return self.create_contact(contact_data)
    
    def create_meeting_folder(self, project_id: str, meeting_title: str) -> Dict:
        """Create a folder for meeting documents"""
        folder_data = {
            'name': f"Meeting - {meeting_title}",
            'projectId': project_id,
            'description': f'Documents for meeting: {meeting_title}'
        }
        return self.create_folder(folder_data)
    
    def format_meeting_note(self, transcript: str, summary: str, action_items: List[Dict], 
                          participants: List[str], meeting_date: str) -> str:
        """Format meeting content into a structured note"""
        note_content = f"""
# Meeting Notes - {meeting_date}

## Participants
{', '.join(participants)}

## Summary
{summary}

## Action Items
"""
        for item in action_items:
            note_content += f"- **{item.get('assignee', 'Unassigned')}**: {item.get('description', '')}"
            if item.get('dueDate'):
                note_content += f" (Due: {item.get('dueDate')})"
            note_content += "\n"
        
        note_content += f"""
## Full Transcript
{transcript}
"""
        return note_content
    
    def create_meeting_summary_note(self, project_id: str, meeting_title: str, 
                                  transcript: str, summary: str, action_items: List[Dict],
                                  participants: List[str], meeting_date: str) -> Dict:
        """Create a comprehensive meeting note"""
        note_content = self.format_meeting_note(
            transcript, summary, action_items, participants, meeting_date
        )
        
        note_data = {
            'projectId': project_id,
            'title': f"Meeting: {meeting_title}",
            'note': note_content,
            'noteType': 'Meeting',
            'isPrivate': False,
            'hashtags': ['#meeting', '#summary']
        }
        
        return self.create_note(note_data)
    
    def create_action_item_tasks(self, project_id: str, action_items: List[Dict], 
                               meeting_title: str) -> List[Dict]:
        """Create tasks for action items"""
        created_tasks = []
        
        for item in action_items:
            task_data = {
                'projectId': project_id,
                'title': item.get('description', ''),
                'description': f"Action item from meeting: {meeting_title}",
                'dueDate': item.get('dueDate'),
                'assignedTo': item.get('assignee'),
                'priority': item.get('priority', 'normal'),
                'status': 'pending',
                'hashtags': ['#meeting', '#action-item']
            }
            
            try:
                task = self.create_task(task_data)
                created_tasks.append(task)
            except Exception as e:
                logger.error(f"Failed to create task for action item: {str(e)}")
        
        return created_tasks
    
    def create_meeting_deadlines(self, project_id: str, deadlines: List[Dict], 
                               meeting_title: str) -> List[Dict]:
        """Create deadlines from meeting"""
        created_deadlines = []
        
        for deadline in deadlines:
            deadline_data = {
                'projectId': project_id,
                'title': deadline.get('title', ''),
                'description': f"Deadline from meeting: {meeting_title}",
                'dueDate': deadline.get('dueDate'),
                'assignedTo': deadline.get('assignedTo'),
                'priority': deadline.get('priority', 'normal'),
                'hashtags': ['#meeting', '#deadline']
            }
            
            try:
                created_deadline = self.create_deadline(deadline_data)
                created_deadlines.append(created_deadline)
            except Exception as e:
                logger.error(f"Failed to create deadline: {str(e)}")
        
        return created_deadlines 