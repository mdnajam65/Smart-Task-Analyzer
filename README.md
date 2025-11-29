# Task Analyzer

A comprehensive task management and analysis system that helps users prioritize and manage their tasks effectively using intelligent scoring algorithms.

## Features

- **Task Management**: Create, read, update, and delete tasks
- **Priority Levels**: Low, Medium, High priority classification
- **Status Tracking**: Track tasks through different states (Pending, In Progress, Completed, Cancelled)
- **Intelligent Scoring**: Automatic analysis of task complexity, urgency, and effort
- **Due Date Management**: Set and track task deadlines
- **Hour Estimation**: Estimate and track actual hours spent on tasks
- **Task Statistics**: View comprehensive statistics about your tasks
- **Search & Filter**: Filter tasks by status, priority, and search by keywords

## Project Structure

```
task-analyzer/
├── backend/                 # Django REST API backend
│   ├── manage.py           # Django management script
│   ├── requirements.txt     # Python dependencies
│   ├── task_analyzer/       # Django project settings
│   │   ├── settings.py     # Django configuration
│   │   ├── urls.py         # URL routing configuration
│   │   └── wsgi.py         # WSGI application
│   └── tasks/              # Tasks application
│       ├── __init__.py     # Python package marker
│       ├── models.py       # Database models
│       ├── views.py        # API views
│       ├── serializers.py  # DRF serializers
│       ├── urls.py         # App-level URL routing
│       ├── scoring.py      # Task scoring algorithms
│       ├── utils.py        # Utility functions
│       └── tests.py        # Unit tests
├── frontend/               # Frontend web application
│   ├── index.html         # Main HTML page
│   ├── styles.css         # CSS styling
│   └── script.js          # JavaScript logic
└── README.md              # This file
```

## Installation

### Backend Setup

1. **Navigate to backend directory**:
   ```bash
   cd backend
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Apply migrations**:
   ```bash
   python manage.py migrate
   ```

5. **Create a superuser** (optional, for admin access):
   ```bash
   python manage.py createsuperuser
   ```

6. **Run the development server**:
   
   **Option A: Using batch file (Recommended for Windows)**
   - Double-click `START_BACKEND.bat` in the `backend/` folder
   - Keep the window open while using the app
   
   **Option B: Using command line**
   ```bash
   python manage.py runserver 8000
   ```

The backend will be available at `http://localhost:8000`

### Frontend Setup

1. **Navigate to frontend directory**:
   ```bash
   cd frontend
   ```

2. **Open in a browser**:
   
   **Option A: Using batch file (Recommended for Windows)**
   - Double-click `START_FRONTEND.bat` in the `frontend/` folder
   - Your browser will automatically navigate to the app
   
   **Option B: Using command line**
   Simply open `index.html` in your web browser, or use a local server:
   ```bash
   python -m http.server 8001
   ```

Access the frontend at `http://localhost:8001`

## API Endpoints

### Tasks

- `GET /api/tasks/` - List all tasks
- `POST /api/tasks/` - Create a new task
- `GET /api/tasks/{id}/` - Retrieve a specific task
- `PUT /api/tasks/{id}/` - Update a task
- `DELETE /api/tasks/{id}/` - Delete a task
- `POST /api/tasks/{id}/calculate_score/` - Manually calculate task score
- `GET /api/tasks/statistics/` - Get task statistics

## Task Scoring System & Algorithm Explanation

### Overview
The Task Analyzer employs a multi-dimensional intelligent scoring system that evaluates tasks using importance, urgency, and effort factors. This approach provides flexible prioritization based on user-selected strategies, allowing teams to adapt task ordering to different work scenarios.

### Core Scoring Dimensions

#### 1. **Importance Score** (0-100)
   - Derived from user-assigned importance level (1-10 scale)
   - Formula: `importance_score = importance_level × 10`
   - Captures strategic value and business impact of the task
   - Example: A task rated 8/10 importance → 80/100 score

#### 2. **Urgency Score** (0-100)
   - Calculated from due date proximity to current time
   - Scoring breakdown:
     - **100**: Overdue or due today
     - **90**: Due within 24 hours
     - **75**: Due within 3 days (72 hours)
     - **50**: Due within 7 days
     - **30**: Due within 14 days
     - **10**: Due later or no deadline
   - Uses time-delta calculations to determine bucket
   - Handles null/missing due dates gracefully (defaults to 30)

#### 3. **Effort Score** (0-100)
   - Inverse measurement of estimated hours (efficiency metric)
   - Formula: `effort_score = max(0, 100 - (estimated_hours × 10))`
   - Rewards quick-win tasks (fewer hours = higher effort score)
   - Capped at 0 minimum to prevent negative scores
   - Example: 2-hour task → 80/100 score; 5-hour task → 50/100 score

