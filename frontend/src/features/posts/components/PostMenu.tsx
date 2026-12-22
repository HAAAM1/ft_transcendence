import { DotsThreeIcon, TrashIcon } from "@phosphor-icons/react";
import { useId, useRef } from "react";
import { useTranslation } from "react-i18next";
import { useMatch, useNavigate } from "react-router";
import type { PostRead } from "../../../client";
import { useCurrentAccount } from "../../../hooks/accounts";
import { useDeleteComment } from "../../../hooks/comments";
import { useDeletePost } from "../../../hooks/posts";

export default function PostMenu({ post }: { post: PostRead })
{
  const menuId = useId();
  const dialog = useRef<HTMLDialogElement>(null);
  const { t } = useTranslation(["home", "delete_account", "comments"]);
  const { data: account } = useCurrentAccount();
  const deletePost = useDeletePost();
  const deleteComment = useDeleteComment(post.parent_id ?? post.id);
  const isComment = post.parent_id != null;
  const deletion = isComment ? deleteComment : deletePost;
  const deleteLabel = isComment ? t("comments:delete") : t("delete_post");
  const postPage = useMatch("/post/:id");
  const navigate = useNavigate();

  if (!account || (account.id !== post.author.account_id && account.role?.name !== "ADMIN"))
  {
    return null;
  }

  function handleDelete()
  {
    if (deletion.isPending)
    {
      return;
    }

    deletion.mutate(post.id, {
      onSuccess: () =>
      {
        dialog.current?.close();
        if (Number(postPage?.params.id) === post.id)
        {
          const path = isComment ? `/post/${post.parent_id}` : "/";
          navigate(path, { replace: true });
        }
      },
    });
  }

  return (
    <>
      <button
        type="button"
        aria-label={isComment ? t("comments:options") : t("post_options")}
        popoverTarget={menuId}
        disabled={deletion.isPending}
        className="pill p-2 group"
      >
        <DotsThreeIcon size={20} weight="bold" className="text-ink-gray dark:text-ink-slate group-hover:text-ink-white" />
      </button>
      <div id={menuId} popover="auto" className="card comment-menu p-0 shadow-lg">
        <button
          type="button"
          popoverTarget={menuId}
          popoverTargetAction="hide"
          disabled={deletion.isPending}
          onClick={() => dialog.current?.showModal()}
          className="flex items-center gap-2 whitespace-nowrap rounded-full p-3 font-semibold text-red-800 dark:text-red-300 hover:bg-slate-200 dark:hover:bg-slate-800"
        >
          <TrashIcon size={18} />
          {deleteLabel}
        </button>
      </div>
      <dialog
        ref={dialog}
        aria-labelledby={`${menuId}-title`}
        aria-describedby={`${menuId}-warning`}
        className="card m-auto w-[calc(100%-2rem)] max-w-sm p-6 text-ink-black shadow-xl backdrop:bg-overlay dark:text-ink-white"
        onClick={event => event.stopPropagation()}
        onCancel={event =>
        {
          if (deletion.isPending)
          {
            event.preventDefault();
          }
        }}
        onClose={() => deletion.reset()}
      >
        <h2 id={`${menuId}-title`} className="h3 mb-2">{deleteLabel}</h2>
        <p id={`${menuId}-warning`} className="text-ink-gray dark:text-ink-slate">{isComment ? t("comments:confirmDelete") : t("confirm_delete_post")}</p>
        {deletion.isError && <p role="alert" className="form-err-msg">{t("delete_post_error")}</p>}
        <div className="mt-5 flex flex-wrap items-center justify-end gap-2 border-inherit">
          <button
            type="button"
            className="pill flex-1 border-2 border-inherit font-bold disabled:opacity-50 sm:flex-none"
            disabled={deletion.isPending}
            onClick={() => dialog.current?.close()}
          >
            {t("delete_account:cancel")}
          </button>
          <button
            type="button"
            className="btn flex-1 border-ink-red bg-ink-red py-2 text-ink-white disabled:opacity-50 sm:flex-none"
            disabled={deletion.isPending}
            onClick={handleDelete}
          >
            {t(deletion.isPending ? "delete_account:deleting" : "delete_account:confirm")}
          </button>
        </div>
      </dialog>
    </>
  );
}
