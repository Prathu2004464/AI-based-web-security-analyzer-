import React, { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import { getReport } from '../services/api';
import ScanProgress from '../components/ScanProgress';
import VulnerabilityCard from '../components/VulnerabilityCard';
import SeverityChart from '../components/SeverityChart';
import ChatBox from '../components/ChatBox';
import { formatDate } from '../utils/helpers';
import { ShieldCheck, Target, CalendarDays, PieChart as PieChartIcon } from 'lucide-react';

const Report = () => {
    const { id } = useParams();
    const [report, setReport] = useState(null);
    const [loading, setLoading] = useState(true);
    const [scanActive, setScanActive] = useState(true);

    const fetchReport = async () => {
        try {
            const data = await getReport(id);
            setReport(data);
            setScanActive(false);
        } catch (err) {
            // Report might not exist yet if scan is running
            setScanActive(true);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchReport();
    }, [id]);

    const handleScanComplete = () => {
        setScanActive(false);
        fetchReport();
    };

    if (loading) {
        return <div className="text-center text-gray-400 mt-20 animate-pulse text-lg">Loading Report Data...</div>;
    }

    if (scanActive || !report) {
        return <ScanProgress scanId={id} onComplete={handleScanComplete} />;
    }

    return (
        <div className="max-w-7xl mx-auto py-8 flex flex-col gap-8">
            {/* Header Section */}
            <div className="bg-gray-900 border border-gray-800 rounded-2xl p-8 flex flex-col md:flex-row justify-between items-start md:items-center relative overflow-hidden">
                <div className="absolute top-0 right-0 w-64 h-64 bg-blue-600/5 rounded-full blur-3xl -mr-20 -mt-20 pointer-events-none"></div>
                <div className="z-10">
                    <h1 className="text-4xl font-extrabold text-white mb-4 flex items-center gap-3 tracking-tight">
                        <ShieldCheck className="w-10 h-10 text-green-500" />
                        Scan Report
                    </h1>
                    <div className="flex flex-col sm:flex-row gap-6 text-gray-400 font-medium">
                        <span className="flex items-center gap-2 bg-gray-950 px-4 py-2 rounded-lg border border-gray-800">
                            <Target className="w-4 h-4 text-blue-400" /> Target: <span className="text-gray-100 font-mono">{report.target}</span>
                        </span>
                        <span className="flex items-center gap-2 bg-gray-950 px-4 py-2 rounded-lg border border-gray-800">
                            <CalendarDays className="w-4 h-4 text-purple-400" /> Date: <span className="text-gray-100 font-mono">{formatDate(report.timestamp)}</span>
                        </span>
                    </div>
                </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                {/* Left Column: Chart & Chat */}
                <div className="lg:col-span-1 flex flex-col gap-8">
                    <div className="bg-gray-900 border border-gray-800 rounded-2xl p-6 shadow-xl">
                        <h2 className="text-xl font-bold text-white mb-6 flex items-center gap-2 border-b border-gray-800 pb-4">
                            <PieChartIcon className="w-5 h-5 text-indigo-400" />
                            Severity Breakdown
                        </h2>
                        <SeverityChart summary={report.summary} />
                    </div>
                    
                    <div className="sticky top-24">
                        <ChatBox scanId={id} />
                    </div>
                </div>

                {/* Right Column: Vulnerability List */}
                <div className="lg:col-span-2">
                    <div className="bg-gray-900/50 border border-gray-800/50 rounded-2xl p-6">
                        <h2 className="text-2xl font-bold text-white mb-6 flex items-center justify-between border-b border-gray-800 pb-4">
                            Discovered Vulnerabilities
                            <span className="bg-blue-600/20 text-blue-400 text-sm py-1 px-3 rounded-full border border-blue-500/30">
                                {report.vulnerabilities?.length || 0} Issues Found
                            </span>
                        </h2>
                        
                        {(!report.vulnerabilities || report.vulnerabilities.length === 0) ? (
                            <div className="text-gray-500 text-center py-12 bg-gray-900 rounded-xl border border-gray-800">
                                <ShieldCheck className="w-16 h-16 text-green-500/50 mx-auto mb-4" />
                                <p className="text-lg font-medium">No vulnerabilities found.</p>
                                <p className="text-sm mt-2">Target appears secure based on the tools used.</p>
                            </div>
                        ) : (
                            <div className="flex flex-col gap-6">
                                {report.vulnerabilities.map((v, i) => (
                                    <VulnerabilityCard key={i} {...v} />
                                ))}
                            </div>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
};

export default Report;
