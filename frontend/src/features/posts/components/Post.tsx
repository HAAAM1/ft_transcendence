import { motion, useReducedMotion } from "motion/react";
import { useState } from "react";
import { useTranslation } from "react-i18next";
import useCustomToast from "../../../hooks/useCustomToast";
import PostMenu from "./PostMenu";
import PostTime from "./PostTime";
import Avatar from '../../../components/ui/Avatar';
import { ChatCircleIcon as ChatCircle, HeartIcon as Heart, BookmarkSimpleIcon as BookmarkSimple, PaperPlaneTiltIcon as PaperPlaneTilt } from "@phosphor-icons/react";
import { useMatch, useNavigate, Link } from "react-router";
import { client } from "../../../client/client.gen";
import { usePostBookmark, usePostLike } from "../../../hooks/posts";
import type { PostRead } from '../../../client';

function PostImage({ src }: { src: string })
{
  const [loading, setLoading] = useState(true);
  const reduceMotion = useReducedMotion();

  return (
    <div className="mt-2">
      {loading && (
        <div aria-hidden="true" className="relative grid aspect-video place-items-center overflow-hidden rounded-2xl bg-rule-light dark:bg-rule-dim">
          {!reduceMotion && (
            <motion.div
              className="absolute inset-0 bg-linear-to-r from-transparent via-white/70 to-transparent dark:via-white/20"
              initial={{ x: "-100%" }}
              animate={{ x: "100%" }}
              transition={{ duration: 1.2, ease: "linear", repeat: Infinity }}
            />
          )}
        </div>
      )}
      <motion.img
        src={src}
        alt="Post attachment"
        className={loading ? "hidden" : "min-w-[min(400px,100%)] max-w-full h-auto rounded-2xl"}
        initial={false}
        animate={loading ? { opacity: 0, scale: 0.96 } : { opacity: 1, scale: 1 }}
        transition={{ duration: reduceMotion ? 0 : 0.45, ease: "easeOut" }}
        onLoad={() => setLoading(false)}
        onError={() => setLoading(false)}
      />
    </div>
  );
}

function Post({ post }: { post: PostRead })
{
  const { t } = useTranslation("home");
  const { showSuccessToast, showErrorToast } = useCustomToast();
  const postPath = `/post/${post.id}`;
  const onProfile = useMatch("/profile/:id");
  const navigate = useNavigate();
  const like = usePostLike(post);
  const bookmark = usePostBookmark(post);
  const items = [
    { name: "Reply", icon: ChatCircle, count: post.comment_count },
    { name: "Like", icon: Heart, count: like.likeCount, active: like.liked, pending: like.isPending, color: "text-ink-red" },
    { name: "Bookmark", icon: BookmarkSimple, active: bookmark.bookmarked, pending: bookmark.isPending, color: "text-primary" },
    { name: "Share", icon: PaperPlaneTilt }
  ];

  const handleCardClick = (e: React.MouseEvent<HTMLElement>) =>
  {
    const selection = window.getSelection()?.toString();
    if (selection && selection.length > 0)
    {
      return;
    }

    const target = e.target as HTMLElement;
    if (target.closest("a, button, input, textarea"))
    {
      return;
    }

    navigate(postPath);
  };

  const handleBtnClick = async (action: string, button: HTMLButtonElement) =>
  {
    switch (action)
    {
      case "Reply":
        navigate(postPath, {
          state: { focusComment: true }
        });
        break;
      case "Like":
        button.querySelector("svg")?.animate(
          [{ transform: "scale(1)" }, { transform: like.liked ? "scale(0.75)" : "scale(1.35)" }, { transform: "scale(1)" }],
          { duration: 280, easing: "ease-out" }
        );
        like.toggleLike();
        break;
      case "Bookmark":
        bookmark.toggleBookmark();
        break;
      case "Share":
        try
        {
          await navigator.clipboard.writeText(window.location.origin + postPath);
          showSuccessToast(t("link_copied"));
        }
        catch
        {
          showErrorToast(t("copy_failed"));
        }
        break;
    }
  }

  return (
    <article onClick={handleCardClick} className="relative flex gap-3 p-3 pb-0 border-y border-rule-light dark:border-rule-dim ">
      <Link to={postPath} aria-label="View post" className="absolute inset-0 pointer-events-none"></Link>
      <Link to={`/profile/${post.author.account_id}`} className="self-start flex">
        <Avatar src={post.author.avatar_url ?? undefined} />
      </Link>
      <div className="w-full min-w-0">
        <div className="flex items-center">
          <div className="flex items-center min-w-0 flex-1">
            <Link to={`/profile/${post.author.account_id}`} className="h5 truncate">{post.author.display_name}</Link>
            <PostTime date={post.created_at} />
          </div>
          <PostMenu post={post} />
        </div>
        {onProfile && post.parent_id != null && (
          <Link to={`/post/${post.parent_id}`} className="text-sm text-primary-text dark:text-primary hover:underline">
            {t("profile:view_parent")}
          </Link>
        )}
        <p dir="auto" className="whitespace-pre-wrap wrap-anywhere">{post.content}</p>
        {post.attachment_url && <PostImage key={post.attachment_url} src={`${client.getConfig().baseUrl ?? ""}${post.attachment_url}`} />}
        <div className="flex justify-between items-center py-1 text-ink-gray dark:text-ink-slate">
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
