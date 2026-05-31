# Car 3D View Project

This project allows users to upload photos or videos of a car and generates a 3D view using COLMAP and mesh generation tools.

## Backend Setup

1. Create and activate a Python virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements/base.txt
   ```
3. Install system dependencies:
   - [COLMAP](https://colmap.github.io/install.html) (must be in PATH)
   - [Open3D](http://www.open3d.org/)
   - Redis (for Celery)
4. Set up environment variables:
   - Copy `.env.example` to `.env` and fill in values as needed.
5. Run migrations:
   ```bash
   python manage.py migrate
   ```
6. Start backend server:
   ```bash
   python manage.py runserver
   ```
7. Start Celery worker:
   ```bash
   celery -A backend worker -l info
   ```

## Frontend Setup

1. Go to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Start the frontend dev server:
   ```bash
   npm run dev
   ```

## Usage
- Open http://localhost:5173/ in your browser.
- Upload images or video.
- Wait for reconstruction to complete and view the 3D model.

---

For more details, see ARCHITECTURE.md and ROADMAP.md.
