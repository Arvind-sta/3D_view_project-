# AI Car 3D View Creation Platform - Architecture Document

## Table of Contents
1. [System Architecture Overview](#1-system-architecture-overview)
2. [Frontend-Backend Communication](#2-frontend-backend-communication)
3. [Complete Data Flow](#3-complete-data-flow)
4. [Folder Structure](#4-folder-structure)
5. [Component Explanations](#5-component-explanations)
6. [Project Tree](#6-project-tree)
7. [Development Roadmap](#7-development-roadmap)

---

## 1. System Architecture Overview

### 1.1 High-Level Architecture

The AI Car 3D View Creation Platform follows a **Client-Server Architecture** with three main layers:

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        PRESENTATION LAYER                               │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │                    React + Vite + Three.js                       │   │
│  │   ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐    │   │
│  │   │  Upload UI  │  │  3D Viewer  │  │  Model Gallery      │    │   │
│  │   └─────────────┘  └─────────────┘  └─────────────────────┘    │   │
│  └─────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    │ HTTPS / WebSocket
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         API GATEWAY LAYER                               │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │              Django Views (Traditional) + JWT                   │   │
│  │   ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐    │   │
│  │   │ Auth Views │  │ Project API │  │ Model API           │    │   │
│  │   └─────────────┘  └─────────────┘  └─────────────────────┘    │   │
│  └─────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                       BUSINESS LOGIC LAYER                             │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │                    Django Application                            │   │
│  │   ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐    │   │
│  │   │  Auth Svc  │  │ Project Svc │  │ Reconstruction Svc  │    │   │
│  │   └─────────────┘  └─────────────┘  └─────────────────────┘    │   │
│  │   ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐    │   │
│  │   │  Image Svc │  │  File Svc   │  │  Task Queue         │    │   │
│  │   └─────────────┘  └─────────────┘  └─────────────────────┘    │   │
│  └─────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                          DATA LAYER                                     │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐    │
│  │   PostgreSQL      │  │   File Storage   │  │   Redis (Cache)  │    │
│  │   (Primary DB)    │  │   (Media Files)  │  │   (Task Queue)   │    │
│  └──────────────────┘  └──────────────────┘  └──────────────────┘    │
└─────────────────────────────────────────────────────────────────────────┘
```

### 1.2 Backend Architecture (Django)

The Django backend follows a **Service-Oriented Architecture (SOA)** with clear separation of concerns:

```
car_3d_view_project/
├── backend/                          # Django Project Root
│   ├── config/                       # Django Settings
│   │   ├── settings.py              # Main settings
│   │   ├── settings/production.py   # Production overrides
│   │   ├── settings/development.py  # Development overrides
│   │   └── settings/local.py        # Local overrides
│   ├── core/                        # Core Application
│   │   ├── models/                  # Database Models
│   │   ├── views/                   # Django Views (API Endpoints)
│   │   ├── services/                # Business Logic
│   │   ├── serializers/             # Data Serializers
│   │   ├── middleware/              # Custom Middleware
│   │   ├── authentication/          # JWT Authentication
│   │   ├── tasks/                   # Async Tasks (Celery)
│   │   └── utils/                   # Utility Functions
│   ├── projects/                    # Projects Application
│   │   ├── models/
│   │   ├── views/
│   │   ├── services/
│   │   └── signals/
│   ├── reconstruction/              # 3D Reconstruction Application
│   │   ├── models/
│   │   ├── views/
│   │   ├── services/
│   │   │   ├── colmap_service.py    # COLMAP integration
│   │   │   ├── image_processor.py   # OpenCV processing
│   │   │   └── mesh_generator.py   # 3D mesh generation
│   │   └── tasks/
│   ├── auth_app/                    # Authentication Application
│   │   ├── models/
│   │   ├── views/
│   │   ├── services/
│   │   └── tokens/
│   ├── media/                       # Media Files Storage
│   ├── static/                      # Static Files
│   ├── logs/                        # Application Logs
│   ├── scripts/                    # Management Scripts
│   ├── tests/                       # Test Suite
│   ├── requirements/                # Python Dependencies
│   │   ├── base.txt
│   │   ├── production.txt
│   │   └── development.txt
│   ├── manage.py                    # Django Management Script
│   └── wsgi.py                      # WSGI Application
```

### 1.3 Frontend Architecture (React + Vite)

The frontend follows a **Component-Based Architecture** with a clear state management pattern:

```
car_3d_view_project/
├── frontend/                         # React Application Root
│   ├── public/                       # Static Public Assets
│   ├── src/
│   │   ├── main.tsx                  # Application Entry Point
│   │   ├── App.tsx                    # Root Component
│   │   ├── app/                      # App-Level Components
│   │   │   ├── Layout.tsx            # Main Layout
│   │   │   ├── Header.tsx            # Header Component
│   │   │   ├── Sidebar.tsx           # Sidebar Navigation
│   │   │   └── Footer.tsx            # Footer Component
│   │   ├── pages/                    # Page Components
│   │   │   ├── HomePage.tsx
│   │   │   ├── LoginPage.tsx
│   │   │   ├── RegisterPage.tsx
│   │   │   ├── DashboardPage.tsx
│   │   │   ├── UploadPage.tsx
│   │   │   ├── ViewerPage.tsx
│   │   │   └── GalleryPage.tsx
│   │   ├── components/               # Reusable Components
│   │   │   ├── ui/                   # UI Primitives
│   │   │   │   ├── Button.tsx
│   │   │   │   ├── Input.tsx
│   │   │   │   ├── Modal.tsx
│   │   │   │   ├── Card.tsx
│   │   │   │   └── Loader.tsx
│   │   │   ├── auth/                 # Auth Components
│   │   │   │   ├── LoginForm.tsx
│   │   │   │   └── RegisterForm.tsx
│   │   │   ├── upload/               # Upload Components
│   │   │   │   ├── ImageUploader.tsx
│   │   │   │   ├── UploadProgress.tsx
│   │   │   │   └── ImagePreview.tsx
│   │   │   ├── viewer/               # 3D Viewer Components
│   │   │   │   ├── CarViewer.tsx      # Main 3D Viewer
│   │   │   │   ├── ModelControls.tsx
│   │   │   │   ├── ZoomControl.tsx
│   │   │   │   ├── RotateControl.tsx
│   │   │   │   ├── PanControl.tsx
│   │   │   │   └── ModelInfo.tsx
│   │   │   └── gallery/              # Gallery Components
│   │   │       ├── ModelCard.tsx
│   │   │       └── ModelGrid.tsx
│   │   ├── features/                 # Feature Modules
│   │   │   ├── auth/                 # Auth Feature
│   │   │   │   ├── api.ts
│   │   │   │   ├── hooks.ts
│   │   │   │   └── types.ts
│   │   │   ├── projects/             # Projects Feature
│   │   │   │   ├── api.ts
│   │   │   │   ├── hooks.ts
│   │   │   │   └── types.ts
│   │   │   └── reconstruction/       # Reconstruction Feature
│   │   │       ├── api.ts
│   │   │       ├── hooks.ts
│   │   │       └── types.ts
│   │   ├── services/                 # Service Layer
│   │   │   ├── api/                  # API Client
│   │   │   │   ├── client.ts         # Axios Instance
│   │   │   │   ├── endpoints.ts      # API Endpoints
│   │   │   │   └── interceptors.ts   # Request/Response Interceptors
│   │   │   ├── auth.service.ts       # Auth Service
│   │   │   ├── upload.service.ts     # Upload Service
│   │   │   └── model.service.ts      # Model Service
│   │   ├── stores/                   # State Management
│   │   │   ├── auth.store.ts         # Auth State (Zustand)
│   │   │   ├── project.store.ts     # Project State
│   │   │   └── viewer.store.ts      # Viewer State
│   │   ├── hooks/                    # Custom React Hooks
│   │   │   ├── useAuth.ts
│   │   │   ├── useUpload.ts
│   │   │   ├── useViewer.ts
│   │   │   └── useWebSocket.ts
│   │   ├── utils/                    # Utility Functions
│   │   │   ├── constants.ts
│   │   │   ├── helpers.ts
│   │   │   ├── validators.ts
│   │   │   └── three-utils.ts        # Three.js Utilities
│   │   ├── types/                    # TypeScript Types
│   │   │   ├── models.ts
│   │   │   ├── api.ts
│   │   │   └── three.ts
│   │   ├── config/                   # Configuration
│   │   │   ├── api.ts               # API Configuration
│   │   │   └── app.ts               # App Configuration
│   │   └── styles/                   # Global Styles
│   │       ├── globals.css
│   │       └── tailwind.css
│   ├── package.json                  # Frontend Dependencies
│   ├── vite.config.ts               # Vite Configuration
│   ├── tailwind.config.js           # Tailwind Configuration
│   ├── tsconfig.json                # TypeScript Configuration
│   ├── .env.example                 # Environment Variables Template
│   └── index.html                   # HTML Entry Point
```

### 1.4 Detailed Component Architecture

#### 1.4.1 Authentication Flow

```
┌─────────────────────────────────────────────────────────────────────────┐
│                     AUTHENTICATION ARCHITECTURE                         │
└─────────────────────────────────────────────────────────────────────────┘

User Login Request
       │
       ▼
┌──────────────────┐
│  LoginPage.tsx   │  ──► Captures username/password
└────────┬─────────┘
         │
         ▼
┌──────────────────────────────────────────────────┐
│         auth.service.ts                          │
│  ┌────────────────────────────────────────────┐  │
│  │  1. Validate credentials                   │  │
│  │  2. Call /api/auth/login/ endpoint        │  │
│  │  3. Receive JWT tokens                    │  │
│  └────────────────────────────────────────────┘  │
└────────────────────┬─────────────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────────────┐
│         Django Auth Views                        │
│  ┌────────────────────────────────────────────┐  │
│  │  1. Validate credentials                   │  │
│  │  2. Check password (Django hasher)         │  │
│  │  3. Generate JWT tokens                    │  │
│  │  4. Return {access, refresh}                │  │
│  └────────────────────────────────────────────┘  │
└────────────────────┬─────────────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────────────┐
│         Token Storage (Frontend)                │
│  ┌────────────────────────────────────────────┐  │
│  │  access_token  → LocalStorage              │  │
│  │  refresh_token → HttpOnly Cookie           │  │
│  │  Add to API client interceptor             │  │
│  └────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────┘
```

#### 1.4.2 3D Reconstruction Pipeline

```
┌─────────────────────────────────────────────────────────────────────────┐
│                 3D RECONSTRUCTION PIPELINE                             │
└─────────────────────────────────────────────────────────────────────────┘

Image Upload
     │
     ▼
┌──────────────────────────┐
│   Image Preprocessing    │
│  ┌────────────────────┐  │
│  │  1. Validate image │  │
│  │  2. Resize images  │  │
│  │  3. Check quality  │  │
│  │  4. Extract EXIF   │  │
│  │  5. Generate thumb│  │
│  └────────────────────┘  │
└────────────┬───────────────┘
             │
             ▼
┌──────────────────────────┐
│   COLMAP Processing      │
│  ┌────────────────────┐  │
│  │  1. Feature extract│  │
│  │  2. Feature match  │  │
│  │  3. Sparse recon   │  │
│  │  4. Dense recon    │  │
│  │  5. Mesh generation│  │
│  │  6. Texture mapping│ │
│  └────────────────────┘  │
└────────────┬───────────────┘
             │
             ▼
┌──────────────────────────┐
│   Output Generation     │
│  ┌────────────────────┐  │
│  │  1. Generate OBJ  │  │
│  │  2. Generate PLY   │  │
│  │  3. Generate GLTF  │  │
│  │  4. Generate MTL   │  │
│  │  5. Create preview │  │
│  └────────────────────┘  │
└────────────┬───────────────┘
             │
             ▼
┌──────────────────────────┐
│   Database Storage      │
│  ┌────────────────────┐  │
│  │ 1. Save model meta │  │
│  │ 2. Save file paths │  │
│  │ 3. Update status   │  │
│  └────────────────────┘  │
└────────────┬───────────────┘
             │
             ▼
┌──────────────────────────┐
│   Frontend Notification  │
│  ┌────────────────────┐  │
│  │ WebSocket/Polling   │  │
│  │ Ready to view      │  │
│  └────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Frontend-Backend Communication

### 2.1 Communication Patterns

The platform uses multiple communication patterns depending on the use case:

```
┌─────────────────────────────────────────────────────────────────────────┐
│              FRONTEND-BACKEND COMMUNICATION PATTERNS                   │
└─────────────────────────────────────────────────────────────────────────┘

PATTERN 1: HTTP REST API (Synchronous)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   Request ──────────────────────────► Response
   • Authentication (login/logout)
   • Project CRUD operations
   • Model metadata retrieval
   • User profile operations

   Endpoint Format:
   ┌────────────────────────────────────────────────┐
   │  POST   /api/auth/login/          → JsonResponse│
   │  POST   /api/auth/register/       → JsonResponse│
   │  POST   /api/auth/logout/         → JsonResponse│
   │  GET    /api/projects/            → JsonResponse│
   │  POST   /api/projects/            → JsonResponse│
   │  GET    /api/projects/{id}/       → JsonResponse│
   │  PUT    /api/projects/{id}/       → JsonResponse│
   │  DELETE /api/projects/{id}/       → JsonResponse│
   │  GET    /api/models/               → JsonResponse│
   │  GET    /api/models/{id}/         → JsonResponse│
   │  GET    /api/models/{id}/download/ → FileResponse│
   └────────────────────────────────────────────────┘


PATTERN 2: Multipart File Upload (Streaming)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   Upload Progress ─────────────────► Server
   • Image file uploads
   • Model file downloads
   • Large file transfers

   Upload Flow:
   ┌────────────────────────────────────────────────┐
   │  1. Client: Create upload session             │
   │  2. Server: Return upload_id + chunk_size    │
   │  3. Client: Upload chunks with progress       │
   │  4. Server: Validate and store chunks         │
   │  5. Client: Finalize upload                   │
   │  6. Server: Assemble and process file         │
   └────────────────────────────────────────────────┘


PATTERN 3: WebSocket (Real-time)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   Bidirectional Stream
   • Reconstruction progress updates
   • Real-time notifications
   • Live viewer updates

   WebSocket Events:
   ┌────────────────────────────────────────────────┐
   │  Client → Server:                             │
   │    - subscribe_reconstruction                 │
   │    - unsubscribe_reconstruction              │
   │                                              │
   │  Server → Client:                            │
   │    - reconstruction.progress (0-100%)       │
   │    - reconstruction.status (processing/done) │
   │    - reconstruction.error                    │
   │    - model.ready                             │
   └────────────────────────────────────────────────┘


PATTERN 4: Server-Sent Events (Optional)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   One-way Stream
   • Progress updates
   • Status notifications

   Alternative to WebSocket for simpler cases
```

### 2.2 API Endpoints Specification

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        API ENDPOINTS MATRIX                             │
└─────────────────────────────────────────────────────────────────────────┘

AUTHENTICATION
━━━━━━━━━━━━━━
POST   /api/auth/register/          Create new user account
POST   /api/auth/login/             User login, returns JWT
POST   /api/auth/logout/            User logout, invalidates tokens
POST   /api/auth/refresh/           Refresh access token
GET    /api/auth/me/                Get current user info
PUT    /api/auth/me/                Update user profile
DELETE /api/auth/me/                Delete user account

PROJECTS
━━━━━━━━
GET    /api/projects/               List all projects for user
POST   /api/projects/               Create new project
GET    /api/projects/{id}/          Get project details
PUT    /api/projects/{id}/          Update project
DELETE /api/projects/{id}/          Delete project
POST   /api/projects/{id}/upload/   Upload images to project

MODELS
━━━━━━
GET    /api/models/                 List all models for user
GET    /api/models/{id}/            Get model details
GET    /api/models/{id}/files/      Get model files list
GET    /api/models/{id}/download/   Download model file
DELETE /api/models/{id}/            Delete model

RECONSTRUCTION
━━━━━━━━━━━━━━━
POST   /api/reconstruction/start/   Start reconstruction process
GET    /api/reconstruction/status/  Get reconstruction status
POST   /api/reconstruction/cancel/  Cancel running reconstruction

UPLOAD
━━━━━━
POST   /api/upload/init/            Initialize upload session
POST   /api/upload/chunk/           Upload file chunk
POST   /api/upload/finalize/         Finalize upload
GET    /api/upload/progress/        Get upload progress

WEBSOCKET
━━━━━━━━━
WS     /ws/reconstruction/          WebSocket for reconstruction updates
```

### 2.3 Request/Response Format

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    REQUEST/RESPONSE FORMATS                            │
└─────────────────────────────────────────────────────────────────────────┘

JSON RESPONSE FORMAT
━━━━━━━━━━━━━━━━━━━━
Success Response:
{
  "success": true,
  "data": {
    "id": "uuid",
    "name": "Project Name",
    "status": "processing"
  },
  "message": "Operation successful"
}

Error Response:
{
  "success": false,
  "error": {
    "code": "ERROR_CODE",
    "message": "Human readable error message",
    "details": {}
  }
}

Paginated Response:
{
  "success": true,
  "data": [...],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total_pages": 5,
    "total_items": 100
  }
}


AUTHENTICATION HEADERS
━━━━━━━━━━━━━━━━━━━━━
Request:
GET /api/projects/ HTTP/1.1
Host: api.example.com
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...
Content-Type: application/json

Response:
HTTP/1.1 200 OK
Content-Type: application/json
Set-Cookie: refresh_token=...; HttpOnly; Secure; SameSite=Lax


FILE UPLOAD FORMAT
━━━━━━━━━━━━━━━━━━
Content-Type: multipart/form-data; boundary=----WebKitFormBoundary

------WebKitFormBoundary
Content-Disposition: form-data; name="file"; filename="car_image.jpg"
Content-Type: image/jpeg

[binary data]
------WebKitFormBoundary
Content-Disposition: form-data; name="project_id"

uuid-string
------WebKitFormBoundary--
```

---

## 3. Complete Data Flow

### 3.1 User Registration and Authentication Flow

```
┌─────────────────────────────────────────────────────────────────────────┐
│           DATA FLOW: USER REGISTRATION AND AUTHENTICATION              │
└─────────────────────────────────────────────────────────────────────────┘

1. USER REGISTRATION
━━━━━━━━━━━━━━━━━━━━

   ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
   │  Register   │     │  Auth View  │     │  Database   │
   │  Page       │────►│  (Django)   │────►│ (PostgreSQL)│
   └─────────────┘     └─────────────┘     └─────────────┘
                            │
                            ▼
                     ┌─────────────┐
                     │  Return JWT │
                     │  + User Data│
                     └─────────────┘
                            │
                            ▼
   ┌─────────────┐     ┌─────────────┐
   │  Store      │     │  Redirect   │
   │  Tokens     │◄────│  to Dashboard│
   └─────────────┘     └─────────────┘


2. USER LOGIN
━━━━━━━━━━━━━━

   ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
   │  Login     │     │  Auth View  │     │  Validate   │
   │  Form      │────►│  (Django)   │────►│  Credential │
   └─────────────┘     └─────────────┘     └─────────────┘
                            │                       │
                            ▼                       ▼
                     ┌─────────────┐        ┌─────────────┐
                     │  Generate   │        │  Check      │
                     │  JWT Tokens │        │  Password   │
                     └─────────────┘        └─────────────┘
                            │                       │
                            ▼                       │
                     ┌─────────────┐               │
                     │  Return     │               │
                     │  {access,   │◄──────────────┘
                     │   refresh} │
                     └─────────────┘
                            │
                            ▼
   ┌─────────────┐     ┌─────────────┐
   │  Save      │     │  Set Cookie │
   │  to Store  │     │  (refresh)  │
   └─────────────┘     └─────────────┘
```

### 3.2 Image Upload and 3D Reconstruction Flow

```
┌─────────────────────────────────────────────────────────────────────────┐
│             DATA FLOW: IMAGE UPLOAD AND 3D RECONSTRUCTION            │
└─────────────────────────────────────────────────────────────────────────┘

PHASE 1: IMAGE UPLOAD
━━━━━━━━━━━━━━━━━━━━━

   ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
   │  Upload    │     │  Upload     │     │  Validate   │
   │  Component │────►│  View       │────►│  Images     │
   └─────────────┘     └─────────────┘     └─────────────┘
        │                      │                    │
        │                      │                    ▼
        │                      │              ┌─────────────┐
        │                      │              │  Check      │
        │                      │              │  Format/    │
        │                      │              │  Quality    │
        │                      │              └─────────────┘
        │                      │                    │
        │                      ▼                    ▼
        │              ┌─────────────┐     ┌─────────────┐
        │              │  Save to    │     │  Return     │
        │              │  Temp Dir   │     │  Results    │
        │              └─────────────┘     └─────────────┘
        │                      │                    │
        ▼                      ▼                    ▼
   ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
   │  Show       │     │  Create     │     │  Update     │
   │  Progress   │     │  Project    │     │  UI State   │
   └─────────────┘     └─────────────┘     └─────────────┘


PHASE 2: RECONSTRUCTION REQUEST
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

   ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
   │  Start     │     │  Reconstr.  │     │  Create     │
   │  Button    │────►│  View       │────►│  Task       │
   └─────────────┘     └─────────────┘     └─────────────┘
                                  │                    │
                                  ▼                    ▼
                           ┌─────────────┐     ┌─────────────┐
                           │  Validate   │     │  Queue      │
                           │  Images     │     │  Task       │
                           └─────────────┘     └─────────────┘


PHASE 3: IMAGE PREPROCESSING (Async)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

   ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
   │  Celery    │     │  Image      │     │  OpenCV     │
   │  Worker    │────►│  Processor  │────►│  Processing │
   └─────────────┘     └─────────────┘     └─────────────┘
                                  │                    │
                                  │              ┌─────────────┐
                                  │              │  1. Resize  │
                                  │              │  2. Enhance │
                                  │              │  3. Extract │
                                  │              │     EXIF    │
                                  │              └─────────────┘
                                  │                    │
                                  ▼                    ▼
                           ┌─────────────┐     ┌─────────────┐
                           │  Update     │     │  Save       │
                           │  Progress   │     │  Processed  │
                           │  (WebSocket)│     │  Files      │
                           └─────────────┘     └─────────────┘


PHASE 4: COLMAP PROCESSING (Async)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

   ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
   │  Celery    │     │  COLMAP     │     │  Run        │
   │  Worker    │────►│  Service    │────►│  COLMAP     │
   └─────────────┘     └─────────────┘     └─────────────┘
                                  │                    │
                                  │              ┌─────────────┐
                                  │              │  1. Feature│
                                  │              │     Extract│
                                  │              │  2. Match   │
                                  │              │  3. Sparse  │
                                  │              │     Recon   │
                                  │              │  4. Dense   │
                                  │              │     Recon   │
                                  │              └─────────────┘
                                  │                    │
                                  ▼                    ▼
                           ┌─────────────┐     ┌─────────────┐
                           │  Update     │     │  Generate  │
                           │  Progress   │     │  3D Models │
                           └─────────────┘     └─────────────┘


PHASE 5: MESH GENERATION (Async)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

   ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
   │  Celery    │     │  Mesh      │     │  Generate  │
   │  Worker    │────►│  Generator │────►│  Formats   │
   └─────────────┘     └─────────────┘     └─────────────┘
                                  │                    │
                                  │              ┌─────────────┐
                                  │              │  1. OBJ    │
                                  │              │  2. GLTF    │
                                  │              │  3. PLY     │
                                  │              │  4. Textures│
                                  │              └─────────────┘
                                  │                    │
                                  ▼                    ▼
                           ┌─────────────┐     ┌─────────────┐
                           │  Update     │     │  Save to   │
                           │  Status     │     │  Storage   │
                           └─────────────┘     └─────────────┘


PHASE 6: COMPLETION NOTIFICATION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

   ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
   │  Update    │     │  WebSocket │     │  Frontend  │
   │  Database  │────►│  Broadcast │────►│  Receive   │
   └─────────────┘     └─────────────┘     └─────────────┘
                                  │                    │
                                  ▼                    ▼
                           ┌─────────────┐     ┌─────────────┐
                           │  Model     │     │  Show       │
                           │  Ready     │     │  Viewer     │
                           └─────────────┘     └─────────────┘
```

### 3.3 3D Model Viewing Flow

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    DATA FLOW: 3D MODEL VIEWING                         │
└─────────────────────────────────────────────────────────────────────────┘

1. LOAD MODEL LIST
━━━━━━━━━━━━━━━━━━

   ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
   │  Gallery   │     │  Model API  │     │  Database   │
   │  Page      │────►│  View       │────►│  Query      │
   └─────────────┘     └─────────────┘     └─────────────┘
                            │
                            ▼
                     ┌─────────────┐
                     │  Return     │
                     │  Model List │
                     └─────────────┘
                            │
                            ▼
   ┌─────────────┐     ┌─────────────┐
   │  Display   │     │  Show      │
   │  Grid      │◄────│  Thumbnails│
   └─────────────┘     └─────────────┘


2. VIEW 3D MODEL
━━━━━━━━━━━━━━━━

   ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
   │  Viewer    │     │  Model API  │     │  File      │
   │  Page      │────►│  View       │────►│  Service   │
   └─────────────┘     └─────────────┘     └─────────────┘
                            │                    │
                            │                    ▼
                            │              ┌─────────────┐
                            │              │  Load GLTF │
                            │              │  from Disk │
                            │              └─────────────┘
                            │                    │
                            ▼                    ▼
                     ┌─────────────┐     ┌─────────────┐
                     │  Return     │     │  Stream    │
                     │  File URL   │     │  File      │
                     └─────────────┘     └─────────────┘
                            │                    │
                            ▼                    ▼
   ┌─────────────┐     ┌─────────────┐
   │  Load into │     │  Three.js   │
   │  Three.js  │────►│  Renderer   │
   └─────────────┘     └─────────────┘


3. INTERACT WITH MODEL
━━━━━━━━━━━━━━━━━━━━━

   ┌─────────────┐     ┌─────────────┐
   │  User      │     │  Three.js   │
   │  Input     │────►│  Controls   │
   │  (rotate,  │     │  (Orbit,    │
   │   zoom,    │     │   Zoom,     │
   │   pan)     │     │   Pan)      │
   └─────────────┘     └─────────────┘
                            │
                            ▼
   ┌─────────────┐     ┌─────────────┐
   │  Update    │     │  Re-render  │
   │  Camera    │────►│  Scene      │
   └─────────────┘     └─────────────┘


4. DOWNLOAD MODEL
━━━━━━━━━━━━━━━━━

   ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
   │  Download  │     │  Download   │     │  File      │
   │  Button    │────►│  View       │────►│  Service   │
   └─────────────┘     └─────────────┘     └─────────────┘
                            │                    │
                            ▼                    ▼
                     ┌─────────────┐     ┌─────────────┐
                     │  Validate   │     │  Return     │
                     │  Permission │     │  File       │
                     └─────────────┘     └─────────────┘
```

### 3.4 Data Storage Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                      DATA STORAGE ARCHITECTURE                          │
└─────────────────────────────────────────────────────────────────────────┘

POSTGRESQL DATABASE
━━━━━━━━━━━━━━━━━━━

   users_app_user
   ┌─────────────────────────────────────────────────────┐
   │  id: UUID (PK)                                      │
   │  username: VARCHAR(150) UNIQUE                      │
   │  email: VARCHAR(254) UNIQUE                         │
   │  password_hash: VARCHAR(128)                        │
   │  first_name: VARCHAR(150)                         │
   │  last_name: VARCHAR(150)                           │
   │  is_active: BOOLEAN DEFAULT TRUE                   │
   │  is_staff: BOOLEAN DEFAULT FALSE                   │
   │  date_joined: TIMESTAMP                            │
   │  last_login: TIMESTAMP                             │
   └─────────────────────────────────────────────────────┘

   projects_project
   ┌─────────────────────────────────────────────────────┐
   │  id: UUID (PK)                                      │
   │  user_id: UUID (FK → users_app_user.id)            │
   │  name: VARCHAR(255)                                │
   │  description: TEXT                                  │
   │  status: VARCHAR(50) [draft, processing, completed]│
   │  created_at: TIMESTAMP                             │
   │  updated_at: TIMESTAMP                             │
   └─────────────────────────────────────────────────────┘

   projects_image
   ┌─────────────────────────────────────────────────────┐
   │  id: UUID (PK)                                      │
   │  project_id: UUID (FK → projects_project.id)       │
   │  file: VARCHAR(500)                                │
   │  thumbnail: VARCHAR(500)                           │
   │  angle: VARCHAR(50) [front, rear, left, right, etc]│
   │  width: INTEGER                                    │
   │  height: INTEGER                                   │
   │  file_size: BIGINT                                 │
   │  uploaded_at: TIMESTAMP                            │
   └─────────────────────────────────────────────────────┘

   reconstruction_model
   ┌─────────────────────────────────────────────────────┐
   │  id: UUID (PK)                                     │
   │  project_id: UUID (FK → projects_project.id)       │
   │  user_id: UUID (FK → users_app_user.id)            │
   │  name: VARCHAR(255)                                │
   │  status: VARCHAR(50) [pending, processing, done,   │
   │                         failed]                    │
   │  progress: INTEGER DEFAULT 0                       │
   │  obj_file: VARCHAR(500)                            │
   │  gltf_file: VARCHAR(500)                           │
   │  ply_file: VARCHAR(500)                            │
   │  thumbnail: VARCHAR(500)                           │
   │  texture_files: JSONB                              │
   │  vertex_count: INTEGER                             │
   │  face_count: INTEGER                               │
   │  created_at: TIMESTAMP                             │
   │  completed_at: TIMESTAMP                          │
   └─────────────────────────────────────────────────────┘


FILE STORAGE
━━━━━━━━━━━━

   /media/
   ├── /uploads/                          # User uploaded images
   │   ├── /{user_id}/
   │   │   ├── /{project_id}/
   │   │   │   ├── /originals/           # Original uploads
   │   │   │   ├── /processed/           # Preprocessed images
   │   │   │   └── /thumbnails/          # Thumbnails
   │   │   └── ...
   │   └── ...
   │
   ├── /models/                           # Generated 3D models
   │   ├── /{user_id}/
   │   │   ├── /{model_id}/
   │   │   │   ├── /obj/                 # OBJ format files
   │   │   │   ├── /gltf/                # GLTF format files
   │   │   │   ├── /ply/                 # PLY format files
   │   │   │   ├── /textures/            # Texture files
   │   │   │   └── /logs/                # Processing logs
   │   │   └── ...
   │   └── ...
   │
   └── /exports/                          # Downloadable exports
       ├── /{user_id}/
       │   └── ...
       └── ...


REDIS (TASK QUEUE & CACHE)
━━━━━━━━━━━━━━━━━━━━━━━━━

   Queue: reconstruction_tasks
   ┌─────────────────────────────────────────────────────┐
   │  Key: reconstruction:{task_id}                      │
   │  Value: {                                           │
   │    status: "processing",                            │
   │    progress: 45,                                    │
   │    stage: "dense_reconstruction",                   │
   │    started_at: "2024-01-01T12:00:00Z",             │
   │    project_id: "uuid",                             │
   │    user_id: "uuid"                                  │
   │  }                                                  │
   └─────────────────────────────────────────────────────┘

   Queue: celery
   ┌─────────────────────────────────────────────────────┐
   │  celery::                                          │
   │    ├─> reconstruction.image_preprocess            │
   │    ├─> reconstruction.colmap_process                │
   │    └─> reconstruction.mesh_generation               │
   └─────────────────────────────────────────────────────┘

   Cache: session_data
   ┌─────────────────────────────────────────────────────┐
   │  Key: session:{session_id}                         │
   │  Value: {                                           │
   │    user_id: "uuid",                                 │
   │    expires_at: "timestamp",                         │
   │    data: {}                                         │
   │  }                                                  │
   └─────────────────────────────────────────────────────┘
```

---

## 4. Folder Structure

### 4.1 Backend Folder Structure (Detailed)

```
car_3d_view_project/
│
├── backend/                                          # Django Project Root
│   ├── config/                                       # Configuration Module
│   │   ├── __init__.py
│   │   ├── asgi.py                                  # ASGI Application
│   │   ├── settings.py                              # Main Settings (loads env)
│   │   ├── urls.py                                  # Root URL Configuration
│   │   ├── wsgi.py                                  # WSGI Application
│   │   ├── settings/
│   │   │   ├── __init__.py
│   │   │   ├── base.py                              # Base Settings
│   │   │   ├── development.py                      # Dev Settings Override
│   │   │   ├── production.py                       # Prod Settings Override
│   │   │   └── local.py                            # Local Settings Override
│   │   └── middleware/
│   │       ├── __init__.py
│   │       ├── cors.py                             # CORS Middleware
│   │       ├── security.py                         # Security Headers
│   │       └── timing.py                          # Request Timing
│   │
│   ├── core/                                        # Core Application (Shared)
│   │   ├── __init__.py
│   │   ├── models/                                  # Abstract Base Models
│   │   │   ├── __init__.py
│   │   │   ├── base.py                              # BaseModel with UUID
│   │   │   ├── timestamp.py                        # TimestampMixin
│   │   │   └── user.py                             # User-related models
│   │   ├── views/                                   # Core Views
│   │   │   ├── __init__.py
│   │   │   ├── health.py                           # Health Check View
│   │   │   └── errors.py                           # Error Handling Views
│   │   ├── services/                                # Core Services
│   │   │   ├── __init__.py
│   │   │   ├── storage.py                          # File Storage Service
│   │   │   ├── email.py                            # Email Service
│   │   │   └── notification.py                     # Notification Service
│   │   ├── middleware/                              # Core Middleware
│   │   │   ├── __init__.py
│   │   │   └── ratelimit.py                       # Rate Limiting
│   │   ├── exceptions/                             # Custom Exceptions
│   │   │   ├── __init__.py
│   │   │   ├── base.py
│   │   │   └── validation.py
│   │   ├── validators/                             # Custom Validators
│   │   │   ├── __init__.py
│   │   │   └── image.py
│   │   └── utils/
│   │       ├── __init__.py
│   │       ├── datetime.py
│   │       ├── encoding.py
│   │       ├── files.py
│   │       └── response.py                         # JSON Response Helpers
│   │
│   ├── auth_app/                                    # Authentication Application
│   │   ├── __init__.py
│   │   ├── apps.py
│   │   ├── admin.py
│   │   ├── models/                                  # Auth Models
│   │   │   ├── __init__.py
│   │   │   ├── user.py                             # Custom User Model
│   │   │   └── session.py                         # Session Model
│   │   ├── views/                                   # Auth Views (API)
│   │   │   ├── __init__.py
│   │   │   ├── login.py
│   │   │   ├── logout.py
│   │   │   ├── register.py
│   │   │   ├── refresh.py
│   │   │   ├── profile.py
│   │   │   └── password.py                        # Password Management
│   │   ├── services/                               # Auth Services
│   │   │   ├── __init__.py
│   │   │   ├── token.py                           # JWT Token Service
│   │   │   ├── authentication.py                  # Authentication Logic
│   │   │   └── authorization.py                   # Authorization Logic
│   │   ├── tokens/                                 # Token Management
│   │   │   ├── __init__.py
│   │   │   ├── base.py                            # Base Token Class
│   │   │   ├── access.py                          # Access Token
│   │   │   └── refresh.py                         # Refresh Token
│   │   ├── middleware/                             # Auth Middleware
│   │   │   ├── __init__.py
│   │   │   └── jwt.py                             # JWT Validation
│   │   ├── backends/                              # Auth Backends
│   │   │   ├── __init__.py
│   │   │   └── jwt.py                             # JWT Backend
│   │   ├── forms/                                 # Auth Forms
│   │   │   ├── __init__.py
│   │   │   ├── login.py
│   │   │   └── register.py
│   │   └── tests/
│   │       ├── __init__.py
│   │       ├── test_views.py
│   │       └── test_services.py
│   │
│   ├── projects/                                    # Projects Application
│   │   ├── __init__.py
│   │   ├── apps.py
│   │   ├── admin.py
│   │   ├── models/                                  # Project Models
│   │   │   ├── __init__.py
│   │   │   ├── project.py                         # Project Model
│   │   │   ├── image.py                           # Image Model
│   │   │   └── thumbnail.py                       # Thumbnail Model
│   │   ├── views/                                  # Project Views (API)
│   │   │   ├── __init__.py
│   │   │   ├── list.py                            # List Projects
│   │   │   ├── create.py                          # Create Project
│   │   │   ├── detail.py                         # Project Details
│   │   │   ├── update.py                         # Update Project
│   │   │   ├── delete.py                         # Delete Project
│   │   │   └── upload.py                         # Image Upload
│   │   ├── services/                               # Project Services
│   │   │   ├── __init__.py
│   │   │   ├── project.py                        # Project Service
│   │   │   ├── image.py                          # Image Service
│   │   │   └── thumbnail.py                      # Thumbnail Service
│   │   ├── serializers/                           # Serializers
│   │   │   ├── __init__.py
│   │   │   ├── project.py
│   │   │   └── image.py
│   │   ├── signals/                               # Django Signals
│   │   │   ├── __init__.py
│   │   │   ├── project.py
│   │   │   └── image.py
│   │   ├── forms/
│   │   │   ├── __init__.py
│   │   │   └── project.py
│   │   ├── permissions/                          # Custom Permissions
│   │   │   ├── __init__.py
│   │   │   └── project.py
│   │   └── tests/
│   │       ├── __init__.py
│   │       ├── test_models.py
│   │       ├── test_views.py
│   │       └── test_services.py
│   │
│   ├── reconstruction/                             # 3D Reconstruction Application
│   │   ├── __init__.py
│   │   ├── apps.py
│   │   ├── admin.py
│   │   ├── models/                                 # Reconstruction Models
│   │   │   ├── __init__.py
│   │   │   ├── model.py                          # 3D Model Model
│   │   │   ├── task.py                           # Reconstruction Task
│   │   │   └── output.py                        # Output Files
│   │   ├── views/                                 # Reconstruction Views (API)
│   │   │   ├── __init__.py
│   │   │   ├── model.py                         # Model CRUD
│   │   │   ├── start.py                         # Start Reconstruction
│   │   │   ├── status.py                        # Get Status
│   │   │   ├── cancel.py                        # Cancel Task
│   │   │   └── download.py                      # Download Model
│   │   ├── services/                              # Reconstruction Services
│   │   │   ├── __init__.py
│   │   │   ├── reconstruction.py               # Main Service
│   │   │   ├── colmap_service.py               # COLMAP Integration
│   │   │   ├── image_processor.py             # OpenCV Processing
│   │   │   ├── mesh_generator.py              # Mesh Generation
│   │   │   └── texture_mapper.py              # Texture Mapping
│   │   ├── tasks/                                # Celery Tasks
│   │   │   ├── __init__.py
│   │   │   ├── preprocess.py                  # Image Preprocessing
│   │   │   ├── colmap.py                       # COLMAP Processing
│   │   │   ├── mesh.py                        # Mesh Generation
│   │   │   └── cleanup.py                     # Cleanup Task
│   │   ├── serializers/
│   │   │   ├── __init__.py
│   │   │   ├── model.py
│   │   │   └── task.py
│   │   ├── webhooks/                            # Webhook Handlers
│   │   │   ├── __init__.py
│   │   │   └── progress.py
│   │   └── tests/
│   │       ├── __init__.py
│   │       ├── test_models.py
│   │       ├── test_services.py
│   │       └── test_tasks.py
│   │
│   ├── media/                                     # Media Files (Runtime)
│   │   ├── uploads/                              # User uploads
│   │   ├── models/                               # Generated models
│   │   ├── textures/                             # Texture files
│   │   └── cache/                                # Cached files
│   │
│   ├── logs/                                      # Application Logs
│   │   ├── __init__.py
│   │   ├── application.log
│   │   ├── error.log
│   │   └── access.log
│   │
│   ├── scripts/                                    # Management Scripts
│   │   ├── __init__.py
│   │   ├── setup.sh                              # Setup script
│   │   ├── deploy.sh                             # Deploy script
│   │   ├── backup.sh                            # Backup script
│   │   └── collectstatic.sh                     # Collect static files
│   │
│   ├── tests/                                     # Integration Tests
│   │   ├── __init__.py
│   │   ├── conftest.py                         # Pytest Fixtures
│   │   ├── test_api.py                         # API Tests
│   │   └── test_reconstruction.py             # Reconstruction Tests
│   │
│   ├── requirements/                              # Python Dependencies
│   │   ├── __init__.py
│   │   ├── base.txt                             # Base requirements
│   │   ├── production.txt                       # Production requirements
│   │   ├── development.txt                     # Development requirements
│   │   └── test.txt                            # Test requirements
│   │
│   ├── docker/                                    # Docker Configuration
│   │   ├── Dockerfile
│   │   ├── Dockerfile.worker                   # Celery Worker
│   │   ├── docker-compose.yml
│   │   └── nginx.conf
│   │
│   ├── .env.example                              # Environment Template
│   ├── .env                                      # Environment Variables (local)
│   ├── manage.py                                 # Django Management
│   ├── pyproject.toml                           # Python Project Config
│   └── setup.cfg                                # Setup Configuration
│
└── frontend/                                      # React Application Root
```

### 4.2 Frontend Folder Structure (Detailed)

```
car_3d_view_project/
│
├── frontend/                                      # React Application
│   ├── public/                                    # Public Static Assets
│   │   ├── favicon.ico
│   │   ├── robots.txt
│   │   └── assets/
│   │       └── icons/
│   │
│   ├── src/
│   │   ├── main.tsx                              # React Entry Point
│   │   ├── App.tsx                              # Root Component
│   │   ├── app/                                 # App-Level Components
│   │   │   ├── Layout.tsx                       # Main Layout
│   │   │   ├── Header.tsx                       # Header
│   │   │   ├── Sidebar.tsx                     # Sidebar
│   │   │   ├── Footer.tsx                       # Footer
│   │   │   └── routes.tsx                       # Route Configuration
│   │   │
│   │   ├── pages/                               # Page Components
│   │   │   ├── HomePage.tsx                    # Home Page
│   │   │   ├── LoginPage.tsx                   # Login Page
│   │   │   ├── RegisterPage.tsx                # Register Page
│   │   │   ├── DashboardPage.tsx               # Dashboard Page
│   │   │   ├── UploadPage.tsx                   # Upload Page
│   │   │   ├── ViewerPage.tsx                   # 3D Viewer Page
│   │   │   ├── GalleryPage.tsx                  # Gallery Page
│   │   │   ├── SettingsPage.tsx                # Settings Page
│   │   │   └── NotFoundPage.tsx                 # 404 Page
│   │   │
│   │   ├── components/                         # Reusable Components
│   │   │   ├── ui/                             # UI Primitives
│   │   │   │   ├── Button.tsx
│   │   │   │   ├── Input.tsx
│   │   │   │   ├── Select.tsx
│   │   │   │   ├── Modal.tsx
│   │   │   │   ├── Card.tsx
│   │   │   │   ├── Badge.tsx
│   │   │   │   ├── Loader.tsx
│   │   │   │   ├── Spinner.tsx
│   │   │   │   ├── Alert.tsx
│   │   │   │   ├── Toast.tsx
│   │   │   │   ├── Dropdown.tsx
│   │   │   │   ├── Checkbox.tsx
│   │   │   │   ├── Radio.tsx
│   │   │   │   ├── Slider.tsx
│   │   │   │   ├── Switch.tsx
│   │   │   │   ├── Tabs.tsx
│   │   │   │   ├── Table.tsx
│   │   │   │   ├── Pagination.tsx
│   │   │   │   └── index.ts
│   │   │   │
│   │   │   ├── auth/                            # Auth Components
│   │   │   │   ├── LoginForm.tsx
│   │   │   │   ├── RegisterForm.tsx
│   │   │   │   ├── PasswordInput.tsx
│   │   │   │   └── SocialLogin.tsx
│   │   │   │
│   │   │   ├── upload/                         # Upload Components
│   │   │   │   ├── ImageUploader.tsx           # Drag & Drop Upload
│   │   │   │   ├── UploadProgress.tsx          # Progress Bar
│   │   │   │   ├── ImagePreview.tsx            # Image Preview
│   │   │   │   ├── ImageGrid.tsx               # Image Grid
│   │   │   │   ├── AngleSelector.tsx           # Select Camera Angle
│   │   │   │   ├── UploadZone.tsx              # Drop Zone
│   │   │   │   └── index.ts
│   │   │   │
│   │   │   ├── viewer/                         # 3D Viewer Components
│   │   │   │   ├── CarViewer.tsx               # Main 3D Viewer
│   │   │   │   ├── ViewerCanvas.tsx            # Three.js Canvas
│   │   │   │   ├── ModelControls.tsx           # Control Panel
│   │   │   │   ├── ZoomControl.tsx              # Zoom Controls
│   │   │   │   ├── RotateControl.tsx           # Auto-Rotate
│   │   │   │   ├── PanControl.tsx              # Pan Controls
│   │   │   │   ├── ModelInfo.tsx               # Model Info Panel
│   │   │   │   ├── LoadingOverlay.tsx          # Loading Overlay
│   │   │   │   ├── ViewModeToggle.tsx          # 2D/3D Toggle
│   │   │   │   ├── BackgroundSelector.tsx      # Background Options
│   │   │   │   ├── LightingControl.tsx         # Lighting Options
│   │   │   │   ├── MeasurementTool.tsx         # Measurement Tool
│   │   │   │   └── index.ts
│   │   │   │
│   │   │   ├── gallery/                        # Gallery Components
│   │   │   │   ├── ModelCard.tsx               # Model Card
│   │   │   │   ├── ModelGrid.tsx               # Model Grid
│   │   │   │   ├── ModelFilters.tsx            # Filter Panel
│   │   │   │   ├── ModelSort.tsx               # Sort Options
│   │   │   │   ├── SearchBar.tsx                # Search
│   │   │   │   └── index.ts
│   │   │   │
│   │   │   ├── project/                        # Project Components
│   │   │   │   ├── ProjectCard.tsx
│   │   │   │   ├── ProjectList.tsx
│   │   │   │   ├── ProjectForm.tsx
│   │   │   │   └── index.ts
│   │   │   │
│   │   │   └── common/                         # Common Components
│   │   │       ├── ProtectedRoute.tsx
│   │   │       ├── PublicRoute.tsx
│   │   │       ├── LoadingScreen.tsx
│   │   │       └── ErrorBoundary.tsx
│   │   │
│   │   ├── features/                           # Feature Modules
│   │   │   ├── auth/                           # Authentication Feature
│   │   │   │   ├── api.ts                      # Auth API Calls
│   │   │   │   ├── hooks.ts                    # Auth Hooks
│   │   │   │   ├── types.ts                    # Auth Types
│   │   │   │   ├── store.ts                    # Auth Store
│   │   │   │   └── constants.ts                # Auth Constants
│   │   │   │
│   │   │   ├── projects/                       # Projects Feature
│   │   │   │   ├── api.ts
│   │   │   │   ├── hooks.ts
│   │   │   │   ├── types.ts
│   │   │   │   ├── store.ts
│   │   │   │   └── constants.ts
│   │   │   │
│   │   │   ├── reconstruction/                 # Reconstruction Feature
│   │   │   │   ├── api.ts
│   │   │   │   ├── hooks.ts
│   │   │   │   ├── types.ts
│   │   │   │   ├── store.ts
│   │   │   │   └── constants.ts
│   │   │   │
│   │   │   └── viewer/                         # Viewer Feature
│   │   │       ├── api.ts
│   │   │       ├── hooks.ts
│   │   │       ├── types.ts
│   │   │       ├── store.ts
│   │   │       └── constants.ts
│   │   │
│   │   ├── services/                           # Service Layer
│   │   │   ├── api/                            # API Client
│   │   │   │   ├── client.ts                   # Axios Instance
│   │   │   │   ├── endpoints.ts                # API Endpoints
│   │   │   │   ├── interceptors.ts             # Interceptors
│   │   │   │   ├── request.ts                  # Request Helpers
│   │   │   │   └── response.ts                 # Response Helpers
│   │   │   │
│   │   │   ├── auth.service.ts
│   │   │   ├── upload.service.ts
│   │   │   ├── project.service.ts
│   │   │   ├── model.service.ts
│   │   │   └── websocket.service.ts
│   │   │
│   │   ├── stores/                             # State Management
│   │   │   ├── auth.store.ts                   # Auth State (Zustand)
│   │   │   ├── project.store.ts                # Project State
│   │   │   ├── viewer.store.ts                 # Viewer State
│   │   │   └── ui.store.ts                     # UI State
│   │   │
│   │   ├── hooks/                              # Custom Hooks
│   │   │   ├── useAuth.ts                      # Auth Hook
│   │   │   ├── useUpload.ts                    # Upload Hook
│   │   │   ├── useViewer.ts                    # Viewer Hook
│   │   │   ├── useWebSocket.ts                 # WebSocket Hook
│   │   │   ├── useDebounce.ts                  # Debounce Hook
│   │   │   ├── useLocalStorage.ts              # Local Storage Hook
│   │   │   ├── useMediaQuery.ts                # Media Query Hook
│   │   │   └── useIntersectionObserver.ts     # Intersection Hook
│   │   │
│   │   ├── utils/                              # Utility Functions
│   │   │   ├── constants.ts                    # App Constants
│   │   │   ├── helpers.ts                      # Helper Functions
│   │   │   ├── validators.ts                   # Validators
│   │   │   ├── formatters.ts                   # Formatters
│   │   │   ├── three-utils.ts                  # Three.js Helpers
│   │   │   ├── model-loader.ts                 # Model Loader Utils
│   │   │   └── file-utils.ts                   # File Utilities
│   │   │
│   │   ├── types/                              # TypeScript Types
│   │   │   ├── models.ts                        # Data Models
│   │   │   ├── api.ts                          # API Types
│   │   │   ├── three.ts                        # Three.js Types
│   │   │   └── index.ts                        # Type Exports
│   │   │
│   │   ├── config/                            # Configuration
│   │   │   ├── api.config.ts                   # API Config
│   │   │   ├── app.config.ts                   # App Config
│   │   │   └── constants.ts                    # Constants
│   │   │
│   │   └── styles/                             # Global Styles
│   │       ├── globals.css                     # Global CSS
│   │       ├── tailwind.css                    # Tailwind Imports
│   │       └── variables.css                   # CSS Variables
│   │
│   ├── package.json                             # Dependencies
│   ├── package-lock.json
│   ├── vite.config.ts                           # Vite Config
│   ├── vite.config.ts.timestamp=...           # Vite Config Backup
│   ├── tailwind.config.js                      # Tailwind Config
│   ├── tailwind.config.ts                      # Tailwind Config (TS)
│   ├── postcss.config.js                       # PostCSS Config
│   ├── tsconfig.json                           # TypeScript Config
│   ├── tsconfig.node.json                      # Node TypeScript Config
│   ├── .eslintrc.json                          # ESLint Config
│   ├── .eslintrc.cjs
│   ├── .prettierrc                             # Prettier Config
│   ├── .prettierrc.cjs
│   ├── .env.example                            # Env Template
│   ├── .env                                    # Env Variables
│   ├── index.html                             # HTML Entry
│   ├── public/vite.svg                        # Vite Logo
│   ├── README.md                              # Frontend README
│   └── .gitignore
```

---

## 5. Component Explanations

### 5.1 Backend Components

#### 5.1.1 Core Application (`core/`)

**Purpose:** Shared functionality used across all Django applications.

| Component | Purpose |
|-----------|---------|
| `models/base.py` | Abstract `BaseModel` class with UUID primary key, created_at, updated_at fields |
| `models/timestamp.py` | Mixin for automatic timestamp management |
| `services/storage.py` | File storage abstraction (local/S3/cloud) |
| `services/email.py` | Email sending service |
| `exceptions/` | Custom exception classes |
| `validators/` | Custom validators (image format, file size, etc.) |
| `utils/response.py` | Helper functions for JsonResponse |

#### 5.1.2 Authentication Application (`auth_app/`)

**Purpose:** User authentication and authorization without DRF.

| Component | Purpose |
|-----------|---------|
| `models/user.py` | Custom user model extending Django's AbstractUser |
| `views/login.py` | JWT login endpoint, returns access + refresh tokens |
| `views/register.py` | User registration endpoint |
| `views/refresh.py` | Token refresh endpoint |
| `services/token.py` | JWT token generation and validation |
| `middleware/jwt.py` | JWT authentication middleware |
| `tokens/` | Custom token classes for access/refresh tokens |

#### 5.1.3 Projects Application (`projects/`)

**Purpose:** Project management and image handling.

| Component | Purpose |
|-----------|---------|
| `models/project.py` | Project model (name, description, status, user relation) |
| `models/image.py` | Image model (file, thumbnail, angle, metadata) |
| `views/upload.py` | Multi-part image upload endpoint |
| `services/image.py` | Image processing (resize, thumbnail generation) |
| `signals/` | Django signals for cascading operations |

#### 5.1.4 Reconstruction Application (`reconstruction/`)

**Purpose:** 3D reconstruction using COLMAP.

| Component | Purpose |
|-----------|---------|
| `models/model.py` | 3D model metadata (file paths, status, progress) |
| `models/task.py` | Reconstruction task tracking |
| `services/colmap_service.py` | COLMAP CLI wrapper, process management |
| `services/image_processor.py` | OpenCV image preprocessing |
| `services/mesh_generator.py` | 3D mesh generation from COLMAP output |
| `tasks/` | Celery async tasks for long-running operations |
| `views/start.py` | Start reconstruction endpoint |
| `views/status.py` | Get reconstruction status endpoint |

### 5.2 Frontend Components

#### 5.2.1 Viewer Components (`components/viewer/`)

**Purpose:** 3D model visualization with Three.js/React Three Fiber.

| Component | Purpose |
|-----------|---------|
| `CarViewer.tsx` | Main 3D viewer container with scene setup |
| `ViewerCanvas.tsx` | R3F Canvas with camera, lighting, controls |
| `ModelControls.tsx` | UI controls for rotation, zoom, pan |
| `ZoomControl.tsx` | Zoom in/out buttons and slider |
| `RotateControl.tsx` | Auto-rotate toggle and speed control |
| `PanControl.tsx` | Pan enable/disable and reset |
| `LoadingOverlay.tsx` | Loading state during model load |

#### 5.2.2 Upload Components (`components/upload/`)

**Purpose:** Image upload with drag-drop and progress tracking.

| Component | Purpose |
|-----------|---------|
| `ImageUploader.tsx` | Main upload component with drag-drop zone |
| `UploadProgress.tsx` | Progress bar with percentage |
| `ImagePreview.tsx` | Preview uploaded images |
| `AngleSelector.tsx` | Select camera angle (front, rear, left, right) |

#### 5.2.3 Service Layer (`services/`)

**Purpose:** API communication abstraction.

| Service | Purpose |
|---------|---------|
| `api/client.ts` | Axios instance with interceptors |
| `auth.service.ts` | Login, register, logout, token refresh |
| `upload.service.ts` | File upload with chunking |
| `model.service.ts` | Model CRUD operations |
| `websocket.service.ts` | WebSocket connection management |

#### 5.2.4 State Management (`stores/`)

**Purpose:** Application state management using Zustand.

| Store | Purpose |
|-------|---------|
| `auth.store.ts` | User authentication state, tokens |
| `project.store.ts` | Projects and images state |
| `viewer.store.ts` | 3D viewer state (camera, zoom, rotation) |

---

## 6. Project Tree

```
car_3d_view_project/
│
├── ARCHITECTURE.md                                 # This document
├── ROADMAP.md                                     # Development Roadmap
├── README.md                                       # Project Overview
│
├── backend/                                       # Django Backend
│   ├── config/
│   │   ├── __init__.py
│   │   ├── asgi.py
│   │   ├── settings.py
│   │   ├── urls.py
│   │   ├── wsgi.py
│   │   ├── settings/
│   │   │   ├── __init__.py
│   │   │   ├── base.py
│   │   │   ├── development.py
│   │   │   ├── production.py
│   │   │   └── local.py
│   │   └── middleware/
│   │       ├── __init__.py
│   │       ├── cors.py
│   │       ├── security.py
│   │       └── timing.py
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── base.py
│   │   │   ├── timestamp.py
│   │   │   └── user.py
│   │   ├── views/
│   │   │   ├── __init__.py
│   │   │   ├── health.py
│   │   │   └── errors.py
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── storage.py
│   │   │   ├── email.py
│   │   │   └── notification.py
│   │   ├── middleware/
│   │   │   ├── __init__.py
│   │   │   └── ratelimit.py
│   │   ├── exceptions/
│   │   │   ├── __init__.py
│   │   │   ├── base.py
│   │   │   └── validation.py
│   │   ├── validators/
│   │   │   ├── __init__.py
│   │   │   └── image.py
│   │   └── utils/
│   │       ├── __init__.py
│   │       ├── datetime.py
│   │       ├── encoding.py
│   │       ├── files.py
│   │       └── response.py
│   │
│   ├── auth_app/
│   │   ├── __init__.py
│   │   ├── apps.py
│   │   ├── admin.py
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   └── session.py
│   │   ├── views/
│   │   │   ├── __init__.py
│   │   │   ├── login.py
│   │   │   ├── logout.py
│   │   │   ├── register.py
│   │   │   ├── refresh.py
│   │   │   ├── profile.py
│   │   │   └── password.py
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── token.py
│   │   │   ├── authentication.py
│   │   │   └── authorization.py
│   │   ├── tokens/
│   │   │   ├── __init__.py
│   │   │   ├── base.py
│   │   │   ├── access.py
│   │   │   └── refresh.py
│   │   ├── middleware/
│   │   │   ├── __init__.py
│   │   │   └── jwt.py
│   │   ├── backends/
│   │   │   ├── __init__.py
│   │   │   └── jwt.py
│   │   ├── forms/
│   │   │   ├── __init__.py
│   │   │   ├── login.py
│   │   │   └── register.py
│   │   └── tests/
│   │       ├── __init__.py
│   │       ├── test_views.py
│   │       └── test_services.py
│   │
│   ├── projects/
│   │   ├── __init__.py
│   │   ├── apps.py
│   │   ├── admin.py
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── project.py
│   │   │   ├── image.py
│   │   │   └── thumbnail.py
│   │   ├── views/
│   │   │   ├── __init__.py
│   │   │   ├── list.py
│   │   │   ├── create.py
│   │   │   ├── detail.py
│   │   │   ├── update.py
│   │   │   ├── delete.py
│   │   │   └── upload.py
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── project.py
│   │   │   ├── image.py
│   │   │   └── thumbnail.py
│   │   ├── serializers/
│   │   │   ├── __init__.py
│   │   │   ├── project.py
│   │   │   └── image.py
│   │   ├── signals/
│   │   │   ├── __init__.py
│   │   │   ├── project.py
│   │   │   └── image.py
│   │   ├── forms/
│   │   │   ├── __init__.py
│   │   │   └── project.py
│   │   ├── permissions/
│   │   │   ├── __init__.py
│   │   │   └── project.py
│   │   └── tests/
│   │       ├── __init__.py
│   │       ├── test_models.py
│   │       ├── test_views.py
│   │       └── test_services.py
│   │
│   ├── reconstruction/
│   │   ├── __init__.py
│   │   ├── apps.py
│   │   ├── admin.py
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── model.py
│   │   │   ├── task.py
│   │   │   └── output.py
│   │   ├── views/
│   │   │   ├── __init__.py
│   │   │   ├── model.py
│   │   │   ├── start.py
│   │   │   ├── status.py
│   │   │   ├── cancel.py
│   │   │   └── download.py
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── reconstruction.py
│   │   │   ├── colmap_service.py
│   │   │   ├── image_processor.py
│   │   │   ├── mesh_generator.py
│   │   │   └── texture_mapper.py
│   │   ├── tasks/
│   │   │   ├── __init__.py
│   │   │   ├── preprocess.py
│   │   │   ├── colmap.py
│   │   │   ├── mesh.py
│   │   │   └── cleanup.py
│   │   ├── serializers/
│   │   │   ├── __init__.py
│   │   │   ├── model.py
│   │   │   └── task.py
│   │   ├── webhooks/
│   │   │   ├── __init__.py
│   │   │   └── progress.py
│   │   └── tests/
│   │       ├── __init__.py
│   │       ├── test_models.py
│   │       ├── test_services.py
│   │       └── test_tasks.py
│   │
│   ├── media/
│   │   ├── uploads/
│   │   ├── models/
│   │   ├── textures/
│   │   └── cache/
│   │
│   ├── logs/
│   │   ├── __init__.py
│   │   ├── application.log
│   │   ├── error.log
│   │   └── access.log
│   │
│   ├── scripts/
│   │   ├── __init__.py
│   │   ├── setup.sh
│   │   ├── deploy.sh
│   │   ├── backup.sh
│   │   └── collectstatic.sh
│   │
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── conftest.py
│   │   ├── test_api.py
│   │   └── test_reconstruction.py
│   │
│   ├── requirements/
│   │   ├── __init__.py
│   │   ├── base.txt
│   │   ├── production.txt
│   │   ├── development.txt
│   │   └── test.txt
│   │
│   ├── docker/
│   │   ├── Dockerfile
│   │   ├── Dockerfile.worker
│   │   ├── docker-compose.yml
│   │   └── nginx.conf
│   │
│   ├── .env.example
│   ├── .env
│   ├── manage.py
│   ├── pyproject.toml
│   └── setup.cfg
│
└── frontend/                                     # React Frontend
    ├── public/
    │   ├── favicon.ico
    │   ├── robots.txt
    │   └── assets/
    │
    ├── src/
    │   ├── main.tsx
    │   ├── App.tsx
    │   ├── app/
    │   │   ├── Layout.tsx
    │   │   ├── Header.tsx
    │   │   ├── Sidebar.tsx
    │   │   ├── Footer.tsx
    │   │   └── routes.tsx
    │   │
    │   ├── pages/
    │   │   ├── HomePage.tsx
    │   │   ├── LoginPage.tsx
    │   │   ├── RegisterPage.tsx
    │   │   ├── DashboardPage.tsx
    │   │   ├── UploadPage.tsx
    │   │   ├── ViewerPage.tsx
    │   │   ├── GalleryPage.tsx
    │   │   ├── SettingsPage.tsx
    │   │   └── NotFoundPage.tsx
    │   │
    │   ├── components/
    │   │   ├── ui/
    │   │   ├── auth/
    │   │   ├── upload/
    │   │   ├── viewer/
    │   │   ├── gallery/
    │   │   ├── project/
    │   │   └── common/
    │   │
    │   ├── features/
    │   │   ├── auth/
    │   │   ├── projects/
    │   │   ├── reconstruction/
    │   │   └── viewer/
    │   │
    │   ├── services/
    │   │   ├── api/
    │   │   ├── auth.service.ts
    │   │   ├── upload.service.ts
    │   │   ├── project.service.ts
    │   │   ├── model.service.ts
    │   │   └── websocket.service.ts
    │   │
    │   ├── stores/
    │   │   ├── auth.store.ts
    │   │   ├── project.store.ts
    │   │   ├── viewer.store.ts
    │   │   └── ui.store.ts
    │   │
    │   ├── hooks/
    │   │   ├── useAuth.ts
    │   │   ├── useUpload.ts
    │   │   ├── useViewer.ts
    │   │   ├── useWebSocket.ts
    │   │   ├── useDebounce.ts
    │   │   ├── useLocalStorage.ts
    │   │   ├── useMediaQuery.ts
    │   │   └── useIntersectionObserver.ts
    │   │
    │   ├── utils/
    │   │   ├── constants.ts
    │   │   ├── helpers.ts
    │   │   ├── validators.ts
    │   │   ├── formatters.ts
    │   │   ├── three-utils.ts
    │   │   ├── model-loader.ts
    │   │   └── file-utils.ts
    │   │
    │   ├── types/
    │   │   ├── models.ts
    │   │   ├── api.ts
    │   │   ├── three.ts
    │   │   └── index.ts
    │   │
    │   ├── config/
    │   │   ├── api.config.ts
    │   │   ├── app.config.ts
    │   │   └── constants.ts
    │   │
    │   └── styles/
    │       ├── globals.css
    │       ├── tailwind.css
    │       └── variables.css
    │
    ├── package.json
    ├── package-lock.json
    ├── vite.config.ts
    ├── tailwind.config.js
    ├── postcss.config.js
    ├── tsconfig.json
    ├── tsconfig.node.json
    ├── .eslintrc.json
    ├── .prettierrc
    ├── .env.example
    ├── .env
    ├── index.html
    └── .gitignore
```

---

## 7. Development Roadmap

### Phase 1: Project Setup & Basic Infrastructure (Week 1-2)

```
WEEK 1: Backend Foundation
━━━━━━━━━━━━━━━━━━━━━━━━━
□ Day 1-2: Create Django project structure
   - Initialize Django project
   - Configure settings (base, dev, prod)
   - Set up PostgreSQL connection
   - Configure logging

□ Day 3-4: Create custom user model
   - Extend AbstractUser
   - Add custom fields
   - Create migrations
   - Configure Django admin

□ Day 5: Set up authentication
   - Create JWT token service
   - Implement login/logout views
   - Create JWT middleware

WEEK 2: Frontend Foundation
━━━━━━━━━━━━━━━━━━━━━━━━━━
□ Day 1-2: Initialize React + Vite
   - Create Vite project
   - Configure TypeScript
   - Set up Tailwind CSS
   - Configure ESLint + Prettier

□ Day 3-4: Create base components
   - Layout components
   - UI primitives
   - Routing setup

□ Day 5: Connect frontend to backend
   - Set up Axios client
   - Implement JWT interceptor
   - Create auth store
```

### Phase 2: Core Features (Week 3-5)

```
WEEK 3: Project Management
━━━━━━━━━━━━━━━━━━━━━━━━━
□ Day 1-2: Project models and views
   - Create Project model
   - Create Image model
   - Implement CRUD views

□ Day 3-4: Image upload
   - Multi-part upload endpoint
   - Chunked upload for large files
   - Image validation

□ Day 5: Frontend project UI
   - Project list page
   - Project creation form
   - Image upload component

WEEK 4: Image Processing
━━━━━━━━━━━━━━━━━━━━━━━
□ Day 1-2: Image preprocessing
   - OpenCV integration
   - Image resizing
   - Thumbnail generation

□ Day 3-4: Image quality validation
   - Blur detection
   - Resolution check
   - Angle detection hints

□ Day 5: Frontend image management
   - Upload progress UI
   - Image preview
   - Gallery view

WEEK 5: Authentication Completion
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
□ Day 1-2: Registration flow
   - Email validation
   - Password requirements
   - Registration endpoint

□ Day 3-4: Profile management
   - Profile view/update
   - Password change
   - Account deletion

□ Day 5: Social features preparation
   - Session management
   - User preferences
```

### Phase 3: 3D Reconstruction (Week 6-9)

```
WEEK 6: COLMAP Integration
━━━━━━━━━━━━━━━━━━━━━━━━━
□ Day 1-2: COLMAP setup
   - Install COLMAP
   - Create service wrapper
   - Process management

□ Day 3-4: Image preprocessing pipeline
   - Feature extraction
   - Image matching
   - Sparse reconstruction

□ Day 5: Dense reconstruction
   - Multi-view stereo
   - Point cloud generation

WEEK 7: Mesh Generation
━━━━━━━━━━━━━━━━━━━━━━
□ Day 1-2: Mesh generation
   - Poisson reconstruction
   - Mesh simplification
   - Decimation

□ Day 3-4: Texture mapping
   - UV unwrapping
   - Texture generation
   - Multiple format export

□ Day 5: Model storage
   - File organization
   - Database metadata
   - Preview generation

WEEK 8: Async Task Processing
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
□ Day 1-2: Celery setup
   - Redis configuration
   - Celery app setup
   - Task definitions

□ Day 3-4: Task queue implementation
   - Image preprocessing task
   - Reconstruction task
   - Mesh generation task

□ Day 5: Progress tracking
   - WebSocket setup
   - Real-time updates
   - Progress persistence

WEEK 9: Reconstruction API
━━━━━━━━━━━━━━━━━━━━━━━━━━
□ Day 1-2: Reconstruction endpoints
   - Start reconstruction
   - Get status
   - Cancel reconstruction

□ Day 3-4: Download endpoints
   - Model file serving
   - Multiple format support
   - Download tracking

□ Day 5: Error handling
   - Graceful degradation
   - Retry logic
   - Error notifications
```

### Phase 4: 3D Viewer (Week 10-12)

```
WEEK 10: Three.js Setup
━━━━━━━━━━━━━━━━━━━━━━
□ Day 1-2: React Three Fiber setup
   - Canvas configuration
   - Scene setup
   - Camera controls

□ Day 3-4: Model loading
   - GLTF loader
   - OBJ loader
   - PLY loader

□ Day 5: Basic interaction
   - Orbit controls
   - Zoom controls
   - Pan controls

WEEK 11: Viewer Features
━━━━━━━━━━━━━━━━━━━━━━━
□ Day 1-2: Advanced controls
   - Auto-rotate
   - Reset view
   - View presets

□ Day 3-4: Visual enhancements
   - Lighting options
   - Background options
   - Material options

□ Day 5: Performance optimization
   - Level of detail
   - Progressive loading
   - Caching

WEEK 12: Viewer UI
━━━━━━━━━━━━━━━━━
□ Day 1-2: Viewer page
   - Full-screen mode
   - Control panel
   - Info panel

□ Day 3-4: Gallery integration
   - Model grid
   - Filtering
   - Sorting

□ Day 5: Download functionality
   - Format selection
   - Download progress
   - File packaging
```

### Phase 5: Testing & Polish (Week 13-15)

```
WEEK 13: Testing
━━━━━━━━━━━━━━━━
□ Day 1-2: Unit tests
   - Backend unit tests
   - Frontend unit tests
   - Coverage analysis

□ Day 3-4: Integration tests
   - API integration tests
   - E2E tests
   - Performance tests

□ Day 5: Security testing
   - Authentication tests
   - Authorization tests
   - Input validation tests

WEEK 14: Performance & Optimization
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
□ Day 1-2: Backend optimization
   - Query optimization
   - Caching strategy
   - CDN setup

□ Day 3-4: Frontend optimization
   - Bundle optimization
   - Lazy loading
   - Image optimization

□ Day 5: Database optimization
   - Index optimization
   - Query analysis
   - Connection pooling

WEEK 15: Documentation & Deployment
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
□ Day 1-2: API documentation
   - Endpoint documentation
   - Request/Response examples
   - Error codes

□ Day 3-4: User documentation
   - User guide
   - Admin guide
   - API reference

□ Day 5: Deployment preparation
   - Production config
   - Deployment scripts
   - Monitoring setup
```

### Phase 6: Production Launch (Week 16+)

```
WEEK 16: Launch
━━━━━━━━━━━━━━━
□ Day 1-2: Final testing
   - Beta testing
   - Bug fixes
   - Performance verification

□ Day 3-4: Deployment
   - Server setup
   - Database migration
   - SSL certificates

□ Day 5: Launch
   - Deploy to production
   - Health checks
   - Monitoring activation
```

---

## Summary

This architecture document provides:

1. **Complete System Architecture** - High-level and detailed component breakdown
2. **Frontend-Backend Communication** - REST API, WebSocket, and file upload patterns
3. **Complete Data Flow** - Step-by-step data flow for authentication, upload, reconstruction, and viewing
4. **Scalable Folder Structure** - Enterprise-level Django and React project organization
5. **Component Explanations** - Detailed purpose of each major component
6. **Project Tree** - Complete file tree showing all files and directories
7. **Development Roadmap** - 16-week phased implementation plan

This architecture is designed for:
- **Scalability** - Separate applications, async processing, CDN-ready
- **Maintainability** - Clear separation of concerns, service-oriented design
- **Security** - JWT authentication, input validation, rate limiting
- **Performance** - Caching, lazy loading, optimized queries
- **Developer Experience** - TypeScript, consistent structure, comprehensive testing

---

*Document Version: 1.0*
*Created: 2026-05-10*