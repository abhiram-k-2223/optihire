import React, { useState, useEffect } from 'react';
import { useAuth } from '../utils/AuthContext';
import { jobsAPI, matchingAPI } from '../utils/api';
import { Briefcase, Users, TrendingUp, Plus, LogOut, FileText } from 'lucide-react';

export default function RecruiterDashboard() {
    const { user, logout } = useAuth();
    const [jobs, setJobs] = useState([]);
    const [loading, setLoading] = useState(true);
    const [activeTab, setActiveTab] = useState('jobs');

    useEffect(() => {
        fetchJobs();
    }, []);

    const fetchJobs = async () => {
        try {
            const response = await jobsAPI.getAll();
            setJobs(response.data.jobs);
        } catch (error) {
            console.error('Error fetching jobs:', error);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50 dark:from-slate-900 dark:to-slate-800">
            {/* Header */}
            <header className="bg-white dark:bg-slate-800 shadow-sm border-b border-slate-200 dark:border-slate-700">
                <div className="max-w-7xl mx-auto px-4 py-4 flex justify-between items-center">
                    <div className="flex items-center gap-4">
                        <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-primary-500 to-secondary-500 flex items-center justify-center">
                            <Briefcase className="w-6 h-6 text-white" />
                        </div>
                        <div>
                            <h1 className="text-2xl font-bold gradient-text">OptiHire</h1>
                            <p className="text-sm text-slate-600 dark:text-slate-400">Recruiter Dashboard</p>
                        </div>
                    </div>
                    <div className="flex items-center gap-4">
                        <div className="text-right">
                            <p className="text-sm font-medium">{user?.full_name}</p>
                            <p className="text-xs text-slate-600 dark:text-slate-400">{user?.company || 'Recruiter'}</p>
                        </div>
                        <button onClick={logout} className="btn btn-outline">
                            <LogOut className="w-4 h-4" />
                        </button>
                    </div>
                </div>
            </header>

            {/* Main Content */}
            <div className="max-w-7xl mx-auto px-4 py-8">
                {/* Stats Grid */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
                    <StatCard
                        icon={<Briefcase className="w-8 h-8" />}
                        label="Active Jobs"
                        value={jobs.filter(j => j.status === 'active').length}
                        gradient="from-blue-500 to-cyan-500"
                    />
                    <StatCard
                        icon={<Users className="w-8 h-8" />}
                        label="Total Candidates"
                        value="--"
                        gradient="from-purple-500 to-pink-500"
                    />
                    <StatCard
                        icon={<TrendingUp className="w-8 h-8" />}
                        label="Avg Match Score"
                        value="--"
                        gradient="from-green-500 to-emerald-500"
                    />
                </div>

                {/* Jobs List */}
                <div className="card p-6">
                    <div className="flex justify-between items-center mb-6">
                        <h2 className="text-2xl font-bold">Your Job Postings</h2>
                        <button className="btn btn-primary">
                            <Plus className="w-5 h-5 mr-2" />
                            Post New Job
                        </button>
                    </div>

                    {loading ? (
                        <div className="flex justify-center py-12">
                            <div className="spinner"></div>
                        </div>
                    ) : jobs.length === 0 ? (
                        <div className="text-center py-12">
                            <FileText className="w-16 h-16 mx-auto text-slate-400 mb-4" />
                            <p className="text-slate-600 dark:text-slate-400 text-lg">No jobs posted yet</p>
                            <p className="text-slate-500 dark:text-slate-500 text-sm mt-2">Create your first job posting to start receiving applications</p>
                        </div>
                    ) : (
                        <div className="space-y-4">
                            {jobs.map((job) => (
                                <JobCard key={job.id} job={job} />
                            ))}
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}

function StatCard({ icon, label, value, gradient }) {
    return (
        <div className="card p-6">
            <div className="flex items-center gap-4">
                <div className={`p-3 rounded-lg bg-gradient-to-br ${gradient} text-white`}>
                    {icon}
                </div>
                <div>
                    <p className="text-sm text-slate-600 dark:text-slate-400">{label}</p>
                    <p className="text-3xl font-bold">{value}</p>
                </div>
            </div>
        </div>
    );
}

function JobCard({ job }) {
    return (
        <div className="border border-slate-200 dark:border-slate-700 rounded-lg p-4 hover:shadow-md transition-shadow">
            <div className="flex justify-between items-start">
                <div className="flex-1">
                    <h3 className="text-lg font-bold mb-1">{job.title}</h3>
                    <p className="text-sm text-slate-600 dark:text-slate-400 mb-2">{job.location}</p>
                    <div className="flex flex-wrap gap-2">
                        {job.required_skills?.slice(0, 3).map((skill, idx) => (
                            <span key={idx} className="badge badge-primary text-xs">{skill}</span>
                        ))}
                    </div>
                </div>
                <div className="flex items-center gap-2">
                    <span className={`badge ${job.status === 'active' ? 'badge-success' : 'badge-warning'}`}>
                        {job.status}
                    </span>
                    <button className="btn btn-outline text-sm py-2">View Candidates</button>
                </div>
            </div>
        </div>
    );
}
