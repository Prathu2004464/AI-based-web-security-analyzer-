import React, { useEffect, useState } from 'react';
import { getHistory } from '../services/api';
import { Link } from 'react-router-dom';
import { formatDate, truncateUrl } from '../utils/helpers';
import { Activity, Clock, ShieldAlert, CheckCircle2 } from 'lucide-react';

const Dashboard = () => {
    const [scans, setScans] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchScans = async () => {
            try {
                const data = await getHistory();
                setScans(data);
            } catch (err) {
                console.error(err);
            } finally {
                setLoading(false);
            }
        };
        fetchScans();
    }, []);

    if (loading) {
        return <div className="text-center text-gray-400 mt-20 animate-pulse text-lg">Loading scan history...</div>;
    }

    return (
        <div className="max-w-6xl mx-auto py-8">
            <div className="flex items-center gap-3 mb-8 border-b border-gray-800 pb-4">
                <Activity className="w-8 h-8 text-blue-500" />
                <h1 className="text-3xl font-bold text-white tracking-wide">Recent Scans</h1>
            </div>

            {scans.length === 0 ? (
                <div className="text-center text-gray-500 mt-12 bg-gray-900 border border-gray-800 rounded-2xl p-12">
                    <ShieldAlert className="w-12 h-12 mx-auto text-gray-600 mb-4" />
                    <p className="text-lg">No scans found.</p>
                    <Link to="/" className="text-blue-500 hover:text-blue-400 mt-4 inline-block font-medium">Start a new scan</Link>
                </div>
            ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                    {scans.map(scan => (
                        <Link 
                            key={scan.scan_id} 
                            to={`/report/${scan.scan_id}`}
                            className="bg-gray-900 border border-gray-800 rounded-xl p-6 hover:bg-gray-800 hover:border-gray-600 transition-all group group-hover:shadow-[0_0_15px_rgba(59,130,246,0.15)] block relative overflow-hidden"
                        >
                            <div className="absolute top-0 left-0 w-1 h-full bg-blue-600 opacity-0 group-hover:opacity-100 transition-opacity"></div>
                            <div className="flex justify-between items-start mb-4">
                                <h3 className="text-lg font-bold text-gray-100 font-mono" title={scan.target}>
                                    {truncateUrl(scan.target, 25)}
                                </h3>
                                {scan.status === 'complete' ? (
                                    <CheckCircle2 className="w-5 h-5 text-green-500" />
                                ) : (
                                    <span className="bg-yellow-900/50 text-yellow-400 text-xs px-2 py-1 rounded-full border border-yellow-700 font-semibold uppercase tracking-wider">
                                        {scan.status}
                                    </span>
                                )}
                            </div>
                            <div className="flex items-center text-sm text-gray-500 font-medium">
                                <Clock className="w-4 h-4 mr-1.5 opacity-70" />
                                {formatDate(scan.timestamp)}
                            </div>
                        </Link>
                    ))}
                </div>
            )}
        </div>
    );
};

export default Dashboard;
