import { faPlus, faXmark } from "@fortawesome/free-solid-svg-icons";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";

function CreatePost() {
    return (
        <div className="flex w-full h-screen justify-center absolute left-0 z-11 bg-black/30">
            <div className="flex flex-col p-5 w-150 absolute top-2 bg-light-bg dark:bg-dark-bg rounded-3xl">
                <button className="self-end pill p-2 px-3">
                    <FontAwesomeIcon icon={faXmark} size="sm" />
                </button>
                <div className="p-4">
                    <textarea type="text" placeholder="What's happening?" className="field-sizing-content
                    resize-none max-h-60 w-full focus:outline-none placeholder-ink-gray placeholder:text-lg dark:placeholder-ink-slate " ></textarea>
                </div>
                <div className="flex justify-between items-center pt-2 text-sm">
                    <button className="pill border border-rule-light dark:border-rule-dim">
                        <FontAwesomeIcon icon={faPlus}  className="me-1" />
                        <span className="font-bold">Add media</span>
                    </button>
                    <button className="btn py-2">Post</button>
                </div>
            </div>
        </div>
    );
}

export default CreatePost;