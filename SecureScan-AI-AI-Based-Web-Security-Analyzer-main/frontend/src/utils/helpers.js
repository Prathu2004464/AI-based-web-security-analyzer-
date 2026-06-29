export const getSeverityColor = (severity) => {
    switch (severity?.toLowerCase()) {
        case 'critical':
            return 'bg-red-900 text-red-300';
        case 'high':
            return 'bg-orange-900 text-orange-300';
        case 'medium':
            return 'bg-yellow-900 text-yellow-300';
        case 'low':
            return 'bg-blue-900 text-blue-300';
        case 'info':
        default:
            return 'bg-gray-800 text-gray-400';
    }
};

export const formatDate = (dateString) => {
    if (!dateString) return 'Unknown Date';
    return new Date(dateString).toLocaleString();
};

export const truncateUrl = (url, maxLen = 40) => {
    if (!url) return '';
    return url.length > maxLen ? `${url.substring(0, maxLen)}...` : url;
};
