import React, { useEffect, useState, useCallback } from 'react';
import { connectWebSocket } from '../services/socket';
import { Loader2, CheckCircle, Clock, AlertCircle } from 'lucide-react';

const ScanProgress = ({ scanId, onComplete }) => {
    const [statuses, setStatuses] = useState({
        nmap: 'waiting',
        nikto: 'waiting',
        sqlmap: 'waiting',
        zap: 'waiting',
        analysis: 'waiting'
    });
    const [progress, setProgress] = useState(0);

    const stableOnComplete = useCallback(onComplete, []);

    useEffect(() => {
        let isMounted = true;
        const { socket, disconnect } = connectWebSocket(scanId, (data) => {
            if (!isMounted) return;
            
            const { tool, status } = data;

            // Update overall progress bar
            if (data.progress !== undefined) {
                setProgress(data.progress);
            }
            
            if (tool === 'all' && status === 'complete') {
                setProgress(100);
                stableOnComplete();
                return;
            }

            if (tool && tool !== 'all') {
                setStatuses(prev => ({
                    ...prev,
                    [tool]: status
                }));
            }
        });

        return () => {
            isMounted = false;
            disconnect();
        };
    }, [scanId, stableOnComplete]);

    const renderIcon = (status) => {
        if (status === 'waiting') return <Clock className="w-5 h-5 text-gray-500" />;
        if (status === 'running') return <Loader2 className="w-5 h-5 text-yellow-400 animate-spin" />;
        if (status === 'done') return <CheckCircle className="w-5 h-5 text-green-400" />;
        if (status === 'error') return <AlertCircle className="w-5 h-5 text-red-400" />;
        return <Clock className="w-5 h-5 text-gray-500" />;
    };

    const getStatusColor = (status) => {
        if (status === 'waiting') return 'text-gray-500';
        if (status === 'running') return 'text-yellow-400';
        if (status === 'done') return 'text-green-400';
        if (status === 'error') return 'text-red-400';
        return 'text-gray-500';
    };

    const tools = [
        { key: 'nmap', label: 'Network Mapper (Nmap)' },
        { key: 'nikto', label: 'Web Server Scanner (Nikto)' },
        { key: 'sqlmap', label: 'SQL Injection Tester (SQLMap)' },
        { key: 'zap', label: 'Web Vulnerability Scanner (OWASP ZAP)' },
        { key: 'analysis', label: 'AI Vulnerability Analysis' }
    ];

    return (
        <div className="bg-gray-900 border border-gray-800 rounded-2xl p-8 max-w-2xl mx-auto mt-10 shadow-2xl">
            <h2 className="text-2xl font-bold text-white mb-2 tracking-wide">Scan Progress</h2>
            <p className="text-gray-500 text-sm mb-6 border-b border-gray-800 pb-4">Running security tools in parallel...</p>

            {/* Overall progress bar */}
            <div className="mb-6">
                <div className="flex justify-between text-xs text-gray-400 mb-1">
                    <span>Overall Progress</span>
                    <span>{progress}%</span>
                </div>
                <div className="w-full bg-gray-800 rounded-full h-2.5 overflow-hidden">
                    <div 
                        className="bg-gradient-to-r from-blue-600 to-purple-500 h-2.5 rounded-full transition-all duration-700 ease-out"
                        style={{ width: `${progress}%` }}
                    ></div>
                </div>
            </div>

            <div className="flex flex-col gap-3">
                {tools.map(t => (
                    <div key={t.key} className="flex items-center justify-between bg-gray-950 p-4 rounded-xl border border-gray-800">
                        <span className="text-gray-300 font-medium text-sm">{t.label}</span>
                        <div className="flex items-center gap-2">
                            <span className={`text-xs uppercase tracking-widest font-bold w-16 text-right ${getStatusColor(statuses[t.key])}`}>
                                {statuses[t.key]}
                            </span>
                            {renderIcon(statuses[t.key])}
                        </div>
                    </div>
                ))}
            </div>
            <div className="mt-6 text-center text-sm text-gray-500 animate-pulse">
                Scanning target — this may take a few minutes...
            </div>
        </div>
    );
};

export default ScanProgress;
