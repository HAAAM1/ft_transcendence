import MobileNavTrigger from "../../../components/layout/MobileNavTrigger";
import { Link } from "react-router";
import { useTranslation } from "react-i18next";
import { useLayoutContext } from "../../../layouts/AppLayout";
import type { ProfileRead } from "../../../client";
import Avatar from "../../../components/ui/Avatar";
import BackButton from "../../../components/ui/BackButton";

function ChatHeader({ profile }: { profile: ProfileRead })
{
  const { t } = useTranslation("chat");
  const { onlineById } = useLayoutContext();
  const online = onlineById[profile.account_id];
  return (
    <header className="flex items-center p-3 border-b border-inherit">
      <div className="2md:hidden">
        <BackButton fallbackPath="/chat" />
      </div>
      <Link to={`/profile/${profile.account_id}`} className="flex items-center min-w-0 gap-3">
        <Avatar src={profile.avatar_url ?? undefined} online={online} />
        <div className="min-w-0">
          <p className="h5 truncate">{profile.display_name}</p>
          {online != null && (
            <p className="text-sm text-ink-gray dark:text-ink-slate">{t(online ? "online" : "offline")}</p>
          )}
        </div>
      </Link>
      <div className="ms-auto shrink-0 sm:hidden"><MobileNavTrigger /></div>
    </header>
  );
}

export default ChatHeader;
