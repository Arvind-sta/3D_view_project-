# Car 3D View Frontend

This is the React frontend for the Car 3D View Project.

## Features
- Upload images or video for 3D reconstruction
- View reconstruction progress
- Visualize 3D models (Three.js)

## Getting Started

1. Install dependencies:
   ```bash
   npm install
   ```
2. Start the development server:
   ```bash
   npm run dev
   ```

## Configuration
- The frontend expects the backend API at `http://localhost:8000/` by default.
- Update the API URL in `.env` if needed.

## Project Structure
- `src/components/ImageUploader.tsx` — Upload images/videos
- `src/components/ModelViewer.tsx` — View 3D models
- `src/components/ProgressIndicator.tsx` — Show reconstruction progress

---

For backend setup, see the main project README.
