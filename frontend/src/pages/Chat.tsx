import ChatSideBar from "../features/chat/components/ChatSideBar";
import Conversation from "../features/chat/components/Conversation";
import { Routes, Route } from 'react-router-dom';
import { useState, useEffect } from 'react';

function useMediaQuery(query: string) {
    const [matches, setMatches] = useState(
        () => window.matchMedia(query).matches
    );

    useEffect(() => {
        const media = window.matchMedia(query);
        const listener = (e: MediaQueryListEvent) => setMatches(e.matches);
        media.addEventListener('change', listener);
        return () => media.removeEventListener('change', listener);
    }, []);

    return matches;
}

function Chat() {
    const isLargeScreen = useMediaQuery('(min-width: 976px)');

    return (
        <div className="h-screen w-full">
            {isLargeScreen ?
                <div className="flex h-full">
                    <ChatSideBar />
                    <Conversation />
                </div>
                :
                <div className="h-full">
                    <Routes>
                        <Route path="/" element={<ChatSideBar />} />
                        <Route path="conversation/:id?" element={<Conversation />} />
                    </Routes>
                </div>
            }
        </div>
    );
}

export default Chat;
