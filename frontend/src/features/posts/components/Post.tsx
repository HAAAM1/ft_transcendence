import Avatar from '../../../components/ui/Avatar';
import { ChatCircleIcon as ChatCircle, DotsThreeIcon as DotsThree, HeartIcon as Heart, EyeIcon as Eye, BookmarkSimpleIcon as BookmarkSimple, PaperPlaneTiltIcon as PaperPlaneTilt } from "@phosphor-icons/react";
import { Link } from "react-router";

function Post() {
    const items = [
        { name: "Reply", icon: ChatCircle },
        { name: "Like", icon: Heart },
        { name: "View", icon: Eye },
        { name: "Bookmark", icon: BookmarkSimple },
        { name: "Share", icon: PaperPlaneTilt }
    ];

    return (
        <article className="relative flex gap-3 p-3 pb-0 border-y border-rule-light dark:border-rule-dim">
            <Link to="/post/1" aria-label="View post" className="absolute inset-0 z-0"></Link>
            <Link to={"/profile"} className="self-start flex" onClick={(e) => e.stopPropagation()}>
                <Avatar />
            </Link>
            <div className="w-full min-w-0">
                <div className="flex items-center">
                    <div className="flex items-center min-w-0 flex-1">
                        <Link to={"/profile"} className="h5 truncate z-1" onClick={(e) => e.stopPropagation()}>Name</Link>
                        <span className="text-ink-gray dark:text-ink-slate whitespace-pre"> . 1h</span>
                    </div>
                    <button type="button" aria-label="More options" className="pill p-2 group z-1" onClick={(e) => e.stopPropagation()}>
                        <DotsThree size={20} weight="bold"
                            className="text-ink-gray dark:text-ink-slate cursor-pointer group-hover:text-ink-white" />
                    </button>
                </div>
                <p>
                    Lorem ipsum dolor sit amet consectetur adipisicing elit.
                    Facere reiciendis unde maxime, eligendi accusantium odit
                    quia molestias sint sed! Vero, culpa optio molestias reiciendis
                    alias deleniti labore vitae accusamus excepturi.
                </p>
                <img src="/img.jpg" className="mt-2 rounded-2xl" />
                <div className="flex justify-between items-center py-1 text-ink-gray dark:text-ink-slate">
                    {items.map((item, index) => (
                        <div key={index} title={item.name} className="flex items-center p-2 rounded-full cursor-pointer hover:bg-slate-200 focus:bg-slate-200 \
                            dark:hover:bg-slate-800 dark:focus:bg-slate-800 transition-colors z-1">
                            <item.icon size={20} className="cursor-pointer" />
                            {item.icon !== BookmarkSimple && item.icon !== PaperPlaneTilt && <span className="ms-1"> 0</span>}
                        </div>
                    ))}
                </div>
            </div>
        </article>
    );
}

export default Post;
