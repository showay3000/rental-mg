# Rental Management System

A comprehensive web application for tenants to pay rent and utility bills with a modern React frontend and Flask backend.

## Features

### For Tenants
- **Dashboard**: View current balance, payment history, and upcoming deadlines
- **Payment Processing**: Multiple payment methods with scheduled/recurring payments
- **Utility Tracking**: Monitor WiFi data, electricity, and other utilities
- **Notifications**: Payment reminders, transaction confirmations, and service alerts
- **Messaging**: Communicate with landlords
- **Maintenance Requests**: Submit and track maintenance issues
- **Document Storage**: Access lease agreements and other documents

### For Landlords
- **Analytics Dashboard**: View property performance and tenant payments
- **Tenant Management**: Manage tenant accounts and properties
- **Payment Tracking**: Monitor rent and utility payments
- **Maintenance Management**: Handle tenant maintenance requests

## Tech Stack

### Frontend
- React 18+ with functional components and hooks
- Material-UI for styling
- JWT-based authentication
- Responsive design

### Backend
- Flask RESTful API
- SQLite database (scalable to PostgreSQL)
- JWT authentication
- Secure payment processing

## Project Structure

```
rental-mg/
├── backend/                 # Flask API
│   ├── app/
│   │   ├── models/         # Database models
│   │   ├── routes/         # API endpoints
│   │   ├── services/       # Business logic
│   │   └── utils/          # Utilities
│   ├── migrations/         # Database migrations
│   ├── requirements.txt    # Python dependencies
│   └── run.py             # Application entry point
├── frontend/               # React application
│   ├── public/
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── pages/          # Page components
│   │   ├── services/       # API services
│   │   ├── hooks/          # Custom hooks
│   │   ├── utils/          # Utilities
│   │   └── styles/         # Styling
│   ├── package.json
│   └── README.md
├── docs/                   # Documentation
└── README.md
```

## Getting Started

### Prerequisites
- Python 3.8+
- Node.js 16+
- npm or yarn

### Backend Setup
```bash
cd backend
python -m venv venv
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

## API Documentation

The API will be available at `http://localhost:5000/api/`

### Authentication Endpoints
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `POST /api/auth/logout` - User logout
- `GET /api/auth/profile` - Get user profile

### Payment Endpoints
- `GET /api/payments` - Get payment history
- `POST /api/payments` - Create new payment
- `GET /api/payments/scheduled` - Get scheduled payments
- `POST /api/payments/schedule` - Schedule recurring payment

### Utility Endpoints
- `GET /api/utilities` - Get utility usage
- `POST /api/utilities/usage` - Submit usage data
- `GET /api/utilities/bills` - Get utility bills

## Development

### Database Schema
The application uses SQLite with the following main tables:
- `users` - User accounts (tenants, landlords, admins)
- `properties` - Property and unit information
- `payments` - Payment transactions
- `utilities` - Utility services and usage
- `notifications` - System notifications
- `maintenance_requests` - Maintenance requests
- `messages` - Tenant-landlord messaging

### Security Features
- JWT token authentication
- Password hashing with bcrypt
- Input validation and sanitization
- CORS configuration
- Rate limiting

## Deployment

The application can be deployed using:
- Backend: Docker, Heroku, or any Python hosting service
- Frontend: Netlify, Vercel, or any static hosting service
- Database: SQLite for development, PostgreSQL for production

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License. 