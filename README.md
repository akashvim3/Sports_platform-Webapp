# SportScore Live - Professional Sports Score & Commentary Platform

A comprehensive Django-based web application for real-time sports scores, AI-powered commentary, tournament management, and live match updates with WebSocket support.

## 🚀 Features

- **Real-Time Live Scores**: Updates every 15 seconds via WebSocket connections
- **AI-Powered Commentary**: OpenAI-generated match commentary
- **Tournament Management**: Complete tournament and league standings
- **Match Details**: Comprehensive match statistics, events, and timelines
- **Chatbot Assistant**: AI-powered sports assistant for user queries
- **Responsive Design**: Modern UI with Tailwind CSS and light sky theme
- **RESTful API Integration**: Sports data from API-Sports.io or Sportmonks
- **Celery Background Tasks**: Automated score fetching and updates
- **Redis Caching**: High-performance data caching
- **Django Channels**: WebSocket support for real-time features

## 📋 Requirements

- Python 3.10+
- PostgreSQL 13+
- Redis 6+
- Node.js 16+ (optional, for frontend build tools)

## 🛠️ Installation

### 1. Clone the Repository

    git clone 
    cd sports_platform

### 2. Create Virtual Environment

    python -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate

### 3. Install Dependencies
  
    pip install -r requirements.txt

### 4. Configure Environment Variables

Create a `.env` file in the project root:
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1DatabaseDB_NAME=sports_db
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432Sports APISPORTS_API_KEY=your_api_key_here
SPORTS_API_BASE_URL=https://api-football-v1.p.rapidapi.com/v3
SPORTS_API_HOST=api-football-v1.p.rapidapi.comOpenAIOPENAI_API_KEY=your_openai_key_hereRedisREDIS_HOST=localhost
REDIS_PORT=6379

### 5. Setup Database

    Create PostgreSQL databasecreatedb sports_db
    Run migrations
    python manage.py makemigrations
    python manage.py migrate

### 6. Create Superuser

    python manage.py createsuperuser

### 7. Collect Static Files

    python manage.py collectstatic --noinput

## 🏃 Running the Application

### Development Mode

#### 1. Start Redis Server

    redis-server

#### 2. Start Celery Worker

    celery -A sports_platform worker -l info

#### 3. Start Celery Beat (Scheduler)

    celery -A sports_platform beat -l info

#### 4. Run Django Server with Daphne (for WebSockets)

    daphne -b 0.0.0.0 -p 8000 sports_platform.asgi:application

    Or use Django development server (limited WebSocket support):

    python manage.py runserver

### Access the Application

- **Frontend**: http://localhost:8000
- **Admin Panel**: http://localhost:8000/admin
- **API Endpoints**: http://localhost:8000/api/

## 📁 Project Structure
     sports_platform/
     ├── core/                   # Main app
     │   ├── models.py          # Database models
     │   ├── views.py           # Views
     │   ├── consumers.py       # WebSocket consumers
     │   ├── tasks.py           # Celery tasks
     │        └── api_client.py      # API integration
     ├── chatbot/               # Chatbot app
     ├── templates/             # HTML templates
     ├── static/                # CSS, JS, images
     ├── media/                 # User uploads
     └── sports_platform/       # Project settings

## 🔧 Configuration

### API Keys

    Get your API keys from:

- **Sports API**: [API-Sports.io](https://api-sports.io) or [Sportmonks](https://www.sportmonks.com)
- **OpenAI**: [OpenAI Platform](https://platform.openai.com)

### Celery Beat Schedule

Located in `settings.py`:
CELERY_BEAT_SCHEDULE = {
'update-live-scores-every-15-seconds': {
'task': 'core.tasks.fetch_live_scores',
'schedule': 15.0,
},
'update-fixtures-daily': {
'task': 'core.tasks.fetch_fixtures',
'schedule': 86400.0,
},
}

## 🚀 Production Deployment

### 1. Update Settings

Create `settings/production.py`:
from .base import *DEBUG = False
ALLOWED_HOSTS = ['your-domain.com', 'www.yourdomain.com']Security settingsSECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_BROWSER_XSS_FILTER = True
X_FRAME_OPTIONS = 'DENY'

### 2. Use Gunicorn + Nginx
     
    gunicorn sports_platform.wsgi:application --bind 0.0.0.0:8000

### 3. Run Daphne for WebSockets

    gunicorn sports_platform.wsgi:application --bind 0.0.0.0:8000

### 4. Setup Supervisor/Systemd

Create systemd service files for:
- Django (Gunicorn)
- Daphne (WebSockets)
- Celery Worker
- Celery Beat

## 📊 Admin Panel Features

- **Sports Management**: Add/edit sports types
- **Tournament Management**: Create and manage tournaments
- **Team Management**: Manage teams with logos
- **Match Management**: Schedule matches, update scores
- **Live Event Tracking**: Add goals, cards, substitutions
- **Commentary Management**: Review AI-generated commentary
- **Standings Management**: Update league tables

## 🎨 Customization

### Theme Colors

Edit `static/css/main.css`:
:root {
--primary-color: #4F46E5;
--secondary-color: #7C3AED;
--light-sky: #E0F2FE;
}

### Logo and Images

Replace files in `static/images/`:
- `logo.png` - Site logo
- `hero-bg.jpg` - Homepage hero image
- Sport-specific images

## 🧪 Testing

    python manage.py test

## 📝 API Endpoints

- `GET /api/live-scores/` - Get all live matches
- `GET /api/match/<id>/events/` - Get match events
- `POST /chatbot/message/` - Send chatbot message
- `GET /chatbot/history/<session_id>/` - Get chat history

## 🔐 Security Checklist

- [ ] Change SECRET_KEY in production
- [ ] Set DEBUG = False
- [ ] Configure ALLOWED_HOSTS
- [ ] Use HTTPS (SSL/TLS)
- [ ] Enable security middleware
- [ ] Regular dependency updates
- [ ] Implement rate limiting
- [ ] Use environment variables for secrets

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- Django Framework
- Tailwind CSS
- Font Awesome
- API-Sports.io
- OpenAI
- Django Channels

## 📞 Support

For support, email support@sportscorelive.com or open an issue on GitHub.

---

**Built with ❤️ using Django & Modern Web Technologies**
