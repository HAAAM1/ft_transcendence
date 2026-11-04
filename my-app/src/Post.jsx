import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import defaultProfile from '../assets/default_profile.png'
import { faBookmark, faComment, faEye, faHeart, faPaperPlane, faShareFromSquare } from '@fortawesome/free-regular-svg-icons';

function Post() {
    const items = [
        { name: "Reply", icon: faComment },
        { name: "Like", icon: faHeart },
        { name: "View", icon: faEye },
        { name: "Bookmark", icon: faBookmark },
        { name: "Share", icon: faPaperPlane }
    ];

    return (
        <article tabIndex={0} className="flex p-2 border-y border-rule-light dark:border-rule-dim">
            <div className="min-w-14 flex justify-center btn bg-inherit p-0">
                <a className="rounded-full" tabIndex="-1">
                    <img src={defaultProfile} className="size-10 rounded-full" alt="default profile image" />
                </a>
            </div>
            <div className="p-2">
                <p>
                    <a href="#">Name</a>
                    <a href="#" tabIndex="-1">@username</a> . <a href="#">1h</a>
                </p>
                <p className="whitespace-pre-wrap">
                    Lorem ipsum dolor sit amet consectetur adipisicing elit.
                    Facere reiciendis unde maxime, eligendi accusantium odit
                    quia molestias sint sed! Vero, culpa optio molestias reiciendis
                    alias deleniti labore vitae accusamus excepturi.
                </p>
                <img src="img.png" className="my-2 rounded-2xl" />
                <div className="flex justify-between items-center py-2">
                    {items.map((item, index) => (
                        <div key={index} title={item.name} className="p-2 rounded-full cursor-pointer hover:bg-slate-200 focus:bg-slate-200 \
                            dark:hover:bg-slate-800 dark:focus:bg-slate-800 transition-colors">
                            <FontAwesomeIcon icon={item.icon} className="cursor-pointer" />
                            {item.icon !== faBookmark && item.icon !== faPaperPlane && <span> 0</span>}
                        </div>
                    ))}
                </div>
            </div>
        </article>
    );
}

export default Post;