# Lua Legal Meeting Tool

An AI-powered legal meeting transcription and analysis tool with seamless integration to multiple Case Management Systems (CMS). Transform your legal meetings into actionable insights with automated transcription, intelligent analysis, and direct integration to your preferred CMS platform.

## 🎯 Key Features

### 🤖 AI-Powered Analysis
- **Automatic Transcription**: High-accuracy speech-to-text using Google Gemini 2.5 Pro
- **Legal-Specific Intelligence**: Understands legal terminology, procedures, and context
- **Structured Data Extraction**: Automatically identifies participants, action items, deadlines, and key decisions
- **Risk Assessment**: Identifies potential risks and mitigation strategies
- **Financial Tracking**: Recognizes settlement amounts and billing matters

### 🏢 Multi-CMS Integration
- **FileVine**: Complete integration with FileVine's project management features
- **Clio**: Seamless integration with Clio's matter management system
- **Litify**: Full support for Litify's case management platform
- **Extensible Architecture**: Easy to add new CMS providers

### 📊 Advanced Features
- **Smart Contact Management**: Automatic contact creation and deduplication
- **Task Automation**: Converts action items into assigned tasks with due dates
- **Deadline Tracking**: Automatically creates deadlines from meeting discussions
- **Activity Timeline**: Adds meetings to project activity feeds
- **Document Organization**: Creates meeting folders and organizes transcripts

## 🏗️ System Architecture

### Core Components

```
┌─────────────────────────────────────────────────────────────────┐
│                           Frontend                              │
│                    (Flask Templates + JS)                      │
└─────────────────────────┬───────────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────────┐
│                      Flask App                                 │
│                    (app.py)                                    │
└─────────────────────────┬───────────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────────┐
│                  Meeting Processor                             │
│           (Orchestrates AI + CMS integration)                  │
└─────────────┬───────────────────────────────────┬─────────────┘
              │                                   │
┌─────────────▼───────────────────┐ ┌─────────────▼─────────────┐
│        Gemini Service           │ │      CMS Manager          │
│   (AI Analysis & Transcription) │ │  (Multi-provider support) │
└─────────────────────────────────┘ └─────────────┬─────────────┘
                                                  │
                    ┌─────────────────────────────┼─────────────────────────────┐
                    │                             │                             │
          ┌─────────▼─────────┐         ┌─────────▼─────────┐         ┌─────────▼─────────┐
          │  FileVine Adapter │         │   Clio Adapter    │         │  Litify Adapter   │
          │                   │         │                   │         │                   │
          └─────────┬─────────┘         └─────────┬─────────┘         └─────────┬─────────┘
                    │                             │                             │
          ┌─────────▼─────────┐         ┌─────────▼─────────┐         ┌─────────▼─────────┐
          │   FileVine API    │         │    Clio API       │         │   Litify API      │
          └───────────────────┘         └───────────────────┘         └───────────────────┘
```

### Data Flow

1. **Meeting Upload** → User uploads audio file or enters transcript
2. **AI Processing** → Gemini AI transcribes and analyzes content
3. **Structured Extraction** → AI extracts participants, actions, deadlines, etc.
4. **CMS Integration** → Data is automatically created in selected CMS
5. **Results Display** → User sees comprehensive analysis and integration status

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Google Gemini API key
- At least one supported CMS account (FileVine, Clio, or Litify)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd lua-legal-meeting-tool
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   Create a `.env` file in the project root:
   ```env
   # Flask Configuration
   SECRET_KEY=your-secret-key-here
   FLASK_ENV=development
   
   # Primary CMS Provider (filevine, clio, or litify)
   PRIMARY_CMS_PROVIDER=filevine
   
   # Google Gemini API Configuration
   GEMINI_API_KEY=your-gemini-api-key
   
   # FileVine Configuration (if using FileVine)
   FILEVINE_API_KEY=your-filevine-api-key
   FILEVINE_ORG_ID=your-org-id
   FILEVINE_USER_ID=your-user-id
   
   # Clio Configuration (if using Clio)
   CLIO_ACCESS_TOKEN=your-clio-access-token
   
   # Litify Configuration (if using Litify)
   LITIFY_API_KEY=your-litify-api-key
   LITIFY_ORG_ID=your-litify-org-id
   
   # Optional: Database and Redis
   DATABASE_URL=sqlite:///lua_legal_meetings.db
   REDIS_URL=redis://localhost:6379
   ```

5. **Create upload directory**
   ```bash
   mkdir uploads
   ```

6. **Run the application**
   ```bash
   python app.py
   ```

The application will be available at `http://localhost:5000`

## 📋 CMS Setup Instructions

### FileVine Setup

1. **Get API Credentials**
   - Log in to your FileVine account
   - Navigate to Settings → API
   - Generate an API key with appropriate permissions
   - Note your Organization ID and User ID

2. **Required Permissions**
   - Projects: Read/Write
   - Notes: Read/Write
   - Contacts: Read/Write
   - Tasks: Read/Write
   - Documents: Read/Write
   - Deadlines: Read/Write

3. **Environment Variables**
   ```env
   FILEVINE_API_KEY=your-api-key
   FILEVINE_ORG_ID=your-org-id
   FILEVINE_USER_ID=your-user-id
   ```

### Clio Setup

1. **OAuth Setup**
   - Create a Clio developer account
   - Register your application
   - Complete OAuth flow to get access token

2. **Environment Variables**
   ```env
   CLIO_ACCESS_TOKEN=your-access-token
   ```

### Litify Setup

