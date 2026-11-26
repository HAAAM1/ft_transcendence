import { faXmark } from "@fortawesome/free-solid-svg-icons";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";

const MAX_FILE_SIZE = 5 * 1024 * 1024; // 5MB
const ACCEPTED_TYPES = ["image/jpeg", "image/png"];
const MAX_CHARS = 280;

const schema = z
    .object({
        document: z
            .instanceof(FileList)
            .optional()
            .refine(
                (files) => !files || files.length === 0 || files[0]?.size <= MAX_FILE_SIZE,
                "Max file size is 5MB."
            )
            .refine(
                (files) => !files || files.length === 0 || ACCEPTED_TYPES.includes(files[0]?.type),
                "Only .jpg and .png files are allowed."
            ),

        text: z
            .string()
            .max(MAX_CHARS, `text cannot exceed ${MAX_CHARS} characters.`)
            .optional(),
    })
    .refine(
        (data) => {
            const hasFile = data.document && data.document.length > 0;
            const hasText = data.text && data.text.trim().length > 0;
            return hasFile || hasText;
        },
        {
            message: "Please provide either a file or a text.",
            path: ["text"], // Attaches the error to errors.text
        }
    );

function CreatePost() {
    const {
        register,
        handleSubmit,
        watch,
        resetField,
        formState: { errors },
    } = useForm({
        resolver: zodResolver(schema),
        mode: "onChange",
    });

    const textValue = watch("text") || "";
    const watchedFiles = watch("document");
    const hasFile = Boolean(watchedFiles && watchedFiles.length > 0);


    const selectedFile = watchedFiles?.[0];

    const handleRemove = () => {
        resetField('document');
    };

    const onSubmit = (data) => {
        console.log("Submitted:", {
            file: data.document?.[0] || null,
            text: data.text || "",
        });
    };

    return (
        <div className="flex w-full h-screen justify-center absolute left-0 z-11 bg-black/30">
            <div className="flex flex-col p-5 w-150 absolute top-20 bg-light-bg dark:bg-dark-bg rounded-3xl">
                <button className="self-end pill p-2 px-3">
                    <FontAwesomeIcon icon={faXmark} size="sm" />
                </button>
                <form onSubmit={handleSubmit(onSubmit)}>
                    <div className="p-4 pt-2">
                        <textarea
                            {...register("text")}
                            placeholder="What's happening?" className="field-sizing-content
                        resize-none max-h-60 w-full focus:outline-none placeholder-ink-gray placeholder:text-lg dark:placeholder-ink-slate" ></textarea>
                        <div className="font-bold text-end">
                            <span className={`${textValue.length > MAX_CHARS ? "text-red-600 dark:text-red-500" : ""}`}>{textValue.length}</span>
                            <span> / {MAX_CHARS}</span>
                        </div>
                    </div>
                    <div className="flex justify-between items-center pt-2 text-sm">
                        <div>
                            <label class="block">
                                <span class="sr-only">Choose file</span>
                                <input
                                    type="file"
                                    {...register("document")}
                                    className="file:b-outline file:hover:b-outline-hover dark:file:hover:bg-pill-hover-dark file:me-4 dark:file:text-primary" />
                            </label>
                            {errors.document && <p className="err-msg text-red-600 dark:text-red-500">{errors.document.message}</p>}
                        </div>
                        <button className={`btn py-2 ${!errors.text && (textValue.length > 0 || hasFile) ? "opacity-100" : "opacity-50"}`} type="submit">Post</button>
                    </div>
                    {selectedFile && (
                        <div>
                            <span>{selectedFile.name}</span>
                            <button type="button" onClick={handleRemove}>
                                Remove
                            </button>
                        </div>
                    )}
                </form>
            </div>
        </div>
    );
}

export default CreatePost;