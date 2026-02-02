import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const client = axios.create({
    baseURL: API_URL,
});

export interface Session {
    id: string;
    source_lang: string;
    target_lang: string;
    tone: string;
    transcript?: string;
    translation?: string;
    audio_ref?: string;
}

export const createSession = async (): Promise<Session> => {
    const response = await client.post('/api/v1/sessions', {
        source_lang: 'en',
        target_lang: 'vi', // Default for demo
        tone: 'casual'
    });
    return response.data;
};

export const getSession = async (id: string): Promise<Session> => {
    const response = await client.get(`/api/v1/sessions/${id}`);
    return response.data;
};

export const uploadAudio = async (sessionId: string, file: File): Promise<{ status: string, session: Session }> => {
    const formData = new FormData();
    formData.append('file', file);

    const response = await client.post(`/api/v1/sessions/${sessionId}/input:audio`, formData, {
        headers: {
            'Content-Type': 'multipart/form-data',
        },
    });
    return response.data;
};
