import { motion, useReducedMotion } from "motion/react";

interface ListSkeletonProps {
  label: string;
  variant: "friends" | "requests" | "notifications" | "chats";
}

const layouts = {
  friends: "grid sm:grid-cols-2 gap-2 px-4 py-8",
  requests: "grid gap-2 px-4 py-8",
  notifications: "grid",
  chats: "grid p-2",
};

export default function ListSkeleton({ label, variant }: ListSkeletonProps)
{
  const reduceMotion = useReducedMotion();
  const cards = variant === "friends" || variant === "requests";
  const notifications = variant === "notifications";

  return (
    <motion.div
      role="status"
      aria-label={label}
      className={layouts[variant]}
      animate={{ opacity: reduceMotion ? 1 : [1, 0.4, 1] }}
      transition={{ duration: 1.5, repeat: Infinity }}
    >
      {Array.from({ length: 6 }, (_, index) => (
        <div key={index} className={`flex items-center gap-3 border-rule-light dark:border-rule-dim
          ${cards ? "p-3 rounded-xl border" : notifications ? "px-4 py-3 border-b" : "p-4"}`}>
          <div className={`rounded-full bg-current/10 ${notifications ? "size-8" : "size-12"}`} />
          <div className="flex-1 space-y-2">
            <div className={`h-3 rounded-full bg-current/15 ${notifications ? "w-3/4" : "w-1/2"}`} />
            {notifications && <div className="h-2 w-1/3 rounded-full bg-current/10" />}
          </div>
        </div>
      ))}
    </motion.div>
  );
}
