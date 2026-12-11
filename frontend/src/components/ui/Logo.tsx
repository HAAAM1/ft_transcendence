import siteLogo from '../../assets/logo.png'
import { Link } from 'react-router';
import { useLocation } from 'react-router';

function Logo() {
    const { pathname } = useLocation();
    const style = pathname !== "/login" && pathname !== "/signup" ? "w-8 sm:w-10" : "w-15"
    return (
        <Link to="/">
            <img src={siteLogo} alt="logo" className={style} />
        </Link>
    );
}

export default Logo;