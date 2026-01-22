import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../utils/AuthContext';
import { UserPlus, Mail, Lock, User, Building2 } from 'lucide-react';

export default function Register() {
    const [formData, setFormData] = useState({
        email: '',
        password: '',
        full_name: '',
        role: 'candidate',
        company: ''
    });
    const [error, setError] = useState('');
    const [loading, setLoading] = useState(false);

    const { register } = useAuth();
    const navigate = useNavigate();

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        setLoading(true);

        try {
            await register(formData);
            navigate(formData.role === 'recruiter' ? '/recruiter/dashboard' : '/candidate/portal');
        } catch (err) {
            setError(err.response?.data?.error || 'Registration failed');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen flex items-center justify-center px-4 py-12">
            <div className="max-w-md w-full">
                <div className="card-elevated p-8 animate-fade-in">
                    <div className="text-center mb-8">
                        <div className="inline-flex items-center justify-center w-16 h-16 bg-gradient-to-br from-primary-500 to-secondary-500 rounded-full mb-4 shadow-glow">
                            <UserPlus className="w-8 h-8 text-white" />
                        </div>
                        <h2 className="text-3xl font-bold gradient-text">Join OptiHire</h2>
                        <p className="text-slate-600 dark:text-slate-400 mt-2">Create your account to get started</p>
                    </div>

                    {error && (
                        <div className="bg-danger-50 border border-danger-200 text-danger-700 px-4 py-3 rounded-lg mb-6">
                            {error}
                        </div>
                    )}

                    <form onSubmit={handleSubmit} className="space-y-6">
                        <div>
                            <label className="block text-sm font-medium mb-2">Full Name</label>
                            <div className="relative">
                                <User className="absolute left-3 top-3.5 w-5 h-5 text-slate-400" />
                                <input
                                    type="text"
                                    className="input pl-10"
                                    value={formData.full_name}
                                    onChange={(e) => setFormData({ ...formData, full_name: e.target.value })}
                                    required
                                />
                            </div>
                        </div>

                        <div>
                            <label className="block text-sm font-medium mb-2">Email</label>
                            <div className="relative">
                                <Mail className="absolute left-3 top-3.5 w-5 h-5 text-slate-400" />
                                <input
                                    type="email"
                                    className="input pl-10"
                                    value={formData.email}
                                    onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                                    required
                                />
                            </div>
                        </div>

                        <div>
                            <label className="block text-sm font-medium mb-2">Password</label>
                            <div className="relative">
                                <Lock className="absolute left-3 top-3.5 w-5 h-5 text-slate-400" />
                                <input
                                    type="password"
                                    className="input pl-10"
                                    value={formData.password}
                                    onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                                    required
                                />
                            </div>
                        </div>

                        <div>
                            <label className="block text-sm font-medium mb-2">I am a...</label>
                            <div className="grid grid-cols-2 gap-4">
                                <button
                                    type="button"
                                    className={`p-4 rounded-lg border-2 transition-all ${formData.role === 'candidate'
                                            ? 'border-primary-500 bg-primary-50 dark:bg-primary-900'
                                            : 'border-slate-300 dark:border-slate-600'
                                        }`}
                                    onClick={() => setFormData({ ...formData, role: 'candidate' })}
                                >
                                    <User className="w-6 h-6 mx-auto mb-2" />
                                    <div className="text-sm font-medium">Candidate</div>
                                </button>
                                <button
                                    type="button"
                                    className={`p-4 rounded-lg border-2 transition-all ${formData.role === 'recruiter'
                                            ? 'border-primary-500 bg-primary-50 dark:bg-primary-900'
                                            : 'border-slate-300 dark:border-slate-600'
                                        }`}
                                    onClick={() => setFormData({ ...formData, role: 'recruiter' })}
                                >
                                    <Building2 className="w-6 h-6 mx-auto mb-2" />
                                    <div className="text-sm font-medium">Recruiter</div>
                                </button>
                            </div>
                        </div>

                        {formData.role === 'recruiter' && (
                            <div>
                                <label className="block text-sm font-medium mb-2">Company (Optional)</label>
                                <div className="relative">
                                    <Building2 className="absolute left-3 top-3.5 w-5 h-5 text-slate-400" />
                                    <input
                                        type="text"
                                        className="input pl-10"
                                        value={formData.company}
                                        onChange={(e) => setFormData({ ...formData, company: e.target.value })}
                                    />
                                </div>
                            </div>
                        )}

                        <button type="submit" disabled={loading} className="btn btn-primary w-full">
                            {loading ? 'Creating Account...' : 'Create Account'}
                        </button>
                    </form>

                    <p className="text-center text-sm text-slate-600 dark:text-slate-400 mt-6">
                        Already have an account?{' '}
                        <Link to="/login" className="text-primary-600 hover:text-primary-700 font-medium">
                            Sign in
                        </Link>
                    </p>
                </div>
            </div>
        </div>
    );
}
