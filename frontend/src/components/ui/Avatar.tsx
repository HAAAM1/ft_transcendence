import defaultProfile from '../../assets/default_profile.png'
import { useLocation } from 'react-router';

interface AvatarProps {
    user?: {
        avatar?: string;
    };
    src?: string;
    size?: number;
    isFriend?: boolean
}

function Avatar({ user, src, size = 40, isFriend = false }: AvatarProps) {
    // const imgURL = user && user.avatar ? user.avatar : defaultProfile;
    const { pathname } = useLocation();

    return (
        <div className="relative shrink-0">
            <img src={src || defaultProfile} onError={event => {
                if (event.currentTarget.getAttribute("src") !== defaultProfile) event.currentTarget.src = defaultProfile;
            }} width={size} className="rounded-full hover:brightness-90 transition-[filter] ease-in-out" alt="" />
            {isFriend &&
                (
                    size > 48 ?
                        // <span className="absolute bottom-1 inset-e-1 inline-block size-20/100 bg-ink-green border-4 border-ink-white dark:border-dark-bg rounded-full"></span>
                        <span className="absolute bottom-1 inset-e-1 inline-block size-20/100 border-4 border-ink-white dark:border-dark-bg bg-transparent rounded-full">
                            <span className="absolute inline-block size-full border-3 border-ink-slate bg-ink-white dark:bg-dark-bg rounded-full"></span>
                        </span>                        
                        :
                        <span className="absolute bottom-0 inset-e-0 inline-block size-30/100 bg-ink-green border-3 border-ink-white dark:border-dark-bg rounded-full"></span>
                        // <span className="absolute bottom-0 inset-e-0 inline-block size-32/100 border-3 border-ink-white dark:border-dark-bg bg-transparent rounded-full">
                        //     <span className="absolute inline-block size-full border-2 border-ink-slate bg-ink-white dark:bg-dark-bg rounded-full"></span>
                        // </span>
                )
            }
        </div>
    );
}

export default Avatar;
