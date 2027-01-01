
const API = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000';

export async function sendChat(message, history) {

    const response = await fetch(`${API}/api/chat`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            message,
            history
        })
    });

    if (!response.ok) {
        const data = await response.json().catch(() => ({}));
        throw new Error(data.detail || 'Chat request failed');
    }

    return response.json();
}


export async function transcribeAudio(blob, language) {

    const form = new FormData();

    form.append('audio', blob, 'recording.wav');
    form.append('language', language);

    const response = await fetch(`${API}/api/transcribe`, {
        method: 'POST',
        body: form
    });

    if (!response.ok) {
        const data = await response.json().catch(() => ({}));
        throw new Error(data.detail || 'Transcription failed');
    }

    return response.json();
}


export { API };
