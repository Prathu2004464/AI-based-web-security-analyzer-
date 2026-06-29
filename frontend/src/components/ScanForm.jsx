import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { startScan } from '../services/api';
import { Search } from 'lucide-react';

const ScanForm = () => {
    const [target, setTarget] = useState('');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);
    const navigate = useNavigate();

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError(null);

        // Very basic validation
        if (!target.trim() || target.length < 4) {
            setError('Please enter a valid target URL or IP Address');
            return;
        }

        try {
            setLoading(true);
            const data = await startScan(target);
            navigate(`/report/${data.scan_id}`);
        } catch (err) {
            console.error(err);
            setError('Failed to initiate scan. Ensure backend is running.');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="bg-gray-900 border border-gray-800 p-8 rounded-2xl shadow-xl w-full max-w-2xl relative overflow-hidden group">
            <div className="absolute inset-0 bg-gradient-to-r from-blue-600/10 to-purple-600/10 opacity-0 group-hover:opacity-100 transition-opacity duration-500 rounded-2xl pointer-events-none"></div>
            <div className="text-center mb-8">
                <h2 className="text-3xl font-extrabold text-white mb-2 tracking-tight">Launch Security Scan</h2>
                <p className="text-gray-400">Identify vulnerabilities using AI-powered analysis.</p>
            </div>
            
            <form onSubmit={handleSubmit} className="flex flex-col gap-4 relative z-10">
                <div className="relative">
                    <input
                        type="text"
                        value={target}
                        onChange={(e) => setTarget(e.target.value)}
                        placeholder="https://example.com or 192.168.1.1"
                        className="w-full bg-gray-950 border border-gray-700 text-white rounded-xl px-5 py-4 focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500 transition-all font-mono"
                        disabled={loading}
                    />
                </div>
                {error && <p className="text-red-400 text-sm font-medium">{error}</p>}
                
                <button
                    type="submit"
                    disabled={loading}
                    className="mt-4 bg-blue-600 hover:bg-blue-500 text-white font-semibold py-4 px-6 rounded-xl transition-colors flex items-center justify-center gap-2 group-hover:shadow-[0_0_20px_rgba(37,99,235,0.4)] disabled:opacity-50 disabled:cursor-not-allowed"
                >
                    {loading ? (
                        <span className="animate-pulse">Initiating Scan...</span>
                    ) : (
                        <>
                            <Search className="w-5 h-5" />
                            Analyze Target
                        </>
                    )}
                </button>
            </form>
        </div>
    );
};

export default ScanForm;
