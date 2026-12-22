import { Link } from "react-router";
import type { ProfileRead } from "../../../client";
import Avatar from "../../../components/ui/Avatar";
import BackButton from "../../../components/ui/BackButton";

function ChatHeader({ profile }: { profile: ProfileRead })
{
  return (
    <header className="flex items-center p-3 border-b border-inherit">
      <div className="2md:hidden">
        <BackButton fallbackPath="/chat" />
      </div>
      <Link to={`/profile/${profile.account_id}`} className="flex items-center min-w-0 gap-3">
        <Avatar src={profile.avatar_url ?? undefined} />
        <p className="h5 truncate">{profile.display_name}</p>
      </Link>
    </header>
  );
}

export default ChatHeader;
