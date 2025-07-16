import logging
import uuid
from typing import Dict, List, Optional, Any
from datetime import datetime
import json
import os
from services.gemini_service import GeminiService
from services.cms_manager import CMSManager

logger = logging.getLogger(__name__)

class MeetingProcessor:
    """Main service for processing meetings and integrating with legal CMS systems"""
    
    def __init__(self, gemini_service: GeminiService, cms_manager: CMSManager):
        self.gemini_service = gemini_service
        self.cms_manager = cms_manager
        self.processing_results = {}  # In-memory storage for demo (use database in production)
    
    def process_meeting(self, filepath: str, project_id: str, meeting_title: str,
                       meeting_date: str = None, participants: str = "") -> Dict:
        """Process meeting recording and integrate with FileVine"""
        result_id = str(uuid.uuid4())
        
        try:
            logger.info(f"Starting meeting processing for project {project_id}")
            
            # Step 1: Analyze audio with Gemini
            logger.info("Step 1: Analyzing audio with Gemini")
            additional_context = self._build_context(project_id, meeting_title, meeting_date, participants)
            analysis = self.gemini_service.transcribe_and_analyze_audio(filepath, additional_context)
            
            # Step 2: Process and integrate with CMS
            logger.info("Step 2: Integrating with CMS")
            integration_result = self._integrate_with_cms(
                analysis, project_id, meeting_title, meeting_date
            )
            
            # Step 3: Create comprehensive result
            result = {
                'success': True,
                'result_id': result_id,
                'project_id': project_id,
                'meeting_title': meeting_title,
                'meeting_date': meeting_date or datetime.now().strftime('%Y-%m-%d'),
                'processed_at': datetime.now().isoformat(),
                'analysis': analysis,
                'integration_result': integration_result,
                'file_path': filepath
            }
            
            # Store result
            self.processing_results[result_id] = result
            
            logger.info(f"Meeting processing completed successfully for {result_id}")
            return {'success': True, 'result_id': result_id}
            
        except Exception as e:
            error_msg = f"Error processing meeting: {str(e)}"
            logger.error(error_msg)
            
            # Store error result
            error_result = {
                'success': False,
                'result_id': result_id,
                'error': error_msg,
                'processed_at': datetime.now().isoformat(),
                'file_path': filepath
            }
            self.processing_results[result_id] = error_result
            
            return {'success': False, 'result_id': result_id, 'error': error_msg}
    
    def process_transcript(self, transcript: str, project_id: str, meeting_title: str,
                          meeting_date: str = None, participants: str = "") -> Dict:
        """Process existing transcript and integrate with FileVine"""
        result_id = str(uuid.uuid4())
        
        try:
            logger.info(f"Starting transcript processing for project {project_id}")
            
            # Step 1: Analyze transcript with Gemini
            logger.info("Step 1: Analyzing transcript with Gemini")
            additional_context = self._build_context(project_id, meeting_title, meeting_date, participants)
            analysis = self.gemini_service.analyze_transcript(transcript, additional_context)
            
            # Step 2: Process and integrate with CMS
            logger.info("Step 2: Integrating with CMS")
            integration_result = self._integrate_with_cms(
                analysis, project_id, meeting_title, meeting_date
            )
            
            # Step 3: Create comprehensive result
            result = {
                'success': True,
                'result_id': result_id,
                'project_id': project_id,
                'meeting_title': meeting_title,
                'meeting_date': meeting_date or datetime.now().strftime('%Y-%m-%d'),
                'processed_at': datetime.now().isoformat(),
                'analysis': analysis,
                'integration_result': integration_result,
                'transcript': transcript
            }
            
            # Store result
            self.processing_results[result_id] = result
            
            logger.info(f"Transcript processing completed successfully for {result_id}")
            return result
            
        except Exception as e:
            error_msg = f"Error processing transcript: {str(e)}"
            logger.error(error_msg)
            
            # Store error result
            error_result = {
                'success': False,
                'result_id': result_id,
                'error': error_msg,
                'processed_at': datetime.now().isoformat(),
                'transcript': transcript
            }
            self.processing_results[result_id] = error_result
            
            return error_result
    
    def _build_context(self, project_id: str, meeting_title: str, 
                      meeting_date: str = None, participants: str = "") -> str:
        """Build additional context for Gemini analysis"""
        context = f"""
Additional Meeting Context:
- Project ID: {project_id}
- Meeting Title: {meeting_title}
- Meeting Date: {meeting_date or 'Not specified'}
- Known Participants: {participants or 'Not specified'}

Please use this context to enhance your analysis and ensure accuracy in extracting relevant information.
"""
        
        # Try to get project details from CMS
        try:
            project = self.cms_manager.get_project(project_id)
            if project:
                context += f"""
Project Details:
- Project Name: {project.get('name', project.get('display_number', 'Unknown'))}
- Project Type: {project.get('projectType', project.get('practice_area', 'Unknown'))}
- Client: {project.get('client', {}).get('name', 'Unknown')}
- Status: {project.get('status', 'Unknown')}
"""
        except Exception as e:
            logger.warning(f"Could not fetch project details: {str(e)}")
        
        return context
    
    def _integrate_with_cms(self, analysis: Dict, project_id: str, 
                               meeting_title: str, meeting_date: str = None) -> Dict:
        """Integrate analysis results with CMS"""
        integration_result = {
            'created_items': [],
            'updated_items': [],
            'errors': []
        }
        
        try:
            # Phase 1: MVP Integration
            logger.info("Phase 1: MVP Integration")
            
            # 1. Create meeting note
            note_result = self._create_meeting_note(analysis, project_id, meeting_title, meeting_date)
            if note_result:
                integration_result['created_items'].append({
                    'type': 'note',
                    'id': note_result.get('id'),
                    'title': note_result.get('title')
                })
            
            # 2. Process participants and contacts
            contact_results = self._process_participants(analysis.get('participants', []))
            integration_result['created_items'].extend(contact_results)
            
            # 3. Create action item tasks
            task_results = self._create_action_item_tasks(
                analysis.get('action_items', []), project_id, meeting_title
            )
            integration_result['created_items'].extend(task_results)
            
            # Phase 2: Core Features Integration
            logger.info("Phase 2: Core Features Integration")
            
            # 4. Add to project activity
            activity_result = self._add_to_project_activity(analysis, project_id, meeting_title)
            if activity_result:
                integration_result['created_items'].append({
                    'type': 'activity',
                    'id': activity_result.get('id'),
                    'title': f"Meeting: {meeting_title}"
                })
            
            # 5. Create meeting folder and documents
            folder_result = self._create_meeting_folder(project_id, meeting_title)
            if folder_result:
                integration_result['created_items'].append({
                    'type': 'folder',
                    'id': folder_result.get('id'),
                    'name': folder_result.get('name')
                })
            
            # 6. Create deadlines
            deadline_results = self._create_deadlines(
                analysis.get('deadlines', []), project_id, meeting_title
            )
            integration_result['created_items'].extend(deadline_results)
            
            # 7. Create follow-up appointment if needed
            appointment_result = self._create_follow_up_appointment(
                analysis.get('next_meeting', {}), project_id
            )
            if appointment_result:
                integration_result['created_items'].append({
                    'type': 'appointment',
                    'id': appointment_result.get('id'),
                    'title': appointment_result.get('title')
                })
            
            logger.info(f"Integration completed: {len(integration_result['created_items'])} items created")
            
        except Exception as e:
            error_msg = f"Error during CMS integration: {str(e)}"
            logger.error(error_msg)
            integration_result['errors'].append(error_msg)
        
        return integration_result
    
    def _create_meeting_note(self, analysis: Dict, project_id: str, 
                           meeting_title: str, meeting_date: str = None) -> Optional[Dict]:
        """Create comprehensive meeting note in CMS"""
        try:
            # Format note content
            note_content = self.gemini_service.format_for_cms_note(analysis)
            
            # Create note
            note_data = {
                'projectId': project_id,
                'title': f"Meeting: {meeting_title}",
                'content': note_content,
                'noteType': 'Meeting',
                'isPrivate': False,
                'hashtags': ['#meeting', '#ai-summary', '#transcript'],
                'createdDate': meeting_date or datetime.now().strftime('%Y-%m-%d')
            }
            
            return self.cms_manager.create_note(note_data)
            
        except Exception as e:
            logger.error(f"Error creating meeting note: {str(e)}")
            return None
    
    def _process_participants(self, participants: List[Dict]) -> List[Dict]:
        """Process participants and create/update contacts"""
        contact_results = []
        
        for participant in participants:
            try:
                # Extract contact info for CMS
                contact_info = self.gemini_service.extract_contact_info(participant)
                
                # Get or create contact
                contact = self.cms_manager.get_or_create_contact(contact_info)
                
                contact_results.append({
                    'type': 'contact',
                    'id': contact.get('id'),
                    'name': contact.get('firstName', '') + ' ' + contact.get('lastName', ''),
                    'action': 'created' if contact.get('isNew') else 'updated'
                })
                
            except Exception as e:
                logger.error(f"Error processing participant {participant.get('name', 'Unknown')}: {str(e)}")
        
        return contact_results
    
    def _create_action_item_tasks(self, action_items: List[Dict], project_id: str, 
                                meeting_title: str) -> List[Dict]:
        """Create tasks for action items"""
        task_results = []
        
        for item in action_items:
            try:
                # Find assignee contact
                assignee_contact = None
                if item.get('assignee'):
                    assignee_contact = self.cms_manager.find_contact_by_name(item['assignee'])
                
                # Create task
                task_data = {
                    'projectId': project_id,
                    'title': item.get('description', ''),
                    'description': f"Action item from meeting: {meeting_title}",
                    'dueDate': item.get('due_date'),
                    'assignedTo': assignee_contact.get('id') if assignee_contact else None,
                    'priority': item.get('priority', 'normal'),
                    'status': 'pending',
                    'category': item.get('category', 'Meeting Action Item'),
                    'hashtags': ['#meeting', '#action-item', '#ai-generated']
                }
                
                task = self.cms_manager.create_task(task_data)
                
                task_results.append({
                    'type': 'task',
                    'id': task.get('id'),
                    'title': task.get('title'),
                    'assignee': item.get('assignee', 'Unassigned'),
                    'priority': item.get('priority', 'normal')
                })
                
            except Exception as e:
                logger.error(f"Error creating task for action item: {str(e)}")
        
        return task_results
    
    def _add_to_project_activity(self, analysis: Dict, project_id: str, 
                               meeting_title: str) -> Optional[Dict]:
        """Add meeting to project activity feed"""
        try:
            activity_data = {
                'type': 'meeting',
                'title': f"Meeting: {meeting_title}",
                'description': analysis.get('summary', ''),
                'participants': [p.get('name', '') for p in analysis.get('participants', [])],
                'actionItems': len(analysis.get('action_items', [])),
                'deadlines': len(analysis.get('deadlines', [])),
                'hashtags': ['#meeting', '#ai-summary']
            }
            
            return self.cms_manager.add_project_activity(project_id, activity_data)
            
        except Exception as e:
            logger.error(f"Error adding to project activity: {str(e)}")
            return None
    
    def _create_meeting_folder(self, project_id: str, meeting_title: str) -> Optional[Dict]:
        """Create folder for meeting documents"""
        try:
            return self.cms_manager.create_document_folder(project_id, f"Meeting - {meeting_title}")
        except Exception as e:
            logger.error(f"Error creating meeting folder: {str(e)}")
            return None
    
    def _create_deadlines(self, deadlines: List[Dict], project_id: str, 
                        meeting_title: str) -> List[Dict]:
        """Create deadlines from meeting analysis"""
        deadline_results = []
        
        for deadline in deadlines:
            try:
                # Find assigned contact
                assigned_contact = None
                if deadline.get('assigned_to'):
                    assigned_contact = self.cms_manager.find_contact_by_name(deadline['assigned_to'])
                
                # Create deadline
                deadline_data = {
                    'projectId': project_id,
                    'title': deadline.get('title', ''),
                    'description': f"Deadline from meeting: {meeting_title}\n{deadline.get('description', '')}",
                    'dueDate': deadline.get('due_date'),
                    'assignedTo': assigned_contact.get('id') if assigned_contact else None,
                    'priority': deadline.get('priority', 'normal'),
                    'type': deadline.get('type', 'Meeting Deadline'),
                    'hashtags': ['#meeting', '#deadline', '#ai-generated']
                }
                
                created_deadline = self.cms_manager.create_deadline(deadline_data)
                
                deadline_results.append({
                    'type': 'deadline',
                    'id': created_deadline.get('id'),
                    'title': created_deadline.get('title'),
                    'due_date': deadline.get('due_date'),
                    'assigned_to': deadline.get('assigned_to', 'Unassigned'),
                    'priority': deadline.get('priority', 'normal')
                })
                
            except Exception as e:
                logger.error(f"Error creating deadline: {str(e)}")
        
        return deadline_results
    
    def _create_follow_up_appointment(self, next_meeting: Dict, project_id: str) -> Optional[Dict]:
        """Create follow-up appointment if scheduled"""
        try:
            if not next_meeting.get('scheduled'):
                return None
            
            appointment_data = {
                'projectId': project_id,
                'title': f"Follow-up: {next_meeting.get('purpose', 'Meeting')}",
                'description': f"Follow-up meeting scheduled from previous meeting analysis",
                'startDate': next_meeting.get('date'),
                'startTime': next_meeting.get('time', '09:00'),
                'duration': 60,  # Default 1 hour
                'participants': next_meeting.get('participants', []),
                'hashtags': ['#follow-up', '#meeting', '#ai-scheduled']
            }
            
            return self.cms_manager.create_appointment(appointment_data)
            
        except Exception as e:
            logger.error(f"Error creating follow-up appointment: {str(e)}")
            return None
    
    def get_result(self, result_id: str) -> Optional[Dict]:
        """Get processing result by ID"""
        return self.processing_results.get(result_id)
    
    def get_project_meetings(self, project_id: str) -> List[Dict]:
        """Get all meetings for a project"""
        project_meetings = []
        
        for result_id, result in self.processing_results.items():
            if result.get('project_id') == project_id and result.get('success'):
                meeting_summary = {
                    'result_id': result_id,
                    'meeting_title': result.get('meeting_title'),
                    'meeting_date': result.get('meeting_date'),
                    'processed_at': result.get('processed_at'),
                    'participants_count': len(result.get('analysis', {}).get('participants', [])),
                    'action_items_count': len(result.get('analysis', {}).get('action_items', [])),
                    'deadlines_count': len(result.get('analysis', {}).get('deadlines', [])),
                    'summary': result.get('analysis', {}).get('summary', '')[:200] + '...'
                }
                project_meetings.append(meeting_summary)
        
        # Sort by processed date (newest first)
        project_meetings.sort(key=lambda x: x['processed_at'], reverse=True)
        return project_meetings
    
    def get_meeting_analytics(self, project_id: str = None) -> Dict:
        """Get analytics for meetings"""
        analytics = {
            'total_meetings': 0,
            'total_action_items': 0,
            'total_deadlines': 0,
            'total_participants': 0,
            'meetings_by_month': {},
            'action_items_by_priority': {'urgent': 0, 'high': 0, 'medium': 0, 'low': 0},
            'deadlines_by_priority': {'urgent': 0, 'high': 0, 'medium': 0, 'low': 0},
            'most_active_participants': {}
        }
        
        for result_id, result in self.processing_results.items():
            if not result.get('success'):
                continue
            
            if project_id and result.get('project_id') != project_id:
                continue
            
            analytics['total_meetings'] += 1
            
            analysis = result.get('analysis', {})
            
            # Count action items and deadlines
            action_items = analysis.get('action_items', [])
            deadlines = analysis.get('deadlines', [])
            participants = analysis.get('participants', [])
            
            analytics['total_action_items'] += len(action_items)
            analytics['total_deadlines'] += len(deadlines)
            analytics['total_participants'] += len(participants)
            
            # Count by priority
            for item in action_items:
                priority = item.get('priority', 'medium')
                analytics['action_items_by_priority'][priority] += 1
            
            for deadline in deadlines:
                priority = deadline.get('priority', 'medium')
                analytics['deadlines_by_priority'][priority] += 1
            
            # Track participants
            for participant in participants:
                name = participant.get('name', 'Unknown')
                analytics['most_active_participants'][name] = analytics['most_active_participants'].get(name, 0) + 1
            
            # Group by month
            meeting_date = result.get('meeting_date', '')
            if meeting_date:
                try:
                    month_key = datetime.strptime(meeting_date, '%Y-%m-%d').strftime('%Y-%m')
                    analytics['meetings_by_month'][month_key] = analytics['meetings_by_month'].get(month_key, 0) + 1
                except ValueError:
                    pass
        
        # Sort most active participants
        analytics['most_active_participants'] = dict(
            sorted(analytics['most_active_participants'].items(), 
                  key=lambda x: x[1], reverse=True)[:10]
        )
        
        return analytics
    
    def export_meeting_data(self, project_id: str = None, format: str = 'json') -> str:
        """Export meeting data in various formats"""
        meetings_data = []
        
        for result_id, result in self.processing_results.items():
            if not result.get('success'):
                continue
            
            if project_id and result.get('project_id') != project_id:
                continue
            
            meetings_data.append({
                'result_id': result_id,
                'project_id': result.get('project_id'),
                'meeting_title': result.get('meeting_title'),
                'meeting_date': result.get('meeting_date'),
                'processed_at': result.get('processed_at'),
                'analysis': result.get('analysis', {}),
                'integration_result': result.get('integration_result', {})
            })
        
        if format == 'json':
            return json.dumps(meetings_data, indent=2)
        elif format == 'csv':
            # Convert to CSV format
            import csv
            import io
            
            output = io.StringIO()
            if meetings_data:
                writer = csv.DictWriter(output, fieldnames=meetings_data[0].keys())
                writer.writeheader()
                writer.writerows(meetings_data)
            
            return output.getvalue()
        else:
            return json.dumps(meetings_data, indent=2)
    
    def cleanup_old_results(self, days_old: int = 30):
        """Clean up old processing results"""
        cutoff_date = datetime.now().timestamp() - (days_old * 24 * 60 * 60)
        
        to_remove = []
        for result_id, result in self.processing_results.items():
            try:
                processed_at = datetime.fromisoformat(result.get('processed_at', ''))
                if processed_at.timestamp() < cutoff_date:
                    to_remove.append(result_id)
            except ValueError:
                continue
        
        for result_id in to_remove:
            del self.processing_results[result_id]
            
        logger.info(f"Cleaned up {len(to_remove)} old results")
        return len(to_remove) 