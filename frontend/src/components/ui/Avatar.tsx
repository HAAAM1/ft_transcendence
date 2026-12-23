import { useTranslation } from "react-i18next";
import defaultProfile from "../../assets/default_profile.png";
import { client } from "../../client/client.gen";

interface AvatarProps {
  src?: string | null;
  size?: number;
  online?: boolean | null;
}

function Avatar({ src, size = 40, online }: AvatarProps)
{
  return (
    <div className="relative shrink-0">
      <img
        src={src ? `${client.getConfig().baseUrl ?? ""}${src}` : defaultProfile}
        width={size}
        className="rounded-full hover:brightness-90 transition-[filter] ease-in-out object-cover"
        alt="avatar"
      />
      {online != null && <StatusDot online={online} size={size} />}
    </div>
  );
}

function StatusDot({ online, size }: { online: boolean; size: number })
{
  const { t } = useTranslation("chat");
  const label = t(online ? "online" : "offline");
  const position = size > 48 ? "bottom-1 inset-e-1 size-5" : "bottom-0 inset-e-0 size-3.5";
  const color = online ? "bg-ink-green" : "bg-ink-slate";

  return (
    <span role="img" aria-label={label} title={label}
      className={`absolute rounded-full border-2 border-light-bg dark:border-dark-bg ${position} ${color}`} />
  );
}

export default Avatar;
