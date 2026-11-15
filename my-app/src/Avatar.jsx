import defaultProfile from '../assets/default_profile.png'

function Avatar({ user, size=40 }) {
    const imgURL = user && user.avatar ? user.avatar : defaultProfile;

    return (
        <a tabIndex="-1" href="#" className="shrink-0">
            <img src={imgURL} width={size} className="rounded-full hover:brightness-90 transition-[filter] ease-in-out" alt="avatar" />
        </a>
    );
}

export default Avatar;