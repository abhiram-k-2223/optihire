import React from 'react';
import { Link } from 'react-router-dom';
import { Briefcase, Users, Zap, TrendingUp, ArrowRight } from 'lucide-react';

export default function Home() {
    return (
        <div className="min-h-screen">
            {/* Hero Section */}
            <section className="relative overflow-hidden py-20 px-4">
                <div className="max-w-6xl mx-auto">
                    <div className="text-center">
                        <h1 className="text-5xl md:text-6xl lg:text-7xl font-bold mb-6 animate-slide-up">
                            <span className="gradient-text">Smart Recruitment</span>
                            <br />
                            Powered by AI
                        </h1>
                        <p className="text-xl md:text-2xl text-slate-600 dark:text-slate-300 mb-8 max-w-3xl mx-auto">
                            OptiHire uses advanced NLP and semantic matching to connect the right talent with the right opportunities
                        </p>
                        <div className="flex flex-col sm:flex-row gap-4 justify-center">
                            <Link to="/register" className="btn btn-primary text-lg">
                                Get Started <ArrowRight className="inline ml-2 w-5 h-5" />
                            </Link>
                            <Link to="/login" className="btn btn-outline text-lg">
                                Sign In
                            </Link>
                        </div>
                    </div>

                    {/* Features Grid */}
                    <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6 mt-20">
                        <FeatureCard
                            icon={<Zap className="w-8 h-8" />}
                            title="AI-Powered Matching"
                            description="Semantic analysis using Sentence-BERT for precise candidate-job alignment"
                            gradient="from-blue-500 to-cyan-500"
                        />
                        <FeatureCard
                            icon={<Briefcase className="w-8 h-8" />}
                            title="Resume Parsing"
                            description="Advanced NER extracts skills, experience, and education automatically"
                            gradient="from-purple-500 to-pink-500"
                        />
                        <FeatureCard
                            icon={<Users className="w-8 h-8" />}
                            title="Interview Prep"
                            description="LLM-generated questions tailored to candidate skillsets"
                            gradient="from-green-500 to-emerald-500"
                        />
                        <FeatureCard
                            icon={<TrendingUp className="w-8 h-8" />}
                            title="Explainable AI"
                            description="Transparent scoring with skill breakdowns and recommendations"
                            gradient="from-orange-500 to-red-500"
                        />
                    </div>
                </div>

                {/* Background decoration */}
                <div className="absolute top-0 -z-10 h-full w-full bg-white dark:bg-slate-900">
                    <div className="absolute h-full w-full bg-[radial-gradient(#e5e7eb_1px,transparent_1px)] dark:bg-[radial-gradient(#1e293b_1px,transparent_1px)] [background-size:16px_16px] [mask-image:radial-gradient(ellipse_50%_50%_at_50%_50%,#000_60%,transparent_100%)]"></div>
                </div>
            </section>

            {/* How it Works */}
            <section className="py-20 px-4 bg-slate-50 dark:bg-slate-800">
                <div className="max-w-6xl mx-auto">
                    <h2 className="text-4xl font-bold text-center mb-12 gradient-text">How It Works</h2>
                    <div className="grid md:grid-cols-3 gap-8">
                        <StepCard number="1" title="Upload & Parse" description="Candidates upload resumes, AI extracts structured data" />
                        <StepCard number="2" title="Semantic Match" description="Advanced algorithms match candidates to jobs based on context" />
                        <StepCard number="3" title="Interview & Hire" description="Get AI-generated questions and make informed decisions" />
                    </div>
                </div>
            </section>

            {/* CTA Section */}
            <section className="py-20 px-4">
                <div className="max-w-4xl mx-auto text-center">
                    <h2 className="text-4xl font-bold mb-6">Ready to Transform Your Recruitment?</h2>
                    <p className="text-xl text-slate-600 dark:text-slate-300 mb-8">
                        Join hundreds of companies using OptiHire to find top talent faster
                    </p>
                    <Link to="/register" className="btn btn-primary text-lg">
                        Start Free Trial
                    </Link>
                </div>
            </section>
        </div>
    );
}

function FeatureCard({ icon, title, description, gradient }) {
    return (
        <div className="card p-6 hover:scale-105 transition-transform duration-300">
            <div className={`inline-flex p-3 rounded-lg bg-gradient-to-br ${gradient} text-white mb-4`}>
                {icon}
            </div>
            <h3 className="text-xl font-bold mb-2">{title}</h3>
            <p className="text-slate-600 dark:text-slate-400 text-sm">{description}</p>
        </div>
    );
}

function StepCard({ number, title, description }) {
    return (
        <div className="text-center">
            <div className="inline-flex items-center justify-center w-16 h-16 rounded-full bg-gradient-to-br from-primary-500 to-secondary-500 text-white text-2xl font-bold mb-4">
                {number}
            </div>
            <h3 className="text-xl font-bold mb-2">{title}</h3>
            <p className="text-slate-600 dark:text-slate-400">{description}</p>
        </div>
    );
}
