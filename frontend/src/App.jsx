
import { useEffect, useRef, useState } from 'react';
import {
    BookOpen,
    Plus,
    MessageSquare,
    Sparkles,
    Send,
    Mic,
    Square,
    Calculator,
    CloudSun,
    BrainCircuit,
    PanelLeftClose,
    PanelLeftOpen,
    Copy,
    Check,
    LoaderCircle
} from 'lucide-react';

import { sendChat, transcribeAudio } from './lib/api';

const starterPrompts = [
    {
        icon: Calculator,
        title: 'Calculate',
        prompt: 'Calculate 245 * 38'
    },
    {
        icon: CloudSun,
        title: 'Weather',
        prompt: 'What is the weather in Chennai?'
    },
    {
        icon: BrainCircuit,
        title: 'Learn AI',
        prompt: 'Explain neural networks in simple terms.'
    }
];

export default function App() {
    const [messages, setMessages] = useState([]);
    const [input, setInput] = useState('');
    const [busy, setBusy] = useState(false);
    const [error, setError] = useState('');
    const [sidebarOpen, setSidebarOpen] = useState(true);
    const [copied, setCopied] = useState(null);
    const [recording, setRecording] = useState(false);
    const [language, setLanguage] = useState('English');

    const messagesEndRef = useRef(null);
    const audioContextRef = useRef(null);
    const processorRef = useRef(null);
    const sourceRef = useRef(null);
    const streamRef = useRef(null);
    const audioChunksRef = useRef([]);

    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({
            behavior: 'smooth'
        });
    }, [messages, busy]);

    async function ask(text) {
        const clean = text.trim();

        if (!clean || busy) return;

        setError('');

        const prior = messages;

        setMessages([
            ...prior,
            {
                role: 'user',
                content: clean
            }
        ]);

        setInput('');
        setBusy(true);

        try {
            const result = await sendChat(clean, prior);

            const updatedMessages = result.history.map((x, index) => {
                const existing = prior[index];

                return {
                    role: x.role,
                    content: x.content || '',
                    ...(existing?.role === x.role &&
                        existing?.content === (x.content || '')
                        ? { toolTimings: existing.toolTimings || [] }
                        : {})
                };
            });

            const lastAssistantIndex = updatedMessages.findLastIndex(
                message => message.role === 'assistant'
            );

            if (lastAssistantIndex !== -1) {
                updatedMessages[lastAssistantIndex].toolTimings =
                    result.tool_timings || [];
            }

            setMessages(updatedMessages);

        } catch (e) {
            setError(e.message);

            setMessages([
                ...prior,
                {
                    role: 'user',
                    content: clean
                }
            ]);

        } finally {
            setBusy(false);
        }
    }

    function handleSubmit(e) {
        e.preventDefault();
        ask(input);
    }

    async function copyMessage(content, index) {
        try {
            await navigator.clipboard.writeText(content);
            setCopied(index);

            setTimeout(() => {
                setCopied(null);
            }, 2000);

        } catch {
            setError('Unable to copy message.');
        }
    }

    function encodeWav(samples, sampleRate) {
        const buffer = new ArrayBuffer(44 + samples.length * 2);
        const view = new DataView(buffer);

        function writeString(offset, string) {
            for (let i = 0; i < string.length; i++) {
                view.setUint8(offset + i, string.charCodeAt(i));
            }
        }

        writeString(0, 'RIFF');
        view.setUint32(4, 36 + samples.length * 2, true);
        writeString(8, 'WAVE');
        writeString(12, 'fmt ');
        view.setUint32(16, 16, true);
        view.setUint16(20, 1, true);
        view.setUint16(22, 1, true);
        view.setUint32(24, sampleRate, true);
        view.setUint32(28, sampleRate * 2, true);
        view.setUint16(32, 2, true);
        view.setUint16(34, 16, true);
        writeString(36, 'data');
        view.setUint32(40, samples.length * 2, true);

        let offset = 44;

        for (let i = 0; i < samples.length; i++) {
            const sample = Math.max(-1, Math.min(1, samples[i]));

            view.setInt16(
                offset,
                sample < 0
                    ? sample * 0x8000
                    : sample * 0x7fff,
                true
            );

            offset += 2;
        }

        return new Blob([buffer], {
            type: 'audio/wav'
        });
    }

    function resampleAudio(inputSamples, inputRate, outputRate) {
        if (inputRate === outputRate) {
            return inputSamples;
        }

        const ratio = inputRate / outputRate;
        const outputLength = Math.floor(
            inputSamples.length / ratio
        );

        const output = new Float32Array(outputLength);

        for (let i = 0; i < outputLength; i++) {
            const position = i * ratio;
            const index = Math.floor(position);
            const fraction = position - index;

            const first = inputSamples[index] || 0;
            const second = inputSamples[index + 1] || first;

            output[i] = first + fraction * (second - first);
        }

        return output;
    }

    async function startRecording() {
        try {
            setError('');

            const stream = await navigator.mediaDevices.getUserMedia({
                audio: true
            });

            streamRef.current = stream;
            audioChunksRef.current = [];

            const audioContext = new AudioContext();

            audioContextRef.current = audioContext;

            const source = audioContext.createMediaStreamSource(stream);

            sourceRef.current = source;

            const processor = audioContext.createScriptProcessor(
                4096,
                1,
                1
            );

            processorRef.current = processor;

            processor.onaudioprocess = (event) => {
                const samples = event.inputBuffer.getChannelData(0);

                audioChunksRef.current.push(
                    new Float32Array(samples)
                );
            };

            source.connect(processor);
            processor.connect(audioContext.destination);

            setRecording(true);

        } catch (e) {
            setError('Microphone access failed: ' + e.message);
        }
    }

    async function stopRecording() {
        if (!recording) return;

        setRecording(false);

        try {
            processorRef.current?.disconnect();
            sourceRef.current?.disconnect();

            const chunks = audioChunksRef.current;

            const totalLength = chunks.reduce(
                (sum, chunk) => sum + chunk.length,
                0
            );

            const combined = new Float32Array(totalLength);

            let offset = 0;

            for (const chunk of chunks) {
                combined.set(chunk, offset);
                offset += chunk.length;
            }

            const audioContext = audioContextRef.current;

            const inputRate = audioContext.sampleRate;

            const resampled = resampleAudio(
                combined,
                inputRate,
                16000
            );

            const wavBlob = encodeWav(resampled, 16000);

            streamRef.current?.getTracks().forEach(track => {
                track.stop();
            });

            await audioContext.close();

            audioContextRef.current = null;
            processorRef.current = null;
            sourceRef.current = null;
            streamRef.current = null;

            if (resampled.length === 0) {
                setError('No audio recorded. Please try again.');
                return;
            }

            setBusy(true);

            const result = await transcribeAudio(
                wavBlob,
                language
            );

            if (result.text?.trim()) {
                await ask(result.text);
            } else {
                setError('No speech detected. Please try again.');
            }

        } catch (e) {
            setError('Transcription failed: ' + e.message);

        } finally {
            setBusy(false);
        }
    }

    function handleVoiceClick() {
        if (recording) {
            stopRecording();
        } else {
            startRecording();
        }
    }

    function newChat() {
        if (busy) return;

        setMessages([]);
        setInput('');
        setError('');
    }

    return (
        <div className="flex h-screen overflow-hidden bg-[#080d19] text-white">

            {/* SIDEBAR */}

            <aside
                className={`${
                    sidebarOpen ? 'w-72' : 'w-0'
                } shrink-0 overflow-hidden border-r border-white/10 bg-[#0b1220] transition-all duration-300`}
            >
                <div className="flex h-full w-72 flex-col p-4">

                    <div className="mb-8 flex items-center gap-3">
                        <div className="rounded-xl bg-cyan-400/10 p-2 text-cyan-300">
                            <BrainCircuit size={24} />
                        </div>

                        <div>
                            <h1 className="font-semibold">
                                AI Learning Assistant
                            </h1>

                            <p className="text-xs text-slate-500">
                                Version 2.0
                            </p>
                        </div>
                    </div>

                    <button
                        onClick={newChat}
                        className="flex items-center gap-3 rounded-xl border border-white/10 bg-white/5 px-4 py-3 text-sm transition hover:bg-white/10"
                    >
                        <Plus size={18} />
                        New Chat
                    </button>

                    <div className="mt-8">
                        <p className="mb-3 px-2 text-xs font-semibold uppercase tracking-wider text-slate-500">
                            Assistant
                        </p>

                        <div className="flex items-center gap-3 rounded-xl bg-cyan-400/10 px-3 py-3 text-sm text-cyan-300">
                            <MessageSquare size={17} />
                            AI Chat
                        </div>
                    </div>

                    <div className="mt-auto border-t border-white/10 pt-4">
                        <div className="flex items-center gap-3 rounded-xl bg-white/5 p-3">
                            <div className="rounded-full bg-cyan-400/20 p-2 text-cyan-300">
                                <BookOpen size={18} />
                            </div>

                            <div>
                                <p className="text-sm font-medium">
                                    Learning Assistant
                                </p>

                                <p className="text-xs text-slate-500">
                                    AI powered
                                </p>
                            </div>
                        </div>
                    </div>

                </div>
            </aside>

            {/* MAIN CONTENT */}

            <main className="flex min-w-0 flex-1 flex-col">

                {/* HEADER */}

                <header className="flex h-16 shrink-0 items-center justify-between border-b border-white/10 px-5">

                    <div className="flex items-center gap-3">

                        <button
                            onClick={() => setSidebarOpen(!sidebarOpen)}
                            className="rounded-lg p-2 text-slate-400 transition hover:bg-white/10 hover:text-white"
                        >
                            {sidebarOpen
                                ? <PanelLeftClose size={19} />
                                : <PanelLeftOpen size={19} />
                            }
                        </button>

                        <div>
                            <h2 className="text-sm font-semibold">
                                AI Assistant
                            </h2>

                            <p className="text-xs text-slate-500">
                                Ask anything. Learn everything.
                            </p>
                        </div>

                    </div>

                    <div className="flex items-center gap-2">
                        <span className="h-2 w-2 rounded-full bg-emerald-400" />

                        <span className="text-xs text-slate-400">
                            Online
                        </span>
                    </div>

                </header>

                {/* CHAT AREA */}

                <div className="flex-1 overflow-y-auto px-4 py-8 sm:px-8">

                    <div className="mx-auto max-w-4xl">

                        {messages.length === 0 && (
                            <div className="flex min-h-[65vh] flex-col items-center justify-center">

                                <div className="mb-6 rounded-3xl border border-cyan-400/20 bg-cyan-400/10 p-5 text-cyan-300">
                                    <Sparkles size={36} />
                                </div>

                                <h2 className="mb-3 text-center text-3xl font-bold">
                                    How can I help you today?
                                </h2>

                                <p className="mb-10 max-w-lg text-center text-sm leading-7 text-slate-400">
                                    Your personal AI learning assistant.
                                    Ask questions, perform calculations,
                                    explore weather information and learn
                                    new concepts.
                                </p>

                                <div className="grid w-full max-w-2xl gap-3 sm:grid-cols-3">

                                    {starterPrompts.map((item) => {
                                        const Icon = item.icon;

                                        return (
                                            <button
                                                key={item.title}
                                                onClick={() => ask(item.prompt)}
                                                className="rounded-2xl border border-white/10 bg-white/[.03] p-5 text-left transition hover:border-cyan-400/30 hover:bg-cyan-400/[.06]"
                                            >
                                                <Icon
                                                    size={22}
                                                    className="mb-4 text-cyan-300"
                                                />

                                                <p className="text-sm font-semibold">
                                                    {item.title}
                                                </p>

                                                <p className="mt-2 text-xs leading-5 text-slate-500">
                                                    {item.prompt}
                                                </p>
                                            </button>
                                        );
                                    })}

                                </div>

                            </div>
                        )}

                        {/* MESSAGES */}

                        <div className="space-y-8">

                            {messages.map((m, index) => (
                                <div
                                    key={index}
                                    className={`flex gap-4 ${
                                        m.role === 'user'
                                            ? 'justify-end'
                                            : 'justify-start'
                                    }`}
                                >

                                    {m.role === 'assistant' && (
                                        <div className="h-9 w-9 shrink-0 rounded-xl bg-cyan-400/10 p-2 text-cyan-300">
                                            <Sparkles size={20} />
                                        </div>
                                    )}

                                    <div
                                        className={`max-w-[85%] ${
                                            m.role === 'user'
                                                ? 'rounded-2xl rounded-tr-sm bg-cyan-500 px-5 py-3 text-white'
                                                : 'min-w-0 flex-1 rounded-2xl rounded-tl-sm border border-white/10 bg-white/[.035] px-5 py-4'
                                        }`}
                                    >

                                        <div className="whitespace-pre-wrap break-words text-sm leading-7 text-slate-200">
                                            {m.content}
                                        </div>

                                        {/* TOOL EXECUTION TIME */}

                                        {m.role === 'assistant' &&
                                            m.toolTimings?.length > 0 && (
                                                <div className="mt-3 flex flex-wrap gap-2">

                                                    {m.toolTimings.map((timing, timingIndex) => (
                                                        <div
                                                            key={`${timing.tool}-${timingIndex}`}
                                                            className="flex items-center gap-2 rounded-lg border border-emerald-400/15 bg-emerald-400/[.06] px-3 py-1.5 text-[11px] text-emerald-300"
                                                        >
                                                            <Sparkles size={12} />

                                                            <span className="capitalize">
                                                                {timing.tool.replaceAll('_', ' ')}
                                                            </span>

                                                            <span className="font-medium text-emerald-200">
                                                                {Number(timing.duration_ms).toFixed(3)} ms
                                                            </span>
                                                        </div>
                                                    ))}

                                                </div>
                                            )}

                                        {/* COPY BUTTON */}

                                        {m.role === 'assistant' && (
                                            <div className="mt-3 flex justify-end">
                                                <button
                                                    onClick={() => copyMessage(m.content, index)}
                                                    className="flex items-center gap-2 rounded-lg px-2 py-1 text-xs text-slate-500 transition hover:bg-white/5 hover:text-cyan-300"
                                                >
                                                    {copied === index
                                                        ? <Check size={14} />
                                                        : <Copy size={14} />
                                                    }

                                                    {copied === index
                                                        ? 'Copied'
                                                        : 'Copy'
                                                    }
                                                </button>
                                            </div>
                                        )}

                                    </div>

                                </div>
                            ))}

                        </div>

                        {/* LOADING */}

                        {busy && (
                            <div className="mt-6 flex items-center gap-3 text-sm text-slate-400">

                                <LoaderCircle
                                    size={18}
                                    className="animate-spin text-cyan-300"
                                />

                                Thinking...

                            </div>
                        )}

                        <div ref={messagesEndRef} />

                    </div>

                </div>

                {/* ERROR */}

                {error && (
                    <div className="mx-auto mb-3 w-full max-w-4xl px-4">
                        <div className="rounded-xl border border-red-400/20 bg-red-400/10 px-4 py-3 text-sm text-red-300">
                            {error}
                        </div>
                    </div>
                )}

                {/* INPUT AREA */}

                <div className="shrink-0 border-t border-white/10 bg-[#0b1220] px-4 py-5 sm:px-8">

                    <div className="mx-auto max-w-4xl">

                        <form
                            onSubmit={handleSubmit}
                            className="flex items-end gap-3 rounded-2xl border border-white/10 bg-white/[.04] p-3 focus-within:border-cyan-400/30"
                        >

                            <textarea
                                value={input}
                                onChange={(e) => setInput(e.target.value)}
                                onKeyDown={(e) => {
                                    if (
                                        e.key === 'Enter' &&
                                        !e.shiftKey
                                    ) {
                                        e.preventDefault();
                                        handleSubmit(e);
                                    }
                                }}
                                placeholder="Message your AI assistant..."
                                rows={1}
                                className="max-h-32 min-h-10 flex-1 resize-none bg-transparent px-2 py-2 text-sm text-white outline-none placeholder:text-slate-500"
                            />

                            <select
                                value={language}
                                onChange={(e) => setLanguage(e.target.value)}
                                className="mb-1 rounded-lg border border-white/10 bg-[#111c2e] px-2 py-2 text-xs text-slate-300 outline-none"
                            >
                                <option value="English">English</option>
                                <option value="Tamil">Tamil</option>
                            </select>

                            <button
                                type="button"
                                onClick={handleVoiceClick}
                                disabled={busy}
                                className={`mb-1 rounded-xl p-3 transition ${
                                    recording
                                        ? 'bg-red-500 text-white'
                                        : 'bg-white/5 text-slate-300 hover:bg-white/10'
                                }`}
                                title={recording ? 'Stop recording' : 'Start recording'}
                            >
                                {recording
                                    ? <Square size={18} />
                                    : <Mic size={18} />
                                }
                            </button>

                            <button
                                type="submit"
                                disabled={busy || !input.trim()}
                                className="mb-1 rounded-xl bg-cyan-500 p-3 text-white transition hover:bg-cyan-400 disabled:cursor-not-allowed disabled:opacity-40"
                            >
                                <Send size={18} />
                            </button>

                        </form>

                        <p className="mt-3 text-center text-[11px] text-slate-600">
                            AI can make mistakes. Verify important information.
                        </p>

                    </div>

                </div>

            </main>

        </div>
    );
}
