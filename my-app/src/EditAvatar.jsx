import Avatar from "./Avatar";
import { MapPin } from "lucide-react";
import TopHeader from "./TopHeader";

function EditAvatar() {
    return (
        <>
            <TopHeader title={"Edit Avatar"} />
            <div className="p-4 flex flex-col text-sm border-b border-inherit" >
                <div className="flex items-center mb-4 sm:mb-0">
                    <Avatar size={100} />
                    <div className="flex flex-col ms-4">
                        <label htmlFor="document" className="btn-outline w-fit" >
                            <span>Choose file</span>
                            <input type="file" accept="image/png, image/jpeg" id="document" className="sr-only" />
                        </label>
                        <span className="info text-ink-gray dark:text-ink-slate">JPG, PNG or WebP, up to 5 MB.</span>
                    </div>
                </div>
                <div className="flex justify-end w-full border-inherit">
                    <button className="flex-1 sm:flex-none pill border-2 border-inherit me-2">
                        <span className="ms-1 font-bold">Cancel</span>
                    </button>
                    <button className="flex-1 sm:flex-none btn py-1">Save avatar</button>
                </div>
            </div>
        </>
    );
}

export default EditAvatar;