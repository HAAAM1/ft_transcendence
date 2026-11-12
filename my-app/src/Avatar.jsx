import { useLocation } from 'react-router-dom';
import defaultProfile from '../assets/default_profile.png'

function Avatar({ user }) {
    const { pathname } = useLocation();
    const size = pathname === "/profile" ? "size-30" : "size-10";
    const imgURL = user && user.avatar ? user.avatar : defaultProfile;

    return (
        <a tabIndex="-1" href="#">
            <img src={imgURL} className={`${size} rounded-full`} alt="profile image" />
        </a>
    );
}

export default Avatar;