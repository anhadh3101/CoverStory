# Foxit Challenge - Step-by-Step Job Analysis App

A React-based microservice application for step-by-step job analysis with resume matching.

## 🎯 Features

- 🔐 **Authentication System**: Login and signup with email validation
- 📝 **Split-Screen Layout**: Job input on left, results on right
- 📄 **Job Description Input**: Title and description text areas
- 🚀 **Modern UI**: Clean, responsive design with side-by-side panels
- 🔄 **API Integration**: Ready for backend microservice connection

## 🏗️ Architecture

### Frontend (React/TypeScript)
- **Authentication**: Login/Signup with localStorage persistence
- **Dashboard**: Split-screen job analysis interface
- **Left Panel**: Job title and description input form
- **Right Panel**: Results display area (placeholder)
- **API Integration**: Sends job data to backend

### Backend (Flask/Python)
- **API Endpoint**: `/api/getJobDescription` for receiving job descriptions
- **CORS Enabled**: Ready for frontend communication
- **Health Check**: `/api/health` for monitoring

## 🚀 Quick Start

### Frontend Setup
```bash
cd frontend
npm install
npm start
```

### Backend Setup
```bash
cd backend-service
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

## 📱 User Flow

1. **Login/Signup** → User authenticates with email
2. **Enter Job Info** → User fills in job title and description
3. **Submit** → Job data sent to `/api/getJobDescription`
4. **View Results** → Results appear on right panel (to be implemented)

## 🔧 API Endpoints

### Job Description Submission
```http
POST /api/getJobDescription
Content-Type: application/json

{
  "job_title": "Senior Python Developer",
  "job_description": "We are looking for a Python developer..."
}
```

### Health Check
```http
GET /api/health
```

## 📁 Project Structure

```
foxit_challenge/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Auth.tsx          # Authentication system
│   │   │   ├── Login.tsx         # Login form
│   │   │   ├── Signup.tsx        # Signup form
│   │   │   ├── Dashboard.tsx     # Step-by-step interface
│   │   │   └── *.css            # Component styles
│   │   └── App.tsx              # Main application
│   └── package.json
├── backend-service/
│   ├── app.py                   # Flask application
│   ├── requirements.txt         # Python dependencies
│   └── uploads/                 # File upload directory
└── README.md
```

## 🎨 UI Features

- **Split-Screen Layout**: Left panel for input, right panel for results
- **Responsive Design**: Stacks vertically on mobile devices
- **Loading States**: Button states during API calls
- **Error Handling**: User-friendly error messages
- **Success Feedback**: Confirmation messages
- **Form Validation**: Requires both job title and description

## 🔮 Next Steps

1. **Resume Upload**: Implement file upload functionality
2. **LangChain Integration**: Add AI analysis capabilities
3. **Foxit API**: Integrate PDF processing
4. **Results Display**: Show analysis results and recommendations
5. **Database**: Add persistent storage for user data

## 🛠️ Development

### Frontend Development
```bash
cd frontend
npm start          # Start development server
npm run build      # Build for production
npm test           # Run tests
```

### Backend Development
```bash
cd backend-service
python app.py      # Start Flask server
```

## 📝 Notes

- The app currently focuses on job description input (left panel)
- Results display is a placeholder (right panel)
- Backend is ready for LangChain and Foxit API integration
- All styling is responsive and mobile-friendly
- Split-screen layout provides better user experience

## 🤝 Contributing

1. Follow the existing code style
2. Test on both desktop and mobile
3. Ensure all steps work correctly
4. Add proper error handling

## 📄 License

This project is part of the Foxit Challenge hackathon.
