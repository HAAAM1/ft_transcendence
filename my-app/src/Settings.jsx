import SearchBar from "./SearchBar";
import TopHeader from "./TopHeader";
import ProfileSection from "./ProfileSection";
import { Routes, Route } from 'react-router-dom';
import UpdateProfile from "./UpdateProfile";
import { useLocation } from 'react-router-dom';
import EditAvatar from "./EditAvatar";

function Settings() {
    const { pathname } = useLocation();

    return (
        <>
            <section tabIndex={0} className="w-full sm:w-150 max-w-full border-x border-rule-light dark:border-rule-dim">
                {pathname === "/settings" ?
                    <>
                        <TopHeader title={"Settings"} />
                        <ProfileSection />
                    </>
                    :
                    <Routes>
                        <Route path="profile" element={<UpdateProfile />} />
                        <Route path="profile/avatar" element={<EditAvatar />} />
                    </Routes>
                }
            </section>
            <SearchBar />
        </>
    );
}

export default Settings;