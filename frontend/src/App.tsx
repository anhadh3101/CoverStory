import React, { useState } from 'react';
import { useAuth0 } from '@auth0/auth0-react';
import './App.css';
import Dashboard from './components/Dashboard';

interface UserData {
  email: string;
  token?: string;
}

function App() {
  const { isAuthenticated, user, isLoading, loginWithRedirect, logout } = useAuth0();
  const [localUser, setLocalUser] = useState<UserData | null>(null);

  const handleLogout = () => {
    setLocalUser(null);
    localStorage.removeItem('user');
    logout({ logoutParams: { returnTo: window.location.origin } });
  };

  // Check if user is already logged in (from localStorage)
  React.useEffect(() => {
    const savedUser = localStorage.getItem('user');
    if (savedUser) {
      try {
        setLocalUser(JSON.parse(savedUser));
      } catch (error) {
        console.error('Error parsing saved user data:', error);
        localStorage.removeItem('user');
      }
    }
  }, []);

  // Handle Auth0 authentication
  React.useEffect(() => {
    if (isAuthenticated && user) {
      // Debug: Log the full user object to see what Auth0 provides
      console.log('🔍 Auth0 User Object:', user);
      console.log('📋 Available user properties:', Object.keys(user));
      console.log('📧 Email value:', user.email);
      console.log('👤 Username value:', user.username);
      console.log('🏷️ Name value:', user.name);
      console.log('🎭 Nickname value:', user.nickname);
      console.log('🆔 Sub value:', user.sub);
      
      // Extract user ID from sub (format: provider|user_id)
      const userId = user.sub ? user.sub.split('|')[1] : 'user';
      
      // Create fallback email if none provided
      const userEmail = user.email || `user-${userId}@example.com`;
      
      const auth0UserData: UserData = {
        email: userEmail,
        token: user.sub // Auth0 user ID as token
      };
      
      // Debug: Log the processed user data
      console.log('✅ Processed User Data:', auth0UserData);
      
      setLocalUser(auth0UserData);
      localStorage.setItem('user', JSON.stringify(auth0UserData));
    }
  }, [isAuthenticated, user]);

  // Show loading state while Auth0 is initializing
  if (isLoading) {
    return (
      <div style={{ 
        display: 'flex', 
        flexDirection: 'column',
        justifyContent: 'center', 
        alignItems: 'center', 
        height: '100vh',
        background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
        color: 'white',
        fontFamily: 'Arial, sans-serif'
      }}>
        <div style={{
          width: '60px',
          height: '60px',
          border: '4px solid rgba(255, 255, 255, 0.3)',
          borderTop: '4px solid white',
          borderRadius: '50%',
          animation: 'spin 1s linear infinite',
          marginBottom: '20px'
        }}></div>
        <h2 style={{ margin: '0 0 10px 0', fontSize: '24px', fontWeight: '300' }}>
          CoverStory
        </h2>
        <p style={{ margin: '0', fontSize: '16px', opacity: '0.8' }}>
          Initializing your experience...
        </p>
        <style>{`
          @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
          }
        `}</style>
      </div>
    );
  }

  // If not authenticated, redirect to Auth0 login
  if (!isAuthenticated) {
    loginWithRedirect();
    return (
      <div style={{ 
        display: 'flex', 
        flexDirection: 'column',
        justifyContent: 'center', 
        alignItems: 'center', 
        height: '100vh',
        background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
        color: 'white',
        fontFamily: 'Arial, sans-serif'
      }}>
        <div style={{
          width: '50px',
          height: '50px',
          border: '3px solid rgba(255, 255, 255, 0.3)',
          borderTop: '3px solid white',
          borderRadius: '50%',
          animation: 'spin 1s linear infinite',
          marginBottom: '20px'
        }}></div>
        <h2 style={{ margin: '0 0 10px 0', fontSize: '22px', fontWeight: '300' }}>
          Welcome to CoverStory
        </h2>
        <p style={{ margin: '0', fontSize: '16px', opacity: '0.8' }}>
          Redirecting to secure login...
        </p>
        <style>{`
          @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
          }
        `}</style>
      </div>
    );
  }

  return (
    <div className="App">
      {localUser ? (
        <Dashboard userData={localUser} onLogout={handleLogout} />
      ) : (
        <div style={{ 
          display: 'flex', 
          flexDirection: 'column',
          justifyContent: 'center', 
          alignItems: 'center', 
          height: '100vh',
          background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
          color: 'white',
          fontFamily: 'Arial, sans-serif'
        }}>
          <div style={{
            width: '40px',
            height: '40px',
            border: '3px solid rgba(255, 255, 255, 0.3)',
            borderTop: '3px solid white',
            borderRadius: '50%',
            animation: 'spin 1s linear infinite',
            marginBottom: '20px'
          }}></div>
          <h2 style={{ margin: '0 0 10px 0', fontSize: '20px', fontWeight: '300' }}>
            Setting up your account...
          </h2>
          <p style={{ margin: '0', fontSize: '14px', opacity: '0.8' }}>
            Please wait while we prepare your dashboard
          </p>
          <style>{`
            @keyframes spin {
              0% { transform: rotate(0deg); }
              100% { transform: rotate(360deg); }
            }
          `}</style>
        </div>
      )}
    </div>
  );
}

export default App;
