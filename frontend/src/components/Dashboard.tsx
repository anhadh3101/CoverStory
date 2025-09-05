import React, { useState, useEffect } from 'react';
import { useAuth0 } from '@auth0/auth0-react';
import './Dashboard.css';

const BACKEND_URL = 'http://127.0.0.1:5050/api';

interface DashboardProps {
  userData: { email: string; token?: string };
  onLogout: () => void;
}

interface Chat {
  id: number;
  thread_id: string;
  title: string;
  created_at: string;
  updated_at: string;
  latest_response: string | null;
}

const Dashboard: React.FC<DashboardProps> = ({ userData, onLogout }) => {
  const { getAccessTokenSilently } = useAuth0();
  
  // Chat State
  const [chats, setChats] = useState<Chat[]>([]);
  const [selectedChat, setSelectedChat] = useState<Chat | null>(null);
  const [isLoadingChats, setIsLoadingChats] = useState(false);
  const [isLoadingChatDetails, setIsLoadingChatDetails] = useState(false);
  
  // Job Description State
  const [title, setTitle] = useState('');
  const [jobDescription, setJobDescription] = useState('');
  const [submissionResult, setSubmissionResult] = useState<string>('');
  const [error, setError] = useState('');
  
  // Analysis Results State
  const [analysisResults, setAnalysisResults] = useState<any>(null);
  
  // Chat Prompt State
  const [chatPrompt, setChatPrompt] = useState('');
  const [isSubmittingPrompt, setIsSubmittingPrompt] = useState(false);
  
  // PDF Generation State
  const [isGeneratingPDF, setIsGeneratingPDF] = useState(false);
  
  // Cover Letter Edit State
  const [coverLetterContent, setCoverLetterContent] = useState('');
  
  // Contact Information State
  const [senderName, setSenderName] = useState('');
  const [senderAddress, setSenderAddress] = useState('');
  const [senderEmail, setSenderEmail] = useState('');
  const [receiverName, setReceiverName] = useState('');
  const [receiverTitle, setReceiverTitle] = useState('');
  const [receiverAddress, setReceiverAddress] = useState('');
  
  // Resume Upload State
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadStatus, setUploadStatus] = useState<string>('');
  const [uploadError, setUploadError] = useState<string>('');
  const [uploadedResumeName, setUploadedResumeName] = useState<string>('');

  // Helper function to get access token and make authenticated requests
  const getAuthHeaders = async (): Promise<Record<string, string>> => {
    try {
      const token = await getAccessTokenSilently();
      return {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      };
    } catch (error) {
      console.error('Failed to get access token:', error);
      return {
        'Content-Type': 'application/json'
      };
    }
  };

  // Load user's chats and resume on component mount
  useEffect(() => {
    loadUserChats();
    loadUserResume();
  }, []);

  const loadUserChats = async () => {
    setIsLoadingChats(true);
    try {
      const headers = await getAuthHeaders();
      const response = await fetch(`${BACKEND_URL}/chats?email=${encodeURIComponent(userData.email)}`, {
        method: 'GET',
        headers: headers
      });
      
      if (response.ok) {
        const data = await response.json();
        setChats(data.chats || []);
      } else if (response.status === 401) {
        console.error('Unauthorized - token may be invalid');
        // Handle unauthorized access
      }
    } catch (error) {
      console.error('Failed to load chats:', error);
    } finally {
      setIsLoadingChats(false);
    }
  };

  const loadUserResume = async () => {
    try {
      const headers = await getAuthHeaders();
      const response = await fetch(`${BACKEND_URL}/user/resume?email=${encodeURIComponent(userData.email)}`, {
        method: 'GET',
        headers: headers
      });
      
      if (response.ok) {
        const data = await response.json();
        if (data.success && data.has_resume && data.resume) {
          setUploadedResumeName(data.resume);
        } else {
          setUploadedResumeName('');
        }
      } else if (response.status === 401) {
        console.error('Unauthorized - token may be invalid');
      }
    } catch (error) {
      console.error('Failed to load user resume:', error);
    }
  };

  const fetchUpdatedChats = async (): Promise<Chat[]> => {
    try {
      const headers = await getAuthHeaders();
      const response = await fetch(`${BACKEND_URL}/chats?email=${encodeURIComponent(userData.email)}`, {
        method: 'GET',
        headers: headers
      });
      
      if (response.ok) {
        const data = await response.json();
        return data.chats || [];
      }
      return [];
    } catch (error) {
      console.error('Failed to fetch updated chats:', error);
      return [];
    }
  };

  const handleChatSelect = async (chat: Chat) => {
    setSelectedChat(chat);
    setTitle(chat.title);
    setIsLoadingChatDetails(true);
    
    // Make API call to get detailed chat data using thread_id
    try {
      const headers = await getAuthHeaders();
      const response = await fetch(`${BACKEND_URL}/chat/${chat.thread_id}`, {
        method: 'GET',
        headers: headers
      });
      
      if (response.ok) {
        const data = await response.json();
        
        // Set the job description from the chat data
        if (data.chat && data.chat.job_description) {
          setJobDescription(data.chat.job_description);
        }
        
        // Set the analysis results from the response (cover letter)
        if (data.chat && data.chat.response) {
          // The response is now the cover letter directly
          setAnalysisResults(data.chat.response);
          setCoverLetterContent(data.chat.response);
        }
      } else if (response.status === 401) {
        console.error('Unauthorized - token may be invalid');
      } else {
        console.error('Failed to load chat details');
      }
    } catch (error) {
      console.error('Failed to load chat details:', error);
    } finally {
      setIsLoadingChatDetails(false);
    }
  };

  const handleNewChat = () => {
    setSelectedChat(null);
    setTitle('');
    setJobDescription('');
    setAnalysisResults(null);
    setCoverLetterContent('');
    setError('');
    setSubmissionResult('');
    setSelectedFile(null);
    setUploadStatus('');
    setUploadError('');
    setSenderName('');
    setSenderAddress('');
    setSenderEmail('');
    setReceiverName('');
    setReceiverTitle('');
    setReceiverAddress('');
    // Note: uploadedResumeName is not cleared as it's user-specific, not chat-specific
  };

  // File upload handlers
  const handleFileSelect = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      // Validate file type
      if (file.type !== 'application/pdf') {
        setUploadError('Please select a PDF file only.');
        return;
      }
      
      // Validate file size (max 10MB)
      if (file.size > 10 * 1024 * 1024) {
        setUploadError('File size must be less than 10MB.');
        return;
      }
      
      setSelectedFile(file);
      setUploadError('');
      setUploadStatus('');
    }
  };

  const handleFileUpload = async () => {
    if (!selectedFile) {
      setUploadError('Please select a file to upload.');
      return;
    }

    setIsUploading(true);
    setUploadProgress(0);
    setUploadError('');
    setUploadStatus('');

    try {
      const headers = await getAuthHeaders();
      const formData = new FormData();
      formData.append('resume', selectedFile);
      formData.append('email', userData.email);

      const response = await fetch(`${BACKEND_URL}/uploadResume`, {
        method: 'POST',
        headers: {
          'Authorization': headers['Authorization']
        },
        body: formData,
      });

      if (!response.ok) {
        if (response.status === 401) {
          throw new Error('Unauthorized - please log in again');
        }
        throw new Error('Upload failed');
      }

      const result = await response.json();
      
      if (result.success) {
        setUploadStatus('Resume uploaded successfully!');
        setUploadProgress(100);
        setUploadedResumeName(result.data.filename);
        // Optionally clear the selected file after successful upload
        // setSelectedFile(null);
      } else {
        setUploadError(result.error || 'Upload failed');
      }
    } catch (err) {
      setUploadError('Failed to upload resume. Please try again.');
      console.error('Upload error:', err);
    } finally {
      setIsUploading(false);
    }
  };

  const handleFileRemove = () => {
    setSelectedFile(null);
    setUploadProgress(0);
    setUploadStatus('');
    setUploadError('');
    setUploadedResumeName('');
  };

  const handlePromptSubmit = async () => {
    const trimmedChatPrompt = chatPrompt.trim();
    const trimmedJobDescription = jobDescription.trim();

    // Prevent submission if prompt, job description, and results are all empty
    if (!trimmedChatPrompt && !trimmedJobDescription && !analysisResults) return;

    // Call generateLetter if any of these are not empty:
    // - Chat prompt, Job description, or Analysis results
    if (trimmedChatPrompt || trimmedJobDescription || analysisResults) {
      await generateLetter();
      return;
    }
  };

  const generateLetter = async () => {
    const trimmedTitle = title.trim();
    const trimmedJobDescription = jobDescription.trim();
    const trimmedChatPrompt = chatPrompt.trim();

    // Clear previous errors
    setError('');
    
    // Validate title
    if (!trimmedTitle) {
      setError('Title is required. Please enter a title for your cover letter.');
      return;
    }
    
    if (trimmedTitle.length < 3) {
      setError('Title must be at least 3 characters long. Please provide a more specific title.');
      return;
    }

    // Check for duplicate titles (only for new chats)
    if (!selectedChat) {
      const existingChat = chats.find(chat => 
        chat.title.toLowerCase() === trimmedTitle.toLowerCase()
      );
      if (existingChat) {
        setError('A chat with this title already exists. Please choose a different title.');
        return;
      }
    }
    
    // Validate job description
    if (!trimmedJobDescription) {
      setError('Job description is required. Please paste the complete job description including responsibilities, requirements, and skills needed.');
      return;
    }
    
    if (trimmedJobDescription.length < 50) {
      setError('Job description seems too short. Please provide a more detailed description including key requirements, responsibilities, and skills.');
      return;
    }

    setIsSubmittingPrompt(true);
    setError('');

    try {
      const headers = await getAuthHeaders();
      const response = await fetch(`${BACKEND_URL}/generateLetter`, {
        method: 'POST',
        headers: headers,
        body: JSON.stringify({
          title: trimmedTitle,
          job_description: trimmedJobDescription,
          chat_prompt: trimmedChatPrompt,
          email: userData.email,
          thread_id: selectedChat?.thread_id || null,
        }),
      });

      if (!response.ok) {
        if (response.status === 401) {
          throw new Error('Unauthorized - please log in again');
        }
        throw new Error('Failed to submit job description');
      }

      const result = await response.json();
      
      if (result.success) {
        // The result.data is now the cover letter directly
        setAnalysisResults(result.data);
        setCoverLetterContent(result.data);
        setSubmissionResult('Cover letter generated successfully!');
        setError('');
        
        // Reload chats to show the new/updated chat
        await loadUserChats();
        
        // Auto-select the chat that was just created/updated
        if (!selectedChat) {
          // This was a new chat, find and select it from the updated chats
          const updatedChats = await fetchUpdatedChats();
          const newChat = updatedChats.find(chat => chat.title === trimmedTitle);
          if (newChat) {
            setSelectedChat(newChat);
          }
        }
      } else {
        setError(result.error || 'Cover letter generation failed');
      }
    } catch (err) {
      setError('Failed to analyze job. Please try again.');
      console.error('Analysis error:', err);
    } finally {
      setIsSubmittingPrompt(false);
    }
  };

  const handleGeneratePDF = async () => {
    // Validate required fields
    if (!coverLetterContent.trim()) {
      setError('Please generate a cover letter first before creating a PDF.');
      return;
    }

    if (!senderName.trim() || !senderEmail.trim()) {
      setError('Please fill in your name and email address before generating PDF.');
      return;
    }

    setIsGeneratingPDF(true);
    setError('');

    try {
      const headers = await getAuthHeaders();
      const response = await fetch(`${BACKEND_URL}/generatePDF`, {
        method: 'POST',
        headers: headers,
        body: JSON.stringify({
          // Cover letter content
          cover_letter: coverLetterContent,
          
          // Sender information
          sender_name: senderName,
          sender_address: senderAddress,
          sender_email: senderEmail,
          
          // Receiver information
          receiver_name: receiverName,
          receiver_title: receiverTitle,
          receiver_address: receiverAddress,
          
          // Job details
          job_title: title,
          job_description: jobDescription,
          
          // User email for identification
          email: userData.email
        }),
      });

      if (!response.ok) {
        if (response.status === 401) {
          throw new Error('Unauthorized - please log in again');
        }
        throw new Error('Failed to generate PDF');
      }

      // Handle PDF download
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.style.display = 'none';
      a.href = url;
      a.download = `cover_letter_${title.replace(/[^a-zA-Z0-9]/g, '_')}.pdf`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);

      setSubmissionResult('PDF generated and downloaded successfully!');
    } catch (err) {
      setError('Failed to generate PDF. Please try again.');
      console.error('PDF generation error:', err);
    } finally {
      setIsGeneratingPDF(false);
    }
  };

  const resetForm = () => {
    setTitle('');
    setJobDescription('');
    setSubmissionResult('');
    setError('');
    setAnalysisResults(null);
    setCoverLetterContent('');
    setSelectedChat(null);
    setChatPrompt('');
    setSenderName('');
    setSenderAddress('');
    setSenderEmail('');
    setReceiverName('');
    setReceiverTitle('');
    setReceiverAddress('');
  };

  return (
    <div className="dashboard-container">
      {/* Main Content */}
      <div className="main-content">
        <div className="dashboard-header">
          <h1>CoverStory</h1>
          <div className="user-info">
            <span>{userData.email}</span>
            
            {/* Resume Upload Section */}
            <div className="header-resume-section">
              {uploadedResumeName ? (
                <div className="resume-info">
                  <span className="resume-icon">📄</span>
                  <span className="resume-name">{uploadedResumeName}</span>
                  <button
                    onClick={() => {
                      setSelectedFile(null);
                      setUploadedResumeName('');
                      setUploadStatus('');
                      setUploadError('');
                    }}
                    className="remove-resume-btn"
                    title="Remove resume"
                  >
                    ✕
                  </button>
                </div>
              ) : (
                <div className="resume-upload-compact">
                  <input
                    type="file"
                    id="header-resume-upload"
                    accept=".pdf"
                    onChange={handleFileSelect}
                    className="file-input-hidden"
                    disabled={isUploading}
                  />
                  <label htmlFor="header-resume-upload" className="upload-label-compact">
                    <span className="upload-icon">📄</span>
                    <span className="upload-text">Upload Resume</span>
                  </label>
                  {selectedFile && (
                    <div className="file-actions-compact">
                      <button
                        onClick={handleFileUpload}
                        disabled={isUploading}
                        className="upload-btn-compact"
                      >
                        {isUploading ? '⏳' : '⬆️'}
                      </button>
                      <button
                        onClick={handleFileRemove}
                        disabled={isUploading}
                        className="remove-btn-compact"
                      >
                        ✕
                      </button>
                    </div>
                  )}
                </div>
              )}
              
              {/* Upload Status Messages */}
              {uploadStatus && (
                <div className="upload-status-compact success">
                  {uploadStatus}
                </div>
              )}
              {uploadError && (
                <div className="upload-status-compact error">
                  {uploadError}
                </div>
              )}
            </div>
            
            <button onClick={onLogout} className="logout-button">
              Sign Out
            </button>
          </div>
        </div>
        
        <div className="dashboard-content">
          {/* Split Screen Layout */}
          <div className="split-layout">
            {/* Chat Sidebar */}
            <div className="chat-sidebar">
              <div className="sidebar-header">
                <button onClick={handleNewChat} className="new-chat-button">
                  + New Chat
                </button>
              </div>
              
              <div className="chat-list">
                {isLoadingChats ? (
                  <div className="loading-chats">Loading chats...</div>
                ) : chats.length === 0 ? (
                  <div className="no-chats">No chats yet. Create your first analysis!</div>
                ) : (
                  chats.map((chat) => (
                    <div
                      key={chat.id}
                      className={`chat-item ${selectedChat?.id === chat.id ? 'active' : ''}`}
                      onClick={() => handleChatSelect(chat)}
                    >
                      <div className="chat-title">{chat.title}</div>
                      <div className="chat-date">
                        {new Date(chat.updated_at).toLocaleDateString()}
                      </div>
                    </div>
                  ))
                )}
              </div>
            </div>
            {/* Left Side - Job Description Input */}
            <div className="left-panel">
              <div className="input-panel">
                <h2>Job Details</h2>
                <p>Enter job details to analyze and generate your cover letter</p>
                

                
                <div className="form-group">
                  <label htmlFor="title">
                    Title <span className="required">*</span>
                  </label>
                  <input
                    type="text"
                    id="title"
                    value={title}
                    onChange={(e) => setTitle(e.target.value)}
                    placeholder="Give your cover letter a title"
                    className={`title-input ${!title.trim() && title !== '' ? 'error' : ''}`}
                    required
                  />
                  {!title.trim() && title !== '' && (
                    <span className="field-error">Title is required</span>
                  )}
                </div>
                
                <div className="form-group">
                  <label htmlFor="job-description">
                    Job Description <span className="required">*</span>
                  </label>
                  <textarea
                    id="job-description"
                    value={jobDescription}
                    onChange={(e) => setJobDescription(e.target.value)}
                    placeholder="Enter the job description"
                    className={`job-description-textarea ${!jobDescription.trim() && jobDescription !== '' ? 'error' : ''}`}
                    rows={12}
                    required
                  />
                  {!jobDescription.trim() && jobDescription !== '' && (
                    <span className="field-error">Job description is required</span>
                  )}
                  <div className="character-counter">
                    <span className={`counter ${jobDescription.length < 50 ? 'warning' : 'success'}`}>
                      {jobDescription.length} characters
                    </span>
                    <span className="counter-hint">
                      {jobDescription.length < 50 ? 'Minimum 50 characters recommended' : 'Good length!'}
                    </span>
                  </div>
                </div>
                
                <div className="button-group">
                  <button
                    onClick={resetForm}
                    className="reset-button"
                  >
                    Clear
                  </button>
                </div>

                {error && (
                  <div className="error-message">
                    {error}
                  </div>
                )}

                {submissionResult && (
                  <div className="success-message">
                    {submissionResult}
                  </div>
                )}
              </div>
            </div>

            {/* Right Side - Results Display */}
            <div className="right-panel">
              <div className="results-panel">
                <div className="results-header">
                  <h2>Cover Letter</h2>
                  <button
                    onClick={handleGeneratePDF}
                    disabled={isGeneratingPDF || !coverLetterContent.trim()}
                    className="generate-pdf-button"
                    title="Generate PDF of cover letter"
                  >
                    {isGeneratingPDF ? 'Generating...' : '📄 Generate PDF'}
                  </button>
                </div>
                
                {/* Contact Information Section */}
                <div className="contact-info-section">
                  <h3>Contact Information</h3>
                  <div className="contact-info-grid">
                    {/* Sender Information */}
                    <div className="sender-info">
                      <h4>Sender Information</h4>
                      <div className="form-group">
                        <label htmlFor="sender-name">Name</label>
                        <input
                          type="text"
                          id="sender-name"
                          value={senderName}
                          onChange={(e) => setSenderName(e.target.value)}
                          placeholder="Your full name"
                          className="contact-input"
                        />
                      </div>
                      <div className="form-group">
                        <label htmlFor="sender-address">Address</label>
                        <textarea
                          id="sender-address"
                          value={senderAddress}
                          onChange={(e) => setSenderAddress(e.target.value)}
                          placeholder="Your address"
                          className="contact-textarea"
                          rows={3}
                        />
                      </div>
                      <div className="form-group">
                        <label htmlFor="sender-email">Email</label>
                        <input
                          type="email"
                          id="sender-email"
                          value={senderEmail}
                          onChange={(e) => setSenderEmail(e.target.value)}
                          placeholder="your.email@example.com"
                          className="contact-input"
                        />
                      </div>
                    </div>
                    
                    {/* Receiver Information */}
                    <div className="receiver-info">
                      <h4>Receiver Information</h4>
                      <div className="form-group">
                        <label htmlFor="receiver-name">Name</label>
                        <input
                          type="text"
                          id="receiver-name"
                          value={receiverName}
                          onChange={(e) => setReceiverName(e.target.value)}
                          placeholder="Hiring Manager's name"
                          className="contact-input"
                        />
                      </div>
                      <div className="form-group">
                        <label htmlFor="receiver-title">Title</label>
                        <input
                          type="text"
                          id="receiver-title"
                          value={receiverTitle}
                          onChange={(e) => setReceiverTitle(e.target.value)}
                          placeholder="Hiring Manager, HR Director, etc."
                          className="contact-input"
                        />
                      </div>
                      <div className="form-group">
                        <label htmlFor="receiver-address">Company Address</label>
                        <textarea
                          id="receiver-address"
                          value={receiverAddress}
                          onChange={(e) => setReceiverAddress(e.target.value)}
                          placeholder="Company address"
                          className="contact-textarea"
                          rows={3}
                        />
                      </div>
                    </div>
                  </div>
                </div>
                
                {/* Chat Prompt Input */}
                <div className="chat-prompt-section">
                  <div className="form-group">
                    <label htmlFor="chat-prompt">
                      Refine your cover letter
                    </label>
                    <div className="chat-prompt-container">
                      <textarea
                        id="chat-prompt"
                        value={chatPrompt}
                        onChange={(e) => setChatPrompt(e.target.value)}
                        placeholder="Ask to make it more professional, add specific skills, change tone, etc..."
                        className="chat-prompt-input"
                        rows={3}
                        disabled={isSubmittingPrompt}
                      />
                      <button
                        onClick={handlePromptSubmit}
                        disabled={
                          isSubmittingPrompt || (!chatPrompt.trim() && !jobDescription.trim() && !analysisResults)
                        }
                        className="chat-prompt-submit"
                      >
                        {isSubmittingPrompt ? 'Sending...' : 'Send'}
                      </button>
                    </div>
                  </div>
                </div>
                
                {isLoadingChatDetails ? (
                  <div className="loading-chat-details">
                    <div className="loading-spinner">⏳</div>
                    <p>Loading chat details...</p>
                  </div>
                ) : analysisResults ? (
                  <div className="analysis-results">
                    <div className="result-header">
                      <h3>Cover Letter</h3>
                      <div className="cover-letter-actions">
                        <button 
                          className="copy-button"
                          onClick={() => {
                            navigator.clipboard.writeText(coverLetterContent);
                            // You could add a toast notification here
                          }}
                          title="Copy to clipboard"
                        >
                          📋 Copy
                        </button>
                      </div>
                    </div>
                    
                    <div className="cover-letter-content">
                      <textarea
                        className="cover-letter-edit"
                        value={coverLetterContent}
                        onChange={(e) => setCoverLetterContent(e.target.value)}
                        placeholder="Your cover letter will appear here..."
                      />
                    </div>
                    
                    <div className="result-footer">
                      <small>Generated at: {new Date().toLocaleString()}</small>
                    </div>
                  </div>
                ) : (
                  <div className="results-placeholder">
                    <div className="placeholder-icon">📝</div>
                    <h3>No Cover Letter Yet</h3>
                    <p>Submit a job description to generate your cover letter</p>
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;