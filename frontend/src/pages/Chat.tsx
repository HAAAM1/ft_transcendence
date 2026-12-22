import ChatSideBar from "../features/chat/components/ChatSideBar";
import Conversation from "../features/chat/components/Conversation";
import { Outlet } from "react-router";
import useMediaQuery from "../hooks/useMediaQuery";
import { useLayoutContext } from "../layouts/AppLayout";

function Chat() {
    const layoutContext = useLayoutContext();
    const isLargeScreen = useMediaQuery('(min-width: 61rem)');

    return (
        <div className="h-screen w-full">
            {isLargeScreen ?
                <div className="flex h-full">
                    <ChatSideBar />
                    <Conversation />
                </div>
                :
                <div className="h-full">
                    <Outlet context={layoutContext} />
                </div>
            }
        </div>
    );
}

export default Chat;
