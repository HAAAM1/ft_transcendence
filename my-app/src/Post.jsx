import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faBookmark, faComment, faEye, faHeart, faPaperPlane } from '@fortawesome/free-regular-svg-icons';
import { faEllipsis } from '@fortawesome/free-solid-svg-icons';
import Avatar from './Avatar';

function Post() {
    const items = [
        { name: "Reply", icon: faComment },
        { name: "Like", icon: faHeart },
        { name: "View", icon: faEye },
        { name: "Bookmark", icon: faBookmark },
        { name: "Share", icon: faPaperPlane }
    ];

    return (
        <article tabIndex={0} className="flex p-3 pb-0 border-y border-rule-light dark:border-rule-dim">
            <div className="min-w-12 flex items-start">
                <Avatar />
            </div>
            <div className="w-full min-w-0">
                <div className="flex justify-between">
                    <div className="flex self-center min-w-0">
                        <a href="#" className="inline-block truncate max-w-fit">NameNameNameNameNameNameNameNameNameNameNameNameNameNameNameNameNameNameNameNameNameNameNameNameNameName</a>
                        <a href="#" className="text-ink-gray dark:text-ink-slate"> . 1h</a>
                    </div> 
                    <FontAwesomeIcon icon={faEllipsis} className="text-ink-gray dark:text-ink-slate p-2 cursor-pointer"/>
                </div>
                <p className="">
                    Lorem ipsum dolor sit amet consectetur adipisicing elit.
                    Facere reiciendis unde maxime, eligendi accusantium odit
                    quia molestias sint sed! Vero, culpa optio molestias reiciendis
                    alias deleniti labore vitae accusamus excepturi.
                </p>
                <img src="img.png" className="mt-2 rounded-2xl" />
                <div className="flex justify-between items-center py-1 text-ink-gray dark:text-ink-slate">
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