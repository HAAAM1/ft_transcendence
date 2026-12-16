import Avatar from '../../../components/ui/Avatar';
import { ChatCircleIcon as ChatCircle, DotsThreeIcon as DotsThree, HeartIcon as Heart, BookmarkSimpleIcon as BookmarkSimple, PaperPlaneTiltIcon as PaperPlaneTilt } from "@phosphor-icons/react";
import { useNavigate, Link } from "react-router";
import img from '../../../assets/img.jpg'

function Post({ isComment = false }) {
    const navigate = useNavigate();
    const items = [
        { name: "Reply", icon: ChatCircle },
        { name: "Like", icon: Heart },
        { name: "Bookmark", icon: BookmarkSimple },
        { name: "Share", icon: PaperPlaneTilt }
    ];

    const handleCardClick = (e: React.MouseEvent<HTMLElement>) => {
        const selection = window.getSelection()?.toString();
        if (selection && selection.length > 0) return;

        const target = e.target as HTMLElement;
        if (target.closest("a, button, input, textarea")) return;

        navigate(`/post/1`);
    };

    const handleBtnClick = (action: string) => {
        switch (action) {
            case "Reply":
                navigate(`/post/1`, {
                    state: { focusComment: true }
                });
                break;
            case "Like":
                console.log("Liked post");
                break;
            case "Bookmark":
                console.log("Bookmarked post");
                break;
            case "Share":
                console.log("Shared post");
                break;
        }
    }

    return (
        <article onClick={handleCardClick} className="relative flex gap-3 p-3 pb-0 border-y border-rule-light dark:border-rule-dim ">
            <Link to={`/post/1`} aria-label="View post" className="absolute inset-0 pointer-events-none"></Link>
            <Link to={"/profile"} className="self-start flex">
                <Avatar />
            </Link>
            <div className="w-full min-w-0">
                <div className="flex items-center">
                    <div className="flex items-center min-w-0 flex-1">
                        <Link to={"/profile"} className="h5 truncate">Name</Link>
                        <span className="text-ink-gray dark:text-ink-slate whitespace-pre"> . 1h</span>
                    </div>
                    <button type="button" aria-label="More options" className="pill p-2 group">
                        <DotsThree size={20} weight="bold"
                            className="text-ink-gray dark:text-ink-slate cursor-pointer group-hover:text-ink-white" />
                    </button>
                </div>
                <p dir="auto">
                    Lorem ipsum dolor sit amet consectetur adipisicing elit.
                    Facere reiciendis unde maxime, eligendi accusantium odit
                    quia molestias sint sed! Vero, culpa optio molestias reiciendis
                    alias deleniti labore vitae accusamus excepturi.
                </p>
                {!isComment && <img src={img} className="mt-2 rounded-2xl" />}
                <div className="flex justify-between items-center py-1 text-ink-gray dark:text-ink-slate">
                    {items.map((item, index) => (
                        <button key={index} onClick={() => handleBtnClick(item.name)} title={item.name} className="flex items-center p-2 rounded-full cursor-pointer hover:bg-slate-200 focus:bg-slate-200 \
                            dark:hover:bg-slate-800 dark:focus:bg-slate-800 transition-colors">
                            <item.icon size={20} className="cursor-pointer" />
                            {item.icon !== BookmarkSimple && item.icon !== PaperPlaneTilt && <span className="ms-1"> 0</span>}
                        </button>
                    ))}
                </div>
            </div>
        </article>
    );
}

export default Post;