### Strategy-Based Weighting
The overall score is computed using strategy-specific weights:

```
overall_score = (importance × weight_importance) +
                (urgency × weight_urgency) +
                (effort × weight_effort)
```

#### Available Strategies:
- **Smart Balance** (Default): 40% importance, 40% urgency, 20% effort
  - Best for: General workflow with balanced priority consideration
  
- **Fastest Wins**: 20% importance, 20% urgency, 60% effort
  - Best for: Building momentum with quick accomplishments
  
- **High Impact**: 70% importance, 15% urgency, 15% effort
  - Best for: Strategic initiatives and long-term value
  
- **Deadline Driven**: 20% importance, 70% urgency, 10% effort
  - Best for: Time-sensitive projects and sprint management

### Dependency & Circular Detection
The system includes graph-based cycle detection using Depth-First Search (DFS):
- Identifies circular task dependencies before analysis
- Flags tasks involved in dependency cycles (returned in response)
- Prevents invalid task ordering caused by circular references
- Algorithm: DFS traversal with visited/recursion stack tracking

### Fallback Scoring (Client-Side)
When backend connectivity fails, the frontend implements local fallback scoring using simplified algorithms to ensure continuous usability without network dependency.

## Task Model

```python
Task:
  - id: int
  - title: str (required)
  - description: str
  - priority: ('low', 'medium', 'high')
  - status: ('pending', 'in_progress', 'completed', 'cancelled')
  - user: ForeignKey(User)
  - created_at: datetime
  - updated_at: datetime
  - due_date: datetime
  - estimated_hours: float
  - actual_hours: float
  - score: OneToOneField(TaskScore)
```

## Technologies Used

### Backend
- **Django 4.2.7**: Web framework
- **Django REST Framework 3.14.0**: REST API development
- **SQLite**: Database (development)
- **Python 3.8+**: Programming language

### Frontend
- **HTML5**: Markup
- **CSS3**: Styling
- **JavaScript (ES6)**: Client-side logic

## Testing

### Run backend tests:
```bash
cd backend
python manage.py test
```

## Design Decisions & Rationale

### 1. **Multi-Strategy Approach Over Single Algorithm**
   - **Decision**: Implement four distinct scoring strategies instead of one fixed algorithm
   - **Rationale**: Different workflows require different prioritization approaches. A startup sprinting to launch (Fastest Wins) differs from a maintenance team managing legacy systems (Deadline Driven). Flexibility maximizes tool applicability.
   - **Trade-off**: Increased complexity in code and UI, but significant gain in versatility and user satisfaction.

### 2. **Client-Side Storage & Fallback Scoring**
   - **Decision**: Use localStorage for task persistence and implement fallback scoring when backend is unavailable
   - **Rationale**: Improves UX by allowing offline task management and graceful degradation when network fails. Users are never blocked by backend downtime.
   - **Trade-off**: Increased frontend complexity; task data is not server-backed (local only) until backend sync occurs. Mitigated by localStorage redundancy.

### 3. **Inverted Hours-Based Effort Score**
   - **Decision**: Score effort inversely (`100 - hours×10`) rather than linearly (`hours×10`)
   - **Rationale**: Psychologically, "quick wins" boost momentum. By favoring low-effort tasks, the system encourages completing achievable work first, which builds confidence and progress visibility.
   - **Trade-off**: Less intuitive for some users accustomed to "effort = investment required"; documented in UI explanations.

### 4. **DFS Cycle Detection in Task Dependencies**
   - **Decision**: Implement graph-based circular dependency detection via DFS
   - **Rationale**: Prevents logical ordering impossibilities (Task A depends on B, B depends on A). Early detection prevents runtime scheduling failures.
   - **Trade-off**: O(V+E) algorithm adds computational overhead; acceptable given typical task counts (hundreds, not thousands).

### 5. **Token-Based Authentication with Public Fallback**
   - **Decision**: Default to token-required backend, but frontend supports token from localStorage or public analysis fallback
   - **Rationale**: Balances security (no default open API) with usability (local dev easy, token injection simple for testing).
   - **Trade-off**: Requires user awareness of token setup; detailed in README and frontend console hints.

### 6. **Vanilla JavaScript Frontend Over Framework**
   - **Decision**: Use plain JavaScript/HTML/CSS instead of React/Vue/Angular
   - **Rationale**: Reduces dependencies, improves load time, simplifies deployment (single static folder). Appropriate for feature scope and iteration speed.
   - **Trade-off**: Component reusability limited; more manual state management; but fully acceptable for current app size.

### 7. **Django + DRF Backend Over Alternative Stacks**
   - **Decision**: Python/Django/DRF instead of Node.js/FastAPI/other
   - **Rationale**: Rapid prototyping, built-in ORM, mature REST framework, excellent documentation. Aligns with team familiarity.
   - **Trade-off**: Slightly heavier initial footprint; excellent scalability trade-off for rapid development cycles.

