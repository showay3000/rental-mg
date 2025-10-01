# Quick Start Guide

## Prerequisites

- Python 3.8+
- Node.js 16+
- npm or yarn

## Quick Setup

1. **Run the setup script:**
   ```bash
   ./setup.sh
   ```

2. **Update configuration:**
   - Edit `backend/.env` with your settings
   - For development, you can use the default values

3. **Start the backend:**
   ```bash
   cd backend
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   python run.py
   ```

4. **Start the frontend (in a new terminal):**
   ```bash
   cd frontend
   npm start
   ```

5. **Access the application:**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:5000

## Manual Setup (if setup script fails)

### Backend Setup
```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

### Frontend Setup
```bash
cd frontend
npm install
npm start
```

## First Steps

1. **Register a new account** at http://localhost:3000/register
2. **Login** with your credentials
3. **Explore the dashboard** to see the overview
4. **Test the features** by navigating through the menu

## Development

- Backend code is in the `backend/` directory
- Frontend code is in the `frontend/` directory
- Database is automatically created on first run
- API documentation is available at http://localhost:5000/api/

## Troubleshooting

### Common Issues

1. **Port already in use:**
   - Change the port in `backend/run.py` or `frontend/package.json`
   - Kill processes using the ports: `lsof -ti:3000 | xargs kill -9`

2. **Database issues:**
   - Delete `backend/rental_mg.db` and restart the backend
   - The database will be recreated automatically

3. **Dependencies not found:**
   - Reinstall dependencies: `pip install -r requirements.txt` (backend) or `npm install` (frontend)

4. **CORS errors:**
   - Ensure the backend is running on port 5000
   - Check that the frontend proxy is set correctly in `package.json`

### Getting Help

- Check the main README.md for detailed documentation
- Review the API endpoints in the backend routes
- Examine the console for error messages 