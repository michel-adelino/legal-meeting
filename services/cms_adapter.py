from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
import logging

logger = logging.getLogger(__name__)

class BaseCMSAdapter(ABC):
    """Base class for all CMS adapters"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.provider_name = "unknown"
    
    @abstractmethod
    def test_connection(self) -> Dict:
        """Test connection to CMS"""
        pass
    
    # Project Management
    @abstractmethod
    def get_projects(self, limit: int = 50, offset: int = 0) -> List[Dict]:
        """Get list of projects/cases"""
        pass
    
    @abstractmethod
    def get_project(self, project_id: str) -> Dict:
        """Get specific project details"""
        pass
    
    @abstractmethod
    def create_project(self, project_data: Dict) -> Dict:
        """Create new project"""
        pass
    
    # Notes/Documents
    @abstractmethod
    def create_note(self, note_data: Dict) -> Dict:
        """Create a new note"""
        pass
    
    @abstractmethod
    def get_project_notes(self, project_id: str, limit: int = 50) -> List[Dict]:
        """Get notes for a project"""
        pass
    
    # Contact Management
    @abstractmethod
    def create_contact(self, contact_data: Dict) -> Dict:
        """Create new contact"""
        pass
    
    @abstractmethod
    def get_contacts(self, limit: int = 50, offset: int = 0, search_term: str = None) -> List[Dict]:
        """Get contacts list"""
        pass
    
    @abstractmethod
    def get_project_contacts(self, project_id: str) -> List[Dict]:
        """Get contacts for a project"""
        pass
    
    @abstractmethod
    def find_contact_by_email(self, email: str) -> Optional[Dict]:
        """Find contact by email address"""
        pass
    
    @abstractmethod
    def find_contact_by_name(self, name: str) -> Optional[Dict]:
        """Find contact by name"""
        pass
    
    # Task Management
    @abstractmethod
    def create_task(self, task_data: Dict) -> Dict:
        """Create a new task"""
        pass
    
    @abstractmethod
    def get_project_tasks(self, project_id: str, limit: int = 50) -> List[Dict]:
        """Get tasks for a project"""
        pass
    
    @abstractmethod
    def update_task(self, task_id: str, task_data: Dict) -> Dict:
        """Update a task"""
        pass
    
    # Calendar/Appointments
    @abstractmethod
    def create_appointment(self, appointment_data: Dict) -> Dict:
        """Create new appointment"""
        pass
    
    @abstractmethod
    def get_appointment(self, appointment_id: str) -> Dict:
        """Get specific appointment"""
        pass
    
    # Deadlines
    @abstractmethod
    def create_deadline(self, deadline_data: Dict) -> Dict:
        """Create new deadline"""
        pass
    
    @abstractmethod
    def get_project_deadlines(self, project_id: str, limit: int = 50) -> List[Dict]:
        """Get project deadlines"""
        pass
    
    # Activity/Timeline
    @abstractmethod
    def add_project_activity(self, project_id: str, activity_data: Dict) -> Dict:
        """Add activity to project"""
        pass
    
    @abstractmethod
    def get_project_activity(self, project_id: str, limit: int = 50) -> List[Dict]:
        """Get project activity"""
        pass
    
    # Document Management
    @abstractmethod
    def create_document_folder(self, project_id: str, folder_name: str) -> Dict:
        """Create folder for meeting documents"""
        pass
    
    @abstractmethod
    def get_documents(self, project_id: str = None, folder_id: str = None, limit: int = 50) -> List[Dict]:
        """Get documents list"""
        pass
    
    # Helper methods that can be overridden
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
        return self.create_contact(contact_info)
    
    def normalize_contact_data(self, contact_info: Dict) -> Dict:
        """Normalize contact data for this CMS provider"""
        # Default implementation - can be overridden
        return {
            'firstName': contact_info.get('firstName', ''),
            'lastName': contact_info.get('lastName', ''),
            'email': contact_info.get('email', ''),
            'phone': contact_info.get('phone', ''),
            'company': contact_info.get('company', ''),
            'role': contact_info.get('role', '')
        }
    
    def normalize_task_data(self, task_data: Dict) -> Dict:
        """Normalize task data for this CMS provider"""
        # Default implementation - can be overridden
        return {
            'title': task_data.get('title', ''),
            'description': task_data.get('description', ''),
            'dueDate': task_data.get('dueDate'),
            'assignedTo': task_data.get('assignedTo'),
            'priority': task_data.get('priority', 'normal'),
            'status': task_data.get('status', 'pending')
        }
    
    def normalize_deadline_data(self, deadline_data: Dict) -> Dict:
        """Normalize deadline data for this CMS provider"""
        # Default implementation - can be overridden
        return {
            'title': deadline_data.get('title', ''),
            'description': deadline_data.get('description', ''),
            'dueDate': deadline_data.get('dueDate'),
            'assignedTo': deadline_data.get('assignedTo'),
            'priority': deadline_data.get('priority', 'normal')
        }
    
    def get_provider_name(self) -> str:
        """Get the name of this CMS provider"""
        return self.provider_name
    
    def get_provider_features(self) -> Dict:
        """Get supported features for this provider"""
        return {
            'projects': True,
            'notes': True,
            'contacts': True,
            'tasks': True,
            'appointments': True,
            'deadlines': True,
            'activity': True,
            'documents': True
        } 