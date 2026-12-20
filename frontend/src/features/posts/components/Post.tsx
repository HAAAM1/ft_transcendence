import { useTranslation } from "react-i18next";
import TimeAgo from "react-timeago";
import Avatar from '../../../components/ui/Avatar';
import { ChatCircleIcon as ChatCircle, DotsThreeIcon as DotsThree, HeartIcon as Heart, BookmarkSimpleIcon as BookmarkSimple, PaperPlaneTiltIcon as PaperPlaneTilt } from "@phosphor-icons/react";
import { useNavigate, Link } from "react-router";
import { client } from "../../../client/client.gen";
import { useBookmarkPost, useLikePost, useUnbookmarkPost, useUnlikePost } from "../../../hooks/posts";
import type { PostRead } from '../../../client';

function formatPostTime(timestamp: number, locale: string) {
    const now = new Date();
    const seconds = Math.max(0, Math.floor((now.getTime() - timestamp) / 1000));

    if (seconds < 86400) {
        const unit = seconds < 60 ? "second" : seconds < 3600 ? "minute" : "hour";
        const divisor = { second: 1, minute: 60, hour: 3600 }[unit];
        return new Intl.NumberFormat(locale, {
            style: "unit",
            unit,
            unitDisplay: "narrow",
        }).format(Math.floor(seconds / divisor));
    }

    const date = new Date(timestamp);
    return date.toLocaleDateString(locale, {
        month: "short",
        day: "numeric",
        year: date.getFullYear() === now.getFullYear() ? undefined : "numeric",
    });
}

function Post({ post }: { post: PostRead }) {
    const { i18n } = useTranslation();
    const locale = i18n.language;
    const postPath = `/post/${post.id}`;
    const navigate = useNavigate();
    const like = useLikePost();
    const unlike = useUnlikePost();
    const bookmark = useBookmarkPost();
    const unbookmark = useUnbookmarkPost();
    const items = [
        { name: "Reply", icon: ChatCircle, count: post.comment_count },
        { name: "Like", icon: Heart, count: post.like_count, active: post.liked_by_me, pending: like.isPending || unlike.isPending, color: "text-ink-red" },
        { name: "Bookmark", icon: BookmarkSimple, active: post.bookmarked_by_me, pending: bookmark.isPending || unbookmark.isPending, color: "text-primary" },
        { name: "Share", icon: PaperPlaneTilt }
    ];

    const handleCardClick = (e: React.MouseEvent<HTMLElement>) => {
        const selection = window.getSelection()?.toString();
        if (selection && selection.length > 0) return;

        const target = e.target as HTMLElement;
        if (target.closest("a, button, input, textarea")) return;

        navigate(postPath);
    };

    const handleBtnClick = (action: string, button: HTMLButtonElement) => {
        switch (action) {
            case "Reply":
                navigate(postPath, {
                    state: { focusComment: true }
                });
                break;
            case "Like":
                button.querySelector("svg")?.animate(
                    [{ transform: "scale(1)" }, { transform: post.liked_by_me ? "scale(0.75)" : "scale(1.35)" }, { transform: "scale(1)" }],
                    { duration: 2800, easing: "ease-out" }
                );
                if (post.liked_by_me)
                    unlike.mutate(post.id);
                else
                    like.mutate(post.id);
                break;
            case "Bookmark":
                if (post.bookmarked_by_me)
                    unbookmark.mutate(post.id);
                else
                    bookmark.mutate(post.id);
                break;
            case "Share":
                console.log("Shared post");
                break;
        }
    }

    return (
        <article onClick={handleCardClick} className="relative flex gap-3 p-3 pb-0 border-y border-rule-light dark:border-rule-dim ">
            <Link to={postPath} aria-label="View post" className="absolute inset-0 pointer-events-none"></Link>
            <Link to={`/profile/${post.author.account_id}`} className="self-start flex">
                <Avatar user={{ avatar: post.author.avatar_url }} />
            </Link>
            <div className="w-full min-w-0">
                <div className="flex items-center">
                    <div className="flex items-center min-w-0 flex-1">
                        <Link to={`/profile/${post.author.account_id}`} className="h5 truncate">{post.author.display_name}</Link>
                        <span className="text-ink-gray dark:text-ink-slate whitespace-nowrap">
                            {" · "}
                            <TimeAgo
                                date={post.created_at}
                                minPeriod={60}
                                formatter={(_value, _unit, _suffix, timestamp) => formatPostTime(timestamp, locale)}
                                title={new Date(post.created_at).toLocaleString(locale)}
                            />
                        </span>
                    </div>
                    <button type="button" aria-label="More options" className="pill p-2 group">
                        <DotsThree size={20} weight="bold"
                            className="text-ink-gray dark:text-ink-slate cursor-pointer group-hover:text-ink-white" />
                    </button>
                </div>
                <p dir="auto" className="whitespace-pre-wrap">{post.content}</p>
                {post.attachment_url && <img src={`${client.getConfig().baseUrl ?? ""}${post.attachment_url}`} className="mt-2  rounded-2xl" />}
                <div className="grid grid-cols-[repeat(3,minmax(0,1fr))_auto] justify-items-start items-center py-1 text-ink-gray dark:text-ink-slate">
                    {items.map((item) => (
                        <button type="button" key={item.name}
                            disabled={item.pending}
                            aria-label={item.name} aria-pressed={item.active}
                            onClick={(event) => handleBtnClick(item.name, event.currentTarget)}
                            title={item.name} className={`flex items-center p-2 rounded-full cursor-pointer hover:bg-slate-200 focus:bg-slate-200 \
                            dark:hover:bg-slate-800 dark:focus:bg-slate-800 transition-colors ${item.active ? item.color : ""}`}>
                            <item.icon weight={item.active ? "fill" : "regular"} size={20} className="cursor-pointer" />
                            {item.count !== undefined && <span className="ms-1 tabular-nums">{item.count}</span>}
                        </button>
                    ))}
                </div>
            </div>
        </article>
    );
}

export default Post;
