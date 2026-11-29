import { faXmark, faPlus } from "@fortawesome/free-solid-svg-icons";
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
            .max(MAX_CHARS)
            .optional(),
    })
    .refine(
        (data) => {
            const hasFile = data.document && data.document.length > 0;
            const hasText = data.text && data.text.trim().length > 0;
            return hasFile || hasText;
        }
    );

function CreatePost({ onClosePopUp }) {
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
        <div className="flex w-full h-screen justify-center fixed top-0 left-0 z-11 bg-black/30">
            <div className="flex w-full h-full fixed sm:top-20 justify-center sm:px-5">
                <div className="flex flex-col p-5 h-full max-w-150 sm:h-fit w-full top-0 bg-light-bg dark:bg-dark-bg sm:rounded-3xl">
                    <button onClick={onClosePopUp} className="self-end pill p-2 px-3">
                        <FontAwesomeIcon icon={faXmark} size="sm" />
                    </button>
                    <form onSubmit={handleSubmit(onSubmit)}>
                        <div className="pt-2">
                            <textarea
                                {...register("text")}
                                placeholder="What's happening?" className="field-sizing-content
                        resize-none max-h-60 w-full focus:outline-none placeholder-ink-gray placeholder:text-lg dark:placeholder-ink-slate" ></textarea>
                            <div className="font-bold text-end">
                                <span className={`${textValue.length > MAX_CHARS ? "text-ink-red" : ""}`}>{textValue.length}</span>
                                <span> / {MAX_CHARS}</span>
                            </div>
                        </div>
                        <div className="flex justify-between items-center pt-2 text-sm">
                            <div>
                                <label htmlFor="document" className="btn-outline" >
                                    <FontAwesomeIcon icon={faPlus} className="me-1" />
                                    <span>Add media</span>
                                    <input type="file" accept="image/png, image/jpeg" id="document" {...register("document")} className="sr-only" />
                                </label>
                            </div>
                            <button className={`btn py-2 ${!errors.text && !errors.document && (textValue.length > 0 || hasFile) ? "opacity-100" : "opacity-50"}`} type="submit">Post</button>
                        </div>
                        {(errors.document && <p className="err-msg">{errors.document.message}</p>) || <p className="info">JPG or PNG, up to 5 MB.</p>}
                        {selectedFile && (
                            <div className="mt-1">
                                <button type="button" onClick={handleRemove} className="pill p-1 px-2 me-1">
                                    <FontAwesomeIcon icon={faXmark} size="sm" />
                                </button>
                                <span>{selectedFile.name}</span>
                            </div>
                        )}
                    </form>
                </div>
            </div>

        </div>
    );
}

export default CreatePost;