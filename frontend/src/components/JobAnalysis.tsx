import React, { useState } from 'react';
import './JobAnalysis.css';

interface JobAnalysisProps {
  onBack: () => void;
}

interface AnalysisResult {
  analysis: string;
  recommendations: string[];
  match_score: number;
}

const JobAnalysis: React.FC<JobAnalysisProps> = ({ onBack }) => {
  const [resumeFile, setResumeFile] = useState<File | null>(null);
  const [jobDescription, setJobDescription] = useState('');
  const [resumeUrl, setResumeUrl] = useState<string>('');
  const [isUploading, setIsUploading] = useState(false);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analysisResult, setAnalysisResult] = useState<AnalysisResult | null>(null);
  const [error, setError] = useState('');

  const handleFileChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file && file.type === 'application/pdf') {
      setResumeFile(file);
      setError('');
    } else {
      setError('Please select a valid PDF file');
      setResumeFile(null);
    }
  };

  const uploadResume = async () => {
    if (!resumeFile) {
      setError('Please select a resume file first');
      return;
    }

    setIsUploading(true);
    setError('');

    try {
      const formData = new FormData();
      formData.append('file', resumeFile);

      const response = await fetch('http://localhost:8000/api/upload/resume', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error('Upload failed');
      }

      const result = await response.json();
      setResumeUrl(result.resume_url);
      setError('');
    } catch (err) {
      setError('Failed to upload resume. Please try again.');
      console.error('Upload error:', err);
    } finally {
      setIsUploading(false);
    }
  };

  const analyzeJobMatch = async () => {
    if (!resumeUrl || !jobDescription.trim()) {
      setError('Please upload a resume and enter a job description');
      return;
    }

    setIsAnalyzing(true);
    setError('');

    try {
      const response = await fetch('http://localhost:8000/api/analyze/job-match', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          resume_url: resumeUrl,
          job_description: jobDescription,
        }),
      });

      if (!response.ok) {
        throw new Error('Analysis failed');
      }

      const result = await response.json();
      setAnalysisResult(result);
      setError('');
    } catch (err) {
      setError('Failed to analyze job match. Please try again.');
      console.error('Analysis error:', err);
    } finally {
      setIsAnalyzing(false);
    }
  };

  const resetForm = () => {
    setResumeFile(null);
    setJobDescription('');
    setResumeUrl('');
    setAnalysisResult(null);
    setError('');
  };

  return (
    <div className="job-analysis-container">
      <div className="job-analysis-header">
        <button onClick={onBack} className="back-button">
          ← Back to Dashboard
        </button>
        <h1>Job Analysis</h1>
        <p>Upload your resume and analyze it against job descriptions</p>
      </div>

      <div className="job-analysis-content">
        {/* Resume Upload Section */}
        <div className="upload-section">
          <h2>Step 1: Upload Resume</h2>
          <div className="file-upload-area">
            <input
              type="file"
              accept=".pdf"
              onChange={handleFileChange}
              className="file-input"
              id="resume-upload"
            />
            <label htmlFor="resume-upload" className="file-upload-label">
              {resumeFile ? resumeFile.name : 'Choose PDF file'}
            </label>
          </div>
          
          {resumeFile && (
            <button
              onClick={uploadResume}
              disabled={isUploading}
              className="upload-button"
            >
              {isUploading ? 'Uploading...' : 'Upload Resume'}
            </button>
          )}

          {resumeUrl && (
            <div className="upload-success">
              ✅ Resume uploaded successfully!
            </div>
          )}
        </div>

        {/* Job Description Section */}
        <div className="job-description-section">
          <h2>Step 2: Enter Job Description</h2>
          <textarea
            value={jobDescription}
            onChange={(e) => setJobDescription(e.target.value)}
            placeholder="Paste the job description here..."
            className="job-description-input"
            rows={8}
          />
        </div>

        {/* Analysis Button */}
        {resumeUrl && jobDescription.trim() && (
          <div className="analysis-section">
            <button
              onClick={analyzeJobMatch}
              disabled={isAnalyzing}
              className="analyze-button"
            >
              {isAnalyzing ? 'Analyzing...' : 'Analyze Job Match'}
            </button>
          </div>
        )}

        {/* Error Display */}
        {error && (
          <div className="error-message">
            {error}
          </div>
        )}

        {/* Results Display */}
        {analysisResult && (
          <div className="results-section">
            <h2>Analysis Results</h2>
            
            <div className="match-score">
              <h3>Match Score</h3>
              <div className="score-display">
                {Math.round(analysisResult.match_score * 100)}%
              </div>
            </div>

            <div className="analysis-details">
              <h3>Detailed Analysis</h3>
              <p>{analysisResult.analysis}</p>
            </div>

            <div className="recommendations">
              <h3>Recommendations</h3>
              <ul>
                {analysisResult.recommendations.map((rec, index) => (
                  <li key={index}>{rec}</li>
                ))}
              </ul>
            </div>

            <button onClick={resetForm} className="reset-button">
              Start New Analysis
            </button>
          </div>
        )}
      </div>
    </div>
  );
};

export default JobAnalysis;
