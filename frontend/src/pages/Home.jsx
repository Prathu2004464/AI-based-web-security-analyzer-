import React from 'react';
import ScanForm from '../components/ScanForm';
import { ShieldCheck } from 'lucide-react';

const Home = () => {
    return (
        <div className="min-h-[80vh] flex flex-col items-center justify-center p-4">
            <div className="mb-12 text-center flex flex-col items-center">
                <div className="bg-blue-500/10 p-4 rounded-full mb-6">
                    <ShieldCheck className="w-20 h-20 text-blue-500" />
                </div>
                <h1 className="text-5xl md:text-6xl font-black text-transparent bg-clip-text bg-gradient-to-r from-blue-400 to-purple-500 mb-4 tracking-tight">
                    SecureScan AI
                </h1>
                <p className="text-gray-400 max-w-xl text-lg md:text-xl font-medium leading-relaxed">
                    Automated full-stack vulnerability scanning powered by Groq and major security tools. Instantly find and fix issues.
                </p>
            </div>
            <ScanForm />
        </div>
    );
};

export default Home;
