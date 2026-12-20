import { useMyProfilePath } from "../../../hooks/profile";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Link } from "react-router";
import Avatar from "../../../components/ui/Avatar";
import CharCounter from "../../../components/ui/CharCounter";

import { useTranslation } from "react-i18next";
import { useCreateComment } from "../../../hooks/comments";
import { useCurrentAccount } from "../../../hooks/accounts";

const MAX_CHARS = 255;
function CreatePostComment({ postId, autoFocus = false }: { postId: number; autoFocus?: boolean }) {
    const { t } = useTranslation("comments");
    const { mutate, isPending } = useCreateComment(postId);
    const { data } = useCurrentAccount();
    const myProfilePath = useMyProfilePath();
    const schema = z
        .object({
            text: z
                .string().trim()
                .min(1)
                .max(MAX_CHARS)
        });

    const {
        register,
        handleSubmit,
        watch,
        reset,
        formState: { isValid },
    } = useForm<z.infer<typeof schema>>({
        resolver: zodResolver(schema),
        mode: "onChange",
        defaultValues: { text: "" },
    });

    const commentText = watch("text") || "";
    const onSubmit = (data: z.infer<typeof schema>) => {
        mutate({ content: data.text }, { onSuccess: () => reset() });
    };

    return (
        <form onSubmit={handleSubmit(onSubmit)} className="p-3 flex flex-col gap-2 border-b border-inherit">
            <div className="flex gap-3 items-center">
                <Link to={myProfilePath} className="self-start flex">
                    <Avatar src={data.profile.avatar_url} />
                </Link>
                <textarea
                    {...register("text")}
                    autoFocus={autoFocus}
                    readOnly={isPending}
                    aria-label={t("placeholder")}
                    placeholder={t("placeholder")} maxLength={MAX_CHARS} className="field-sizing-content
                        resize-none max-h-30 w-full focus:outline-none placeholder-ink-gray placeholder:text-lg dark:placeholder-ink-slate"></textarea>
            </div>
            <div className="self-end flex gap-2 items-center">
                <CharCounter len={commentText.length} max_chars={MAX_CHARS} isSubtle={false} />
                <button type="submit" disabled={!isValid || isPending} className="btn py-2 disabled:opacity-50">{t("reply")}</button>
            </div>
        </form>
    );
}

export default CreatePostComment;