import defaultProfile from '../assets/default_profile.png'

function Avatar({ user, size=10 }) {
    const imgURL = user && user.avatar ? user.avatar : defaultProfile;
    const imgSize = size === 30 ? `sm:size-${size}` : `size-${size}`

    return (
        <a tabIndex="-1" href="#" className="shrink-0">
            <img src={imgURL} className={`${imgSize} rounded-full hover:brightness-90 transition-[filter] ease-in-out`} alt="profile image" />
        </a>
    );
}

export default Avatar;