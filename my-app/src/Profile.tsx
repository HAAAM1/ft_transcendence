import Post from "./Post";
import SearchBar from "./SearchBar";
import NavMenu from "./NavMenu";
import Avatar from "./Avatar";
import { useTranslation } from "react-i18next";
import BackButton from "./BackButton";
// TODO(migration): Phosphor's unsuffixed exports are deprecated; aliases preserve existing names.
import { ChatCircleIcon as ChatCircle, UserPlusIcon as UserPlus, UserMinusIcon as UserMinus } from "@phosphor-icons/react";

interface ProfileProps {
    user?: unknown;
}

function Profile({ user }: ProfileProps) {
    const { t } = useTranslation("profile")
    return (
        <>
            <div tabIndex={0} className="w-full sm:w-150 max-w-full border-x border-rule-light dark:border-rule-dim">
                <header className="flex items-center sticky top-0 bg-light-bg dark:bg-dark-bg border-b border-inherit p-4 py-2 z-10">
                    <BackButton />
                    <div className="min-w-0">
                        <h2 className="h2 truncate">Name</h2>
                        <span className="h6 text-ink-gray dark:text-ink-slate">0 posts</span>
                    </div>
                </header>
                <div className="p-4 flex flex-col text-sm border-inherit" >
                    <div className="flex items-center mb-4 sm:mb-0">
                        <Avatar size={100} />
                        <div className="flex flex-col ms-4">
                            <h1 className="h1 mb-1">John Doe</h1>
                            <p className="flex font-bold text-sm text-ink-gray dark:text-ink-slate">
                                <span className="text-sm">Location</span>
                            </p>
                        </div>
                    </div>
                    <div className="flex gap-2 justify-end w-full border-inherit">
                        <button className="flex justify-center  items-center flex-1 sm:flex-none pill border-2 border-inherit">
                            <ChatCircle aria-hidden="true" size={25} />
                            <span className="ms-1 font-bold">{t("message")}</span>
                        </button>
                        {/* <button className="flex justify-center items-center  flex-1 sm:flex-none btn py-2">
                            <UserPlus aria-hidden="true" size={25} weight="bold" className="me-1" />
                            <span>{t("add_friend")}</span>
                        </button> */}
                        {/* <button className="flex-1 sm:flex-none btn-outline border-inherit text-ink-gray dark:text-ink-slate \
                        bg-inherit">{t("requested")}</button> */}
                        {/* <button className="flex items-center flex-1 sm:flex-none btn bg-ink-red me-1 py-2">
                            <UserMinus aria-hidden="true" size={25} weight="bold" className="me-1" />
                            <span>{t("remove_friend")}</span>
                        </button> */}
                        <button className="flex-1 sm:flex-none btn py-1">{t("edit_profile")}</button>
                    </div>
                </div>
                <div className="p-4">
                    <p>
                        Lorem ipsum dolor sit amet, consectetur adipisicing elit.
                        Consequatur enim expedita vitae recusandae velit illum molestiae debitis nostrum eius.
                        Similique mollitia quas repellendus, sequi blanditiis iure deserunt reiciendis dignissimos architecto?
                    </p>
                    <div className="mt-4">
                        <a className="font-bold" href="#">0 <span className="font-normal text-ink-gray dark:text-ink-slate">Friends</span></a>
                    </div>
                </div>
                <NavMenu items={[t("posts"), t("comments"), t("likes")]} />
                <section>
                    <Post />
                    <Post />
                </section>
            </div>
            <SearchBar />
        </>
    );
}

export default Profile;
