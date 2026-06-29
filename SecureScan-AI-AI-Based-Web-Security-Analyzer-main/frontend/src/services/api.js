import axios from 'axios';

const api = axios.create({
    baseURL: '/api'
});

export const startScan = async (target) => {
    const res = await api.post('/scan/', { target });
    return res.data;
};

export const getReport = async (scanId) => {
    const res = await api.get(`/report/${scanId}`);
    return res.data;
};

export const getHistory = async () => {
    const res = await api.get('/scans/');
    return res.data;
};

export const sendChat = async (scanId, question) => {
    const res = await api.post(`/chat/${scanId}`, { question });
    return res.data;
};
