import { useMyProfilePath } from "../../../hooks/profile";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Link } from "react-router";
import Avatar from "../../../components/ui/Avatar";
import CharCounter from "../../../components/ui/CharCounter";

const MAX_CHARS = 280;
function CreatePostComment({ autoFocus = false }) {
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
        formState: { isValid, isSubmitting },
    } = useForm<z.infer<typeof schema>>({
        resolver: zodResolver(schema),
        mode: "onChange",
    });

    const commentText = watch("text") || "";
    const onSubmit = (data: z.infer<typeof schema>) => {
        console.log("Valid form data:", data)
    };

    return (
        <form onSubmit={handleSubmit(onSubmit)} className="p-3 flex flex-col gap-2 border-b border-inherit">
            <div className="flex gap-3 items-center">
                <Link to={myProfilePath} className="self-start flex">
                    <Avatar />
                </Link>
                <textarea
                    {...register("text")}
                    autoFocus={autoFocus}
                    placeholder={"Post your Replay"} maxLength={280} className="field-sizing-content
                        resize-none max-h-30 w-full focus:outline-none placeholder-ink-gray placeholder:text-lg dark:placeholder-ink-slate"></textarea>
            </div>
            <div className="self-end flex gap-2 items-center">
                <CharCounter len={commentText.length} max_chars={MAX_CHARS} isSubtle={false} />
                <button type="submit" disabled={!isValid || isSubmitting} className="btn py-2 disabled:opacity-50">Reply</button>
            </div>
        </form>
    );
}

export default CreatePostComment;