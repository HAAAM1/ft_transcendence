import Post from "./Post";
import TopHeader from "./TopHeader";
import SearchBar from "./SearchBar";
import NavMenu from "./NavMenu";
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faUserPlus, faUserXmark } from '@fortawesome/free-solid-svg-icons';
import { faComment } from "@fortawesome/free-regular-svg-icons";
import Avatar from "./Avatar";
import { MapPin } from "lucide-react";
import { useTranslation } from "react-i18next";

function Profile({ user }) {
    const {t} = useTranslation("profile")
    return (
        <>
            <div tabIndex={0} className="w-full sm:w-150 border-x border-rule-light dark:border-rule-dim overflow-hidden">
                <TopHeader user={{ name: "Name", posts: 0 }} />
                <div className="p-4 flex flex-col text-sm border-inherit" >
                    <div className="flex items-center mb-4 sm:mb-0">
                        <Avatar size={100} />
                        <div className="flex flex-col ms-4">
                            <h1 className="h1 mb-1">John Doe</h1>
                            <p className="flex font-bold text-sm text-ink-gray dark:text-ink-slate">
                                <MapPin size={18} className="me-1" />
                                <span className="text-sm">Location</span>
                            </p>
                        </div>
                    </div>
                    <div className="flex justify-end w-full border-inherit">
                        <button className="flex-1 sm:flex-none pill border-2 border-inherit me-2">
                            <FontAwesomeIcon icon={faComment} size="lg" />
                            <span className="ms-1 font-bold"></span>
                        </button>
                        {/* <button className="flex-1 sm:flex-none btn py-2">
                            <FontAwesomeIcon icon={faUserPlus} className="me-1" />
                            <span>{t("add_friend")}</span>
                        </button> */}
                        {/* <button className="flex-1 sm:flex-none btn-outline border-inherit text-ink-gray dark:text-ink-slate \
                        bg-inherit">{t("requested")}</button> */}
                        {/* <button className="flex-1 sm:flex-none btn bg-ink-red me-1 py-2">
                            <FontAwesomeIcon icon={faUserXmark} className="me-1" />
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