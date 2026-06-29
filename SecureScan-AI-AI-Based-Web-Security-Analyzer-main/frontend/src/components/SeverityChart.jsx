import React from 'react';
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer, Legend } from 'recharts';

const COLORS = {
    Critical: '#7f1d1d', // red-900
    High: '#7c2d12',     // orange-900
    Medium: '#713f12',   // yellow-900
    Low: '#1e3a8a',      // blue-900
    Info: '#1f2937'      // gray-800
};

const SeverityChart = ({ summary = {} }) => {
    const data = Object.keys(summary).map(key => ({
        name: key,
        value: summary[key]
    })).filter(item => item.value > 0);

    if (data.length === 0) {
        return <div className="text-gray-500 text-center h-full flex items-center justify-center">No vulnerabilities found.</div>;
    }

    return (
        <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                    <Pie
                        data={data}
                        cx="50%"
                        cy="50%"
                        innerRadius={60}
                        outerRadius={80}
                        paddingAngle={5}
                        dataKey="value"
                        stroke="none"
                    >
                        {data.map((entry, index) => (
                            <Cell key={`cell-${index}`} fill={COLORS[entry.name] || COLORS.Info} />
                        ))}
                    </Pie>
                    <Tooltip 
                        contentStyle={{ backgroundColor: '#111827', borderColor: '#374151', color: '#fff' }} 
                        itemStyle={{ color: '#fff' }}
                    />
                    <Legend />
                </PieChart>
            </ResponsiveContainer>
        </div>
    );
};

export default SeverityChart;