1. **API Access**
   - Contact Litify support for API access
   - Get your organization ID and API key

2. **Environment Variables**
   ```env
   LITIFY_API_KEY=your-api-key
   LITIFY_ORG_ID=your-org-id
   ```

## 🔧 Configuration

### Multi-CMS Configuration

You can configure multiple CMS providers simultaneously:

```env
# Set your primary provider
PRIMARY_CMS_PROVIDER=filevine

# Configure all providers you want to use
FILEVINE_API_KEY=your-filevine-key
FILEVINE_ORG_ID=your-org-id
FILEVINE_USER_ID=your-user-id

CLIO_ACCESS_TOKEN=your-clio-token

LITIFY_API_KEY=your-litify-key
LITIFY_ORG_ID=your-litify-org
```

### Application Settings

```env
# File upload limits
MAX_CONTENT_LENGTH=524288000  # 500MB
UPLOAD_FOLDER=uploads

# Logging
LOG_LEVEL=INFO

# Session settings
SECRET_KEY=your-secret-key
```

## 📖 Usage

### Web Interface

1. **Upload Meeting**
   - Navigate to `/upload`
   - Select your CMS project
   - Upload audio file or enter transcript
   - Add meeting details (title, date, participants)
   - Submit for processing

2. **View Results**
   - After processing, view comprehensive analysis
   - See integration status for each CMS
   - Export results in various formats

### API Usage

#### Process Audio File
```bash
curl -X POST http://localhost:5000/upload \
  -F "meeting_file=@recording.mp3" \
  -F "project_id=12345" \
  -F "meeting_title=Client Consultation" \
  -F "meeting_date=2024-01-15"
```

#### Process Text Transcript
```bash
curl -X POST http://localhost:5000/api/process_text \
  -H "Content-Type: application/json" \
  -d '{
    "transcript": "Meeting transcript here...",
    "project_id": "12345",
    "meeting_title": "Client Consultation",
    "meeting_date": "2024-01-15"
  }'
```

#### Test CMS Connections
```bash
curl -X POST http://localhost:5000/api/test_connection
```

#### Get Available Providers
```bash
curl -X GET http://localhost:5000/api/providers
```

## 🔌 Adding New CMS Providers

### 1. Create Adapter Class

```python
# services/cms_adapters/mycms_adapter.py
from ..cms_adapter import BaseCMSAdapter

class MyCMSAdapter(BaseCMSAdapter):
    def __init__(self, config):
        super().__init__(config)
        self.provider_name = "MyCMS"
        # Initialize your API client here
    
    def test_connection(self):
        # Implement connection test
        pass
    
    def get_projects(self, limit=50, offset=0):
        # Implement project retrieval
        pass
    
    # Implement all other required methods...
```

### 2. Register Adapter

```python
# services/cms_manager.py
from .cms_adapters.mycms_adapter import MyCMSAdapter

class CMSManager:
    ADAPTERS = {
        'filevine': FileVineAdapter,
        'clio': ClioAdapter,
        'litify': LitifyAdapter,
        'mycms': MyCMSAdapter,  # Add your adapter here
    }
```

### 3. Add Configuration

```python
# config.py
class Config:
    # Add your CMS configuration
    MYCMS_API_KEY = os.environ.get('MYCMS_API_KEY')
    MYCMS_BASE_URL = os.environ.get('MYCMS_BASE_URL')
```

## 🎤 Supported Audio Formats

- MP3
- WAV
- M4A
- OGG
- WEBM
- FLAC
- AAC

**File Size Limits**: Up to 500MB per file

## 📊 AI Analysis Features

### Extracted Information
- **Meeting Summary**: Concise overview of key discussions
- **Participants**: Names, roles, and contact information
- **Action Items**: Tasks with assignees and due dates
- **Deadlines**: Court dates and important deadlines
- **Key Decisions**: Important decisions and rationale
- **Legal Issues**: Identified legal matters requiring attention
- **Risk Factors**: Potential risks and mitigation strategies
- **Financial Matters**: Settlement amounts and billing information

### Legal-Specific Intelligence
- Understands legal terminology and procedures
- Recognizes statute of limitations and court deadlines
- Identifies privileged information
- Tracks billing opportunities
- Monitors compliance requirements

## 🔐 Security Features

- Secure API key handling
- Input validation and sanitization
- File upload security
- Error handling and logging
- Session management

## 🚀 Deployment

### Production Setup

1. **Environment Variables**
   ```env
   FLASK_ENV=production
   SECRET_KEY=strong-random-secret-key
   DATABASE_URL=postgresql://user:pass@localhost/lua_legal_meetings
   REDIS_URL=redis://localhost:6379
   ```

2. **Database Setup**
   ```bash
   # For PostgreSQL
   pip install psycopg2-binary
   
   # Update DATABASE_URL in .env
   DATABASE_URL=postgresql://user:pass@localhost/lua_legal_meetings
   ```

3. **Web Server**
   ```bash
   # Install gunicorn
   pip install gunicorn
   
   # Run with gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

### Docker Deployment

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📜 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

For support, please:
1. Check the [Issues](https://github.com/your-repo/issues) page
2. Create a new issue with detailed information
3. Contact the development team

## 📞 Contact

- **Project Lead**: [Your Name](mailto:your.email@example.com)
- **Documentation**: [Wiki](https://github.com/your-repo/wiki)
- **Issues**: [GitHub Issues](https://github.com/your-repo/issues)

---

**Lua Legal Meeting Tool** - Transform your legal meetings into actionable insights with AI-powered transcription and seamless CMS integration. 