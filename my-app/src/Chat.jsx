import ChatSideBar from "./ChatSideBar";
import Conversation from "./Conversation";
import { Routes, Route } from 'react-router-dom';

function Chat() {
    return (
        <div className="h-screen w-full">
            <div className="hidden 2md:flex h-full">
                <ChatSideBar />
                <Conversation />
            </div>
            <div className="lg:hidden h-full">
                <Routes>
                    <Route path="/" element={<ChatSideBar />} />
                    <Route path="conversation/:id?" element={<Conversation />} />
                </Routes>
            </div>
        </div>
    );
}

export default Chat;