import base64
import os
import logging
from typing import Dict, List, Optional, Any
import json
from datetime import datetime, timedelta
from google import genai
from google.genai import types
from config import Config

logger = logging.getLogger(__name__)

class GeminiService:
    """Service class for Gemini AI integration"""
    
    def __init__(self):
        self.api_key = Config.GEMINI_API_KEY
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY is required")
        
        self.client = genai.Client(api_key=self.api_key)
        self.model = "gemini-2.5-pro"
    
    def transcribe_and_analyze_audio(self, audio_file_path: str, additional_context: str = "") -> Dict:
        """Transcribe audio file and analyze for legal meeting content"""
        try:
            # Read audio file
            with open(audio_file_path, 'rb') as file:
                audio_data = file.read()
            
            # Encode to base64
            audio_base64 = base64.b64encode(audio_data).decode('utf-8')
            
            # Determine MIME type
            mime_type = self._get_mime_type(audio_file_path)
            
            # Create prompt for legal meeting analysis
            prompt = self._create_legal_meeting_prompt(additional_context)
            
            contents = [
                types.Content(
                    role="user",
                    parts=[
                        types.Part.from_bytes(
                            mime_type=mime_type,
                            data=base64.b64decode(audio_base64)
                        ),
                        types.Part.from_text(text=prompt)
                    ]
                )
            ]
            
            # Generate response
            response = self._generate_content(contents)
            
            # Parse structured response
            return self._parse_legal_meeting_response(response)
            
        except Exception as e:
            logger.error(f"Error in transcribe_and_analyze_audio: {str(e)}")
            raise
    
    def analyze_transcript(self, transcript: str, additional_context: str = "") -> Dict:
        """Analyze existing transcript for legal meeting content"""
        try:
            prompt = self._create_legal_meeting_prompt(additional_context)
            full_prompt = f"{prompt}\n\nTranscript to analyze:\n{transcript}"
            
            contents = [
                types.Content(
                    role="user",
                    parts=[types.Part.from_text(text=full_prompt)]
                )
            ]
            
            response = self._generate_content(contents)
            return self._parse_legal_meeting_response(response)
            
        except Exception as e:
            logger.error(f"Error in analyze_transcript: {str(e)}")
            raise
    
    def _generate_content(self, contents: List[types.Content]) -> str:
        """Generate content using Gemini API"""
        try:
            tools = [types.Tool(googleSearch=types.GoogleSearch())]
            
            config = types.GenerateContentConfig(
                thinking_config=types.ThinkingConfig(thinking_budget=-1),
                tools=tools,
                response_mime_type="application/json",
                temperature=0.1  # Low temperature for consistent structured output
            )
            
            response_text = ""
            for chunk in self.client.models.generate_content_stream(
                model=self.model,
                contents=contents,
                config=config
            ):
                response_text += chunk.text
            
            return response_text
            
        except Exception as e:
            logger.error(f"Error generating content: {str(e)}")
            raise
    
    def _create_legal_meeting_prompt(self, additional_context: str = "") -> str:
        """Create comprehensive prompt for legal meeting analysis"""
        prompt = f"""
You are an AI assistant specialized in analyzing legal meetings for law firms. Please transcribe the audio (if provided) and then analyze the content to extract structured information for case management integration.

{additional_context}

Please provide your response in the following JSON format:

{{
    "transcript": "Full verbatim transcript of the meeting",
    "summary": "Concise summary of the meeting covering key points, decisions, and outcomes",
    "meeting_info": {{
        "meeting_type": "Type of meeting (e.g., client consultation, case strategy, deposition prep, settlement discussion)",
        "duration_estimate": "Estimated duration in minutes",
        "urgency_level": "low/medium/high",
        "legal_areas": ["Practice areas discussed (e.g., personal injury, corporate law, litigation)"]
    }},
    "participants": [
        {{
            "name": "Full name of participant",
            "role": "Role in meeting (e.g., attorney, client, witness, expert)",
            "email": "Email address if mentioned",
            "phone": "Phone number if mentioned",
            "company": "Company/organization if mentioned"
        }}
    ],
    "action_items": [
        {{
            "description": "Specific action item description",
            "assignee": "Person responsible (full name)",
            "due_date": "Due date in YYYY-MM-DD format if mentioned",
            "priority": "low/medium/high/urgent",
            "category": "Type of action (e.g., research, filing, client communication, document preparation)"
        }}
    ],
    "deadlines": [
        {{
            "title": "Deadline description",
            "due_date": "Date in YYYY-MM-DD format",
            "type": "Type of deadline (e.g., court filing, statute of limitations, discovery)",
            "assigned_to": "Person responsible",
            "priority": "low/medium/high/urgent",
            "description": "Additional details about the deadline"
        }}
    ],
    "key_decisions": [
        {{
            "decision": "What was decided",
            "rationale": "Why this decision was made",
            "impact": "Potential impact on the case",
            "who_decided": "Who made the decision"
        }}
    ],
    "case_developments": [
        {{
            "development": "New case development or information",
            "impact": "How this affects the case",
            "next_steps": "What needs to be done as a result"
        }}
    ],
    "documents_mentioned": [
        {{
            "document_name": "Name of document",
            "document_type": "Type (e.g., contract, pleading, evidence, correspondence)",
            "status": "Current status (e.g., needs review, needs drafting, filed)",
            "priority": "low/medium/high/urgent"
        }}
    ],
    "financial_matters": [
        {{
            "description": "Financial matter discussed",
            "amount": "Amount if mentioned",
            "type": "Type (e.g., settlement offer, billing, expenses, damages)",
            "action_required": "Any action needed"
        }}
    ],
    "legal_issues": [
        {{
            "issue": "Legal issue or question raised",
            "status": "Current status (e.g., needs research, resolved, pending)",
            "priority": "low/medium/high/urgent",
            "research_needed": "What research is required"
        }}
    ],
    "next_meeting": {{
        "scheduled": true/false,
        "date": "Date if scheduled (YYYY-MM-DD)",
        "time": "Time if scheduled",
        "purpose": "Purpose of next meeting",
        "participants": ["List of planned participants"]
    }},
    "client_instructions": [
        {{
            "instruction": "Specific instruction for client",
            "deadline": "When client should complete this",
            "importance": "Why this is important"
        }}
    ],
    "risk_factors": [
        {{
            "risk": "Potential risk identified",
            "severity": "low/medium/high/critical",
            "mitigation": "How to mitigate this risk"
        }}
    ],
    "billing_notes": [
        {{
            "activity": "Billable activity",
            "time_spent": "Time in hours/minutes",
            "rate": "Billing rate if mentioned",
            "description": "Description of work performed"
        }}
    ],
    "follow_up_communications": [
        {{
            "recipient": "Who to contact",
            "method": "How to contact (email, phone, letter)",
            "purpose": "Purpose of communication",
            "deadline": "When to make contact",
            "template_needed": "Whether a template/form is needed"
        }}
    ]
}}

Important guidelines:
1. Be thorough and accurate in transcription
2. Extract all actionable items with specific assignees when possible
3. Identify all deadlines and dates mentioned
4. Preserve legal terminology and case-specific details
5. Flag any privileged or sensitive information
6. Include participant contact information when mentioned
7. Categorize action items by type and priority
8. Note any statute of limitations or court deadlines
9. Identify billing opportunities and time tracking
10. Extract client instructions and next steps clearly

If audio is provided, transcribe it completely first, then analyze. If only transcript is provided, analyze the existing text.
"""
        return prompt
    
    def _parse_legal_meeting_response(self, response: str) -> Dict:
        """Parse Gemini response into structured format"""
        try:
            # Try to parse as JSON first
            parsed = json.loads(response)
            
            # Validate and clean the response
            return self._validate_and_clean_response(parsed)
            
        except json.JSONDecodeError:
            # If JSON parsing fails, try to extract JSON from text
            try:
                # Find JSON block in response
                json_start = response.find('{')
                json_end = response.rfind('}') + 1
                
                if json_start != -1 and json_end != -1:
                    json_str = response[json_start:json_end]
                    parsed = json.loads(json_str)
                    return self._validate_and_clean_response(parsed)
                else:
                    # Fallback: create basic structure with raw response
                    return {
                        'transcript': response,
                        'summary': 'Unable to parse structured response',
                        'action_items': [],
                        'participants': [],
                        'deadlines': [],
                        'raw_response': response
                    }
                    
            except Exception as e:
                logger.error(f"Error parsing response: {str(e)}")
                return {
                    'transcript': response,
                    'summary': 'Error parsing response',
                    'action_items': [],
                    'participants': [],
                    'deadlines': [],
                    'error': str(e)
                }
    
    def _validate_and_clean_response(self, parsed: Dict) -> Dict:
        """Validate and clean parsed response"""
        # Ensure required fields exist
        required_fields = ['transcript', 'summary', 'action_items', 'participants', 'deadlines']
        for field in required_fields:
            if field not in parsed:
                parsed[field] = [] if field in ['action_items', 'participants', 'deadlines'] else ''
        
        # Clean and validate action items
        if 'action_items' in parsed:
            cleaned_items = []
            for item in parsed['action_items']:
                if isinstance(item, dict) and 'description' in item:
                    cleaned_item = {
                        'description': item.get('description', ''),
                        'assignee': item.get('assignee', ''),
                        'due_date': self._parse_date(item.get('due_date')),
                        'priority': self._normalize_priority(item.get('priority', 'normal')),
                        'category': item.get('category', '')
                    }
                    cleaned_items.append(cleaned_item)
            parsed['action_items'] = cleaned_items
        
        # Clean and validate deadlines
        if 'deadlines' in parsed:
            cleaned_deadlines = []
            for deadline in parsed['deadlines']:
                if isinstance(deadline, dict) and 'title' in deadline:
                    cleaned_deadline = {
                        'title': deadline.get('title', ''),
                        'due_date': self._parse_date(deadline.get('due_date')),
                        'type': deadline.get('type', ''),
                        'assigned_to': deadline.get('assigned_to', ''),
                        'priority': self._normalize_priority(deadline.get('priority', 'normal')),
                        'description': deadline.get('description', '')
                    }
                    cleaned_deadlines.append(cleaned_deadline)
            parsed['deadlines'] = cleaned_deadlines
        
        # Clean and validate participants
        if 'participants' in parsed:
            cleaned_participants = []
            for participant in parsed['participants']:
                if isinstance(participant, dict) and 'name' in participant:
                    cleaned_participant = {
                        'name': participant.get('name', ''),
                        'role': participant.get('role', ''),
                        'email': participant.get('email', ''),
                        'phone': participant.get('phone', ''),
                        'company': participant.get('company', '')
                    }
                    cleaned_participants.append(cleaned_participant)
            parsed['participants'] = cleaned_participants
        
        return parsed
    
    def _parse_date(self, date_str: str) -> Optional[str]:
        """Parse and validate date string"""
        if not date_str:
            return None
        
        try:
            # Try to parse various date formats
            formats = ['%Y-%m-%d', '%m/%d/%Y', '%m-%d-%Y', '%Y/%m/%d']
            for fmt in formats:
                try:
                    parsed_date = datetime.strptime(date_str, fmt)
                    return parsed_date.strftime('%Y-%m-%d')
                except ValueError:
                    continue
            
            # If no format worked, return original string
            return date_str
        except Exception:
            return date_str
    
    def _normalize_priority(self, priority: str) -> str:
        """Normalize priority values"""
        if not priority:
            return 'normal'
        
        priority_lower = priority.lower()
        if priority_lower in ['urgent', 'high', 'medium', 'low']:
            return priority_lower
        
        # Map common variations
        priority_map = {
            'critical': 'urgent',
            'important': 'high',
            'normal': 'medium',
            'minor': 'low'
        }
        
        return priority_map.get(priority_lower, 'normal')
    
    def _get_mime_type(self, file_path: str) -> str:
        """Get MIME type from file extension"""
        extension = file_path.lower().split('.')[-1]
        
        mime_types = {
            'mp3': 'audio/mpeg',
            'wav': 'audio/wav',
            'm4a': 'audio/m4a',
            'ogg': 'audio/ogg',
            'webm': 'audio/webm',
            'flac': 'audio/flac',
            'aac': 'audio/aac'
        }
        
        return mime_types.get(extension, 'audio/mpeg')
    
    def extract_contact_info(self, participant_data: Dict) -> Dict:
        """Extract and format contact information for FileVine"""
        name_parts = participant_data.get('name', '').split(' ')
        
        return {
            'firstName': name_parts[0] if name_parts else '',
            'lastName': ' '.join(name_parts[1:]) if len(name_parts) > 1 else '',
            'email': participant_data.get('email', ''),
            'phone': participant_data.get('phone', ''),
            'company': participant_data.get('company', ''),
            'role': participant_data.get('role', ''),
            'personTypes': self._map_role_to_person_types(participant_data.get('role', ''))
        }
    
    def _map_role_to_person_types(self, role: str) -> List[str]:
        """Map participant role to FileVine person types"""
        role_lower = role.lower()
        
        role_mappings = {
            'client': ['Client'],
            'attorney': ['Attorney'],
            'lawyer': ['Attorney'],
            'witness': ['Witness'],
            'expert': ['Expert'],
            'adjuster': ['Adjuster'],
            'defendant': ['Defendant'],
            'plaintiff': ['Plaintiff'],
            'judge': ['Judge'],
            'court': ['Court'],
            'insurance': ['Insurance Company'],
            'medical': ['Medical Provider'],
            'doctor': ['Medical Provider'],
            'paralegal': ['Paralegal'],
            'investigator': ['Investigator']
        }
        
        for key, person_types in role_mappings.items():
            if key in role_lower:
                return person_types
        
        return ['Contact']  # Default person type
    
    def format_for_cms_note(self, analysis: Dict) -> str:
        """Format analysis results for CMS note"""
        note_content = f"""
# Meeting Analysis - {datetime.now().strftime('%Y-%m-%d %H:%M')}

## Meeting Summary
{analysis.get('summary', 'No summary available')}

## Meeting Information
"""
        
        meeting_info = analysis.get('meeting_info', {})
        if meeting_info:
            note_content += f"- **Type**: {meeting_info.get('meeting_type', 'N/A')}\n"
            note_content += f"- **Duration**: {meeting_info.get('duration_estimate', 'N/A')} minutes\n"
            note_content += f"- **Urgency**: {meeting_info.get('urgency_level', 'N/A')}\n"
            note_content += f"- **Legal Areas**: {', '.join(meeting_info.get('legal_areas', []))}\n"
        
        # Add participants
        participants = analysis.get('participants', [])
        if participants:
            note_content += "\n## Participants\n"
            for participant in participants:
                note_content += f"- **{participant.get('name', 'Unknown')}** ({participant.get('role', 'N/A')})\n"
                if participant.get('email'):
                    note_content += f"  - Email: {participant['email']}\n"
                if participant.get('phone'):
                    note_content += f"  - Phone: {participant['phone']}\n"
        
        # Add action items
        action_items = analysis.get('action_items', [])
        if action_items:
            note_content += "\n## Action Items\n"
            for item in action_items:
                note_content += f"- **{item.get('assignee', 'Unassigned')}**: {item.get('description', '')}"
                if item.get('due_date'):
                    note_content += f" (Due: {item['due_date']})"
                if item.get('priority'):
                    note_content += f" [Priority: {item['priority']}]"
                note_content += "\n"
        
        # Add deadlines
        deadlines = analysis.get('deadlines', [])
        if deadlines:
            note_content += "\n## Deadlines\n"
            for deadline in deadlines:
                note_content += f"- **{deadline.get('title', '')}**: {deadline.get('due_date', '')}"
                if deadline.get('assigned_to'):
                    note_content += f" (Assigned to: {deadline['assigned_to']})"
                note_content += "\n"
        
        # Add key decisions
        decisions = analysis.get('key_decisions', [])
        if decisions:
            note_content += "\n## Key Decisions\n"
            for decision in decisions:
                note_content += f"- **Decision**: {decision.get('decision', '')}\n"
                note_content += f"  - **Rationale**: {decision.get('rationale', '')}\n"
                note_content += f"  - **Impact**: {decision.get('impact', '')}\n"
        
        # Add legal issues
        legal_issues = analysis.get('legal_issues', [])
        if legal_issues:
            note_content += "\n## Legal Issues\n"
            for issue in legal_issues:
                note_content += f"- **{issue.get('issue', '')}** [{issue.get('status', 'Unknown')}]\n"
                if issue.get('research_needed'):
                    note_content += f"  - Research needed: {issue['research_needed']}\n"
        
        # Add full transcript
        if analysis.get('transcript'):
            note_content += f"\n## Full Transcript\n{analysis['transcript']}"
        
        return note_content
    
    def create_follow_up_summary(self, analysis: Dict) -> Dict:
        """Create summary of follow-up actions needed"""
        follow_up = {
            'action_items_count': len(analysis.get('action_items', [])),
            'deadlines_count': len(analysis.get('deadlines', [])),
            'urgent_items': [],
            'next_meeting': analysis.get('next_meeting', {}),
            'client_instructions': analysis.get('client_instructions', []),
            'documents_needed': analysis.get('documents_mentioned', []),
            'communications_needed': analysis.get('follow_up_communications', [])
        }
        
        # Identify urgent items
        for item in analysis.get('action_items', []):
            if item.get('priority') in ['urgent', 'high']:
                follow_up['urgent_items'].append({
                    'type': 'action_item',
                    'description': item.get('description', ''),
                    'assignee': item.get('assignee', ''),
                    'due_date': item.get('due_date', ''),
                    'priority': item.get('priority', '')
                })
        
        for deadline in analysis.get('deadlines', []):
            if deadline.get('priority') in ['urgent', 'high']:
                follow_up['urgent_items'].append({
                    'type': 'deadline',
                    'title': deadline.get('title', ''),
                    'due_date': deadline.get('due_date', ''),
                    'assigned_to': deadline.get('assigned_to', ''),
                    'priority': deadline.get('priority', '')
                })
        
        return follow_up 