## Time Breakdown

| Phase | Task | Time Estimate |
|-------|------|---------------|
| **Planning** | Requirements gathering, architecture design | 2 hours |
| **Backend Setup** | Django project scaffolding, models, migrations | 3 hours |
| **Scoring Engine** | Algorithm implementation, strategy weighting, cycle detection | 4 hours |
| **API Development** | Views, serializers, endpoints, CORS configuration | 3 hours |
| **Frontend Development** | HTML structure, CSS styling, JavaScript logic | 4 hours |
| **Integration & Testing** | End-to-end testing, debugging, authentication setup | 4 hours |
| **Troubleshooting** | Environment issues, browser compatibility, port binding | 2 hours |
| **Documentation** | README, code comments, usage guides | 2 hours |
| **TOTAL** | | **24 hours** |

### Key Time Sinks
- **Scoring engine** (4 hours): Complex formula derivation, testing multiple strategies, cycle detection implementation
- **Integration** (4 hours): CORS, authentication, frontend-backend communication debugging
- **Troubleshooting** (2 hours): Virtual environment issues, port conflicts, Chrome IPv6/localhost binding

## Bonus Challenges Attempted

### ✅ **Completed**
1. **Multiple Sorting Strategies**: Implemented 4 distinct prioritization algorithms (Smart Balance, Fastest Wins, High Impact, Deadline Driven) with dynamic weighting
2. **Circular Dependency Detection**: Built graph-based DFS cycle detection to identify and flag impossible task orderings
3. **Client-Side Fallback Scoring**: Full local analysis capability when backend unavailable, ensuring offline functionality
4. **CORS & Authentication**: Configured django-cors-headers and DRF token authentication for secure multi-origin access
5. **LocalStorage Persistence**: Implemented browser-based task persistence across sessions without server dependency

### ⏳ **Not Completed (Out of Scope)**
- Advanced analytics dashboard (time-series charts, velocity metrics)
- Real-time collaborative editing (WebSockets)
- Recurring task automation
- Mobile-responsive design optimization (basic responsive, not optimized for phones)

## Future Improvements

### Short-Term (1-2 weeks)
- **UI/UX Enhancements**:
  - Add drag-and-drop task reordering
  - Implement task categories/tags system
  - Add task filtering by date range
  - Dark mode toggle

- **Backend Features**:
  - User authentication (JWT + signup/login)
  - Database persistence per-user (associate tasks with User FK)
  - Bulk import/export (CSV, JSON)
  - Task history/audit log

- **Testing**:
  - Unit tests for scoring algorithms
  - Integration tests for API endpoints
  - Frontend Jest tests for critical functions

### Medium-Term (1 month)
- **Performance**:
  - Add database indexing on frequently queried fields (due_date, importance)
  - Implement API response caching (Redis)
  - Paginate large task lists
  
- **Observability**:
  - Add logging (Django logging, Sentry for errors)
  - Performance monitoring (Django Debug Toolbar)
  - API analytics/metrics

- **Mobile**:
  - Responsive design refinement
  - Mobile-specific UI (touch-friendly buttons)
  - Progressive Web App (PWA) capabilities

### Long-Term (3+ months)
- **Advanced Features**:
  - Recurring tasks and templates
  - Time tracking and actual hours logging
  - Team collaboration (shared task lists, assignments)
  - Notification system (email, Slack integration)
  - Advanced analytics (burndown charts, velocity, trend analysis)

- **Scalability**:
  - Microservices architecture (separate auth, tasks, analytics)
  - Message queue (Celery) for async processing
  - CDN integration for static assets
  - Database sharding for multi-tenant support

- **Integrations**:
  - Jira, Asana, GitHub Issues sync
  - Calendar integration (Google Calendar, Outlook)
  - Slack bot for task updates
  - Zapier/IFTTT support for automation

### Technical Debt & Refactoring
- Extract scoring logic into a dedicated service
- Implement strategy pattern factory for cleaner strategy loading
- Add comprehensive API documentation (OpenAPI/Swagger)
- Refactor frontend into modular components (custom elements or micro-framework)
- Add pre-commit hooks and CI/CD pipeline (GitHub Actions)

## Configuration

### Django Settings
Edit `backend/task_analyzer/settings.py` to:
- Change DEBUG mode for production
- Configure database
- Set ALLOWED_HOSTS
- Configure CORS (if needed)

### API Configuration
Update `frontend/script.js` API_BASE_URL to match your backend:
```javascript
const API_BASE_URL = 'http://localhost:8000/api';
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is open source and available under the MIT License.

## Support

For issues, questions, or suggestions, please create an issue in the repository.

---

**Last Updated**: November 2025
