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
            <div tabIndex={0} className="w-full sm:w-150 border-x border-rule-light dark:border-rule-dim">
                {pathname === "/settings" ?
                    <>
                        <TopHeader />
                        <ul className="border-inherit">
                            <ProfileSection />
                        </ul>
                    </>
                    :
                    <Routes>
                        <Route path="profile" element={<UpdateProfile />} />
                        <Route path="profile/avatar" element={<EditAvatar />} />
                    </Routes>
                }
            </div>
            <SearchBar />
        </>
    );
}

export default Settings;