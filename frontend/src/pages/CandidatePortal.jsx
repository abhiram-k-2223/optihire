import React, { useState, useEffect } from 'react';
import { useAuth } from '../utils/AuthContext';
import { resumesAPI, jobsAPI } from '../utils/api';
import { Upload, FileText, Briefcase, User, LogOut, CheckCircle } from 'lucide-react';

export default function CandidatePortal() {
    const { user, logout } = useAuth();
    const [resumes, setResumes] = useState([]);
    const [jobs, setJobs] = useState([]);
    const [uploading, setUploading] = useState(false);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetchData();
    }, []);

    const fetchData = async () => {
        try {
            const [resumesRes, jobsRes] = await Promise.all([
                resumesAPI.getMyResumes(),
                jobsAPI.getAll({ status: 'active' })
            ]);
            setResumes(resumesRes.data.resumes);
            setJobs(jobsRes.data.jobs);
        } catch (error) {
            console.error('Error fetching data:', error);
        } finally {
            setLoading(false);
        }
    };

    const handleFileUpload = async (e) => {
        const file = e.target.files[0];
        if (!file) return;

        const formData = new FormData();
        formData.append('file', file);

        setUploading(true);
        try {
            await resumesAPI.upload(formData);
            await fetchData();
            alert('Resume uploaded and parsed successfully!');
        } catch (error) {
            alert(error.response?.data?.error || 'Upload failed');
        } finally {
            setUploading(false);
        }
    };

    return (
        <div className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50 dark:from-slate-900 dark:to-slate-800">
            {/* Header */}
            <header className="bg-white dark:bg-slate-800 shadow-sm border-b border-slate-200 dark:border-slate-700">
                <div className="max-w-7xl mx-auto px-4 py-4 flex justify-between items-center">
                    <div className="flex items-center gap-4">
                        <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-primary-500 to-secondary-500 flex items-center justify-center">
                            <User className="w-6 h-6 text-white" />
                        </div>
                        <div>
                            <h1 className="text-2xl font-bold gradient-text">OptiHire</h1>
                            <p className="text-sm text-slate-600 dark:text-slate-400">Candidate Portal</p>
                        </div>
                    </div>
                    <div className="flex items-center gap-4">
                        <div className="text-right">
                            <p className="text-sm font-medium">{user?.full_name}</p>
                            <p className="text-xs text-slate-600 dark:text-slate-400">Job Seeker</p>
                        </div>
                        <button onClick={logout} className="btn btn-outline">
                            <LogOut className="w-4 h-4" />
                        </button>
                    </div>
                </div>
            </header>

            <div className="max-w-7xl mx-auto px-4 py-8">
                {/* Upload Resume Section */}
                <div className="card-elevated p-8 mb-8">
                    <h2 className="text-2xl font-bold mb-4">Upload Your Resume</h2>
                    <p className="text-slate-600 dark:text-slate-400 mb-6">
                        Upload your resume in PDF or DOCX format. Our AI will extract your skills, experience, and education.
                    </p>

                    <label className="block">
                        <div className="border-2 border-dashed border-primary-300 dark:border-primary-700 rounded-lg p-8 text-center cursor-pointer hover:border-primary-500 transition-colors">
                            <Upload className="w-12 h-12 mx-auto text-primary-600 mb-4" />
                            <p className="text-lg font-medium mb-2">
                                {uploading ? 'Uploading...' : 'Click to upload or drag and drop'}
                            </p>
                            <p className="text-sm text-slate-600 dark:text-slate-400">PDF or DOCX (max 16MB)</p>
                            <input
                                type="file"
                                className="hidden"
                                accept=".pdf,.docx"
                                onChange={handleFileUpload}
                                disabled={uploading}
                            />
                        </div>
                    </label>

                    {/* My Resumes */}
                    {resumes.length > 0 && (
                        <div className="mt-6">
                            <h3 className="text-lg font-bold mb-3">Your Resumes</h3>
                            <div className="space-y-2">
                                {resumes.map((resume) => (
                                    <div key={resume.id} className="flex items-center justify-between p-3 bg-slate-50 dark:bg-slate-700 rounded-lg">
                                        <div className="flex items-center gap-3">
                                            <FileText className="w-5 h-5 text-primary-600" />
                                            <div>
                                                <p className="font-medium">{resume.filename}</p>
                                                <p className="text-xs text-slate-600 dark:text-slate-400">
                                                    {resume.skills?.technical?.length || 0} skills detected
                                                </p>
                                            </div>
                                        </div>
                                        <CheckCircle className="w-5 h-5 text-success-500" />
                                    </div>
                                ))}
                            </div>
                        </div>
                    )}
                </div>

                {/* Available Jobs */}
                <div className="card p-6">
                    <h2 className="text-2xl font-bold mb-6">Available Positions</h2>

                    {loading ? (
                        <div className="flex justify-center py-12">
                            <div className="spinner"></div>
                        </div>
                    ) : jobs.length === 0 ? (
                        <div className="text-center py-12">
                            <Briefcase className="w-16 h-16 mx-auto text-slate-400 mb-4" />
                            <p className="text-slate-600 dark:text-slate-400">No jobs available at the moment</p>
                        </div>
                    ) : (
                        <div className="grid md:grid-cols-2 gap-4">
                            {jobs.slice(0, 6).map((job) => (
                                <JobCard key={job.id} job={job} hasResume={resumes.length > 0} />
                            ))}
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}

function JobCard({ job, hasResume }) {
    return (
        <div className="border border-slate-200 dark:border-slate-700 rounded-lg p-4 hover:shadow-md transition-shadow">
            <h3 className="text-lg font-bold mb-1">{job.title}</h3>
            <p className="text-sm text-slate-600 dark:text-slate-400 mb-3">{job.location}</p>
            <div className="flex flex-wrap gap-2 mb-3">
                {job.required_skills?.slice(0, 3).map((skill, idx) => (
                    <span key={idx} className="badge badge-primary text-xs">{skill}</span>
                ))}
            </div>
            <button
                className="btn btn-primary w-full text-sm"
                disabled={!hasResume}
            >
                {hasResume ? 'Apply Now' : 'Upload Resume to Apply'}
            </button>
        </div>
    );
}
