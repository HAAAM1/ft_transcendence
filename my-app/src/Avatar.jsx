import defaultProfile from '../assets/default_profile.png'

function Avatar({ user, size=40 }) {
    const imgURL = user && user.avatar ? user.avatar : defaultProfile;

    return (
        <div className="shrink-0">
            <img src={imgURL} width={size} className="rounded-full hover:brightness-90 transition-[filter] ease-in-out" alt="avatar" />
        </div>
    );
}

export default Avatar;