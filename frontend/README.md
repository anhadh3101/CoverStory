# Foxit Challenge Frontend Service

A React-based microservice for the Foxit Challenge application featuring a modern authentication system.

## Features

- 🔐 **Authentication System**: Login and signup with Gmail validation
- 🎨 **Modern UI**: Clean, responsive design with smooth animations
- 📱 **Mobile Responsive**: Works seamlessly on all device sizes
- 🚀 **TypeScript**: Full TypeScript support for better development experience
- 🔄 **State Management**: Local state management with localStorage persistence

## Quick Start

### Prerequisites
- Node.js (v16 or higher)
- npm or yarn

### Installation

1. **Install dependencies:**
   ```bash
   npm install
   ```

2. **Install additional required packages:**
   ```bash
   npm install react-router-dom @mui/material @mui/icons-material @emotion/react @emotion/styled
   ```

3. **Start the development server:**
   ```bash
   npm start
   ```

4. **Open your browser:**
   Navigate to [http://localhost:3000](http://localhost:3000)

## Project Structure

```
src/
├── components/
│   ├── Auth.tsx          # Main authentication component
│   ├── Login.tsx         # Login form component
│   ├── Signup.tsx        # Signup form component
│   ├── Dashboard.tsx     # Dashboard after authentication
│   ├── Auth.css          # Authentication styles
│   ├── Dashboard.css     # Dashboard styles
│   └── index.ts          # Component exports
├── App.tsx               # Main application component
├── index.tsx             # Application entry point
└── App.css               # Global styles
```

## Authentication Flow

1. **Initial State**: App shows login form
2. **Login/Signup**: Users can switch between authentication modes
3. **Validation**: Gmail address validation and password requirements
4. **Success**: Redirects to dashboard with user data
5. **Persistence**: User session stored in localStorage
6. **Logout**: Clears session and returns to auth screen

## API Integration

The authentication system is currently set up with mock API calls. To integrate with your backend:

1. Update the API endpoints in `Auth.tsx`
2. Replace mock responses with actual API calls
3. Implement proper error handling
4. Add JWT token management

## Deployment

### Build for Production
```bash
npm run build
```

### Deploy Options
- **Vercel**: `npm install -g vercel && vercel`
- **Netlify**: Drag and drop `build` folder
- **Docker**: Use the provided Dockerfile
- **Static Hosting**: Upload `build` folder to any static host

## Development

### Available Scripts
- `npm start` - Start development server
- `npm run build` - Build for production
- `npm test` - Run tests
- `npm run eject` - Eject from Create React App

### Code Style
- TypeScript for type safety
- Functional components with hooks
- CSS modules for styling
- Responsive design principles

## Contributing

1. Follow the existing code style
2. Add TypeScript types for new features
3. Ensure mobile responsiveness
4. Test authentication flows thoroughly

## License

This project is part of the Foxit Challenge hackathon.
