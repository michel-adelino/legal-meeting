import logging
from typing import Dict, List, Optional, Type
from .cms_adapter import BaseCMSAdapter
from .cms_adapters import FileVineAdapter, ClioAdapter, LitifyAdapter

logger = logging.getLogger(__name__)

class CMSManager:
    """Manager for multiple CMS providers"""
    
    # Registry of available CMS adapters
    ADAPTERS = {
        'filevine': FileVineAdapter,
        'clio': ClioAdapter,
        'litify': LitifyAdapter
    }
    
    def __init__(self, config: Dict):
        self.config = config
        self.primary_provider = config.get('PRIMARY_CMS_PROVIDER', 'filevine').lower()
        self.adapters = {}
        
        # Initialize all configured adapters
        self._initialize_adapters()
    
    def _initialize_adapters(self):
        """Initialize all configured CMS adapters"""
        for provider_name, adapter_class in self.ADAPTERS.items():
            try:
                # Check if configuration exists for this provider
                if self._has_provider_config(provider_name):
                    logger.info(f"Initializing {provider_name} adapter")
                    self.adapters[provider_name] = adapter_class(self.config)
                    logger.info(f"Successfully initialized {provider_name} adapter")
                else:
                    logger.debug(f"No configuration found for {provider_name}, skipping")
            except Exception as e:
                logger.error(f"Failed to initialize {provider_name} adapter: {str(e)}")
    
    def _has_provider_config(self, provider_name: str) -> bool:
        """Check if configuration exists for a provider"""
        config_keys = {
            'filevine': ['FILEVINE_API_KEY', 'FILEVINE_ORG_ID', 'FILEVINE_USER_ID'],
            'clio': ['CLIO_ACCESS_TOKEN'],
            'litify': ['LITIFY_API_KEY', 'LITIFY_ORG_ID']
        }
        
        required_keys = config_keys.get(provider_name, [])
        return all(self.config.get(key) for key in required_keys)
    
    def get_adapter(self, provider_name: str = None) -> BaseCMSAdapter:
        """Get a specific CMS adapter"""
        if provider_name is None:
            provider_name = self.primary_provider
        
        provider_name = provider_name.lower()
        
        if provider_name not in self.adapters:
            raise ValueError(f"CMS provider '{provider_name}' not configured or not available")
        
        return self.adapters[provider_name]
    
    def get_primary_adapter(self) -> BaseCMSAdapter:
        """Get the primary CMS adapter"""
        return self.get_adapter(self.primary_provider)
    
    def get_available_providers(self) -> List[str]:
        """Get list of available CMS providers"""
        return list(self.adapters.keys())
    
    def test_all_connections(self) -> Dict[str, Dict]:
        """Test connections to all configured CMS providers"""
        results = {}
        
        for provider_name, adapter in self.adapters.items():
            try:
                result = adapter.test_connection()
                results[provider_name] = result
            except Exception as e:
                results[provider_name] = {
                    'success': False,
                    'error': str(e),
                    'provider': provider_name
                }
        
        return results
    
    def get_provider_features(self, provider_name: str = None) -> Dict:
        """Get supported features for a provider"""
        adapter = self.get_adapter(provider_name)
        return adapter.get_provider_features()
    
    def get_all_provider_features(self) -> Dict[str, Dict]:
        """Get supported features for all providers"""
        features = {}
        
        for provider_name, adapter in self.adapters.items():
            features[provider_name] = adapter.get_provider_features()
        
        return features
    
    # Pass-through methods to primary adapter
    def get_projects(self, provider_name: str = None, limit: int = 50, offset: int = 0) -> List[Dict]:
        """Get projects from specified provider"""
        adapter = self.get_adapter(provider_name)
        return adapter.get_projects(limit, offset)
    
    def get_project(self, project_id: str, provider_name: str = None) -> Dict:
        """Get project details from specified provider"""
        adapter = self.get_adapter(provider_name)
        return adapter.get_project(project_id)
    
    def create_note(self, note_data: Dict, provider_name: str = None) -> Dict:
        """Create note in specified provider"""
        adapter = self.get_adapter(provider_name)
        return adapter.create_note(note_data)
    
    def create_contact(self, contact_data: Dict, provider_name: str = None) -> Dict:
        """Create contact in specified provider"""
        adapter = self.get_adapter(provider_name)
        return adapter.create_contact(contact_data)
    
    def create_task(self, task_data: Dict, provider_name: str = None) -> Dict:
        """Create task in specified provider"""
        adapter = self.get_adapter(provider_name)
        return adapter.create_task(task_data)
    
    def create_appointment(self, appointment_data: Dict, provider_name: str = None) -> Dict:
        """Create appointment in specified provider"""
        adapter = self.get_adapter(provider_name)
        return adapter.create_appointment(appointment_data)
    
    def create_deadline(self, deadline_data: Dict, provider_name: str = None) -> Dict:
        """Create deadline in specified provider"""
        adapter = self.get_adapter(provider_name)
        return adapter.create_deadline(deadline_data)
    
    def add_project_activity(self, project_id: str, activity_data: Dict, provider_name: str = None) -> Dict:
        """Add activity to project in specified provider"""
        adapter = self.get_adapter(provider_name)
        return adapter.add_project_activity(project_id, activity_data)
    
    def create_document_folder(self, project_id: str, folder_name: str, provider_name: str = None) -> Dict:
        """Create document folder in specified provider"""
        adapter = self.get_adapter(provider_name)
        return adapter.create_document_folder(project_id, folder_name)
    
    def find_contact_by_email(self, email: str, provider_name: str = None) -> Optional[Dict]:
        """Find contact by email in specified provider"""
        adapter = self.get_adapter(provider_name)
        return adapter.find_contact_by_email(email)
    
    def find_contact_by_name(self, name: str, provider_name: str = None) -> Optional[Dict]:
        """Find contact by name in specified provider"""
        adapter = self.get_adapter(provider_name)
        return adapter.find_contact_by_name(name)
    
    def get_or_create_contact(self, contact_info: Dict, provider_name: str = None) -> Dict:
        """Get or create contact in specified provider"""
        adapter = self.get_adapter(provider_name)
        return adapter.get_or_create_contact(contact_info)
    
    def get_project_contacts(self, project_id: str, provider_name: str = None) -> List[Dict]:
        """Get project contacts from specified provider"""
        adapter = self.get_adapter(provider_name)
        return adapter.get_project_contacts(project_id)
    
    def get_project_tasks(self, project_id: str, provider_name: str = None, limit: int = 50) -> List[Dict]:
        """Get project tasks from specified provider"""
        adapter = self.get_adapter(provider_name)
        return adapter.get_project_tasks(project_id, limit)
    
    def get_project_deadlines(self, project_id: str, provider_name: str = None, limit: int = 50) -> List[Dict]:
        """Get project deadlines from specified provider"""
        adapter = self.get_adapter(provider_name)
        return adapter.get_project_deadlines(project_id, limit)
    
    def get_project_activity(self, project_id: str, provider_name: str = None, limit: int = 50) -> List[Dict]:
        """Get project activity from specified provider"""
        adapter = self.get_adapter(provider_name)
        return adapter.get_project_activity(project_id, limit)
    
    # Multi-provider operations
    def sync_contact_across_providers(self, contact_data: Dict, target_providers: List[str] = None) -> Dict[str, Dict]:
        """Sync contact across multiple providers"""
        if target_providers is None:
            target_providers = self.get_available_providers()
        
        results = {}
        
        for provider_name in target_providers:
            try:
                adapter = self.get_adapter(provider_name)
                result = adapter.get_or_create_contact(contact_data)
                results[provider_name] = {'success': True, 'data': result}
            except Exception as e:
                results[provider_name] = {'success': False, 'error': str(e)}
        
        return results
    
    def create_meeting_items_across_providers(self, meeting_data: Dict, target_providers: List[str] = None) -> Dict[str, Dict]:
        """Create meeting-related items across multiple providers"""
        if target_providers is None:
            target_providers = self.get_available_providers()
        
        results = {}
        
        for provider_name in target_providers:
            try:
                adapter = self.get_adapter(provider_name)
                provider_results = {
                    'note': None,
                    'tasks': [],
                    'deadlines': [],
                    'contacts': [],
                    'activity': None
                }
                
                project_id = meeting_data.get('project_id')
                
                # Create note
                if meeting_data.get('note_data'):
                    provider_results['note'] = adapter.create_note(meeting_data['note_data'])
                
                # Create tasks
                for task_data in meeting_data.get('tasks', []):
                    task_data['projectId'] = project_id
                    provider_results['tasks'].append(adapter.create_task(task_data))
                
                # Create deadlines
                for deadline_data in meeting_data.get('deadlines', []):
                    deadline_data['projectId'] = project_id
                    provider_results['deadlines'].append(adapter.create_deadline(deadline_data))
                
                # Create contacts
                for contact_data in meeting_data.get('contacts', []):
                    provider_results['contacts'].append(adapter.get_or_create_contact(contact_data))
                
                # Add project activity
                if meeting_data.get('activity_data'):
                    provider_results['activity'] = adapter.add_project_activity(
                        project_id, meeting_data['activity_data']
                    )
                
                results[provider_name] = {'success': True, 'data': provider_results}
                
            except Exception as e:
                results[provider_name] = {'success': False, 'error': str(e)}
        
        return results
    
    def get_provider_statistics(self) -> Dict[str, Dict]:
        """Get statistics for all providers"""
        stats = {}
        
        for provider_name, adapter in self.adapters.items():
            try:
                # Get basic stats
                provider_stats = {
                    'provider': provider_name,
                    'connected': True,
                    'features': adapter.get_provider_features(),
                    'projects_count': 0,
                    'error': None
                }
                
                # Try to get project count
                try:
                    projects = adapter.get_projects(limit=1)
                    provider_stats['projects_count'] = len(projects)
                except Exception as e:
                    provider_stats['error'] = f"Could not fetch projects: {str(e)}"
                
                stats[provider_name] = provider_stats
                
            except Exception as e:
                stats[provider_name] = {
                    'provider': provider_name,
                    'connected': False,
                    'error': str(e)
                }
        
        return stats
    
    def add_provider(self, provider_name: str, adapter_class: Type[BaseCMSAdapter], config: Dict = None):
        """Add a new CMS provider at runtime"""
        provider_name = provider_name.lower()
        
        if provider_name in self.ADAPTERS:
            raise ValueError(f"Provider '{provider_name}' already exists")
        
        # Register the adapter class
        self.ADAPTERS[provider_name] = adapter_class
        
        # Initialize the adapter if config is provided
        if config:
            try:
                self.adapters[provider_name] = adapter_class(config)
                logger.info(f"Successfully added and initialized {provider_name} provider")
            except Exception as e:
                logger.error(f"Failed to initialize {provider_name} provider: {str(e)}")
                raise
        else:
            logger.info(f"Added {provider_name} provider (not initialized)")
    
    def remove_provider(self, provider_name: str):
        """Remove a CMS provider"""
        provider_name = provider_name.lower()
        
        if provider_name == self.primary_provider:
            raise ValueError("Cannot remove the primary provider")
        
        if provider_name in self.adapters:
            del self.adapters[provider_name]
        
        if provider_name in self.ADAPTERS:
            del self.ADAPTERS[provider_name]
        
        logger.info(f"Removed {provider_name} provider")
    
    def set_primary_provider(self, provider_name: str):
        """Set the primary CMS provider"""
        provider_name = provider_name.lower()
        
        if provider_name not in self.adapters:
            raise ValueError(f"Provider '{provider_name}' not available")
        
        self.primary_provider = provider_name
        logger.info(f"Set primary provider to {provider_name}")
    
    def get_provider_info(self) -> Dict:
        """Get information about all providers"""
        return {
            'primary_provider': self.primary_provider,
            'available_providers': self.get_available_providers(),
            'provider_features': self.get_all_provider_features(),
            'provider_stats': self.get_provider_statistics()
        } 