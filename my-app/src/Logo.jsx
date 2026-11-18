import siteLogo from '../assets/logo.png'
import { Link } from 'react-router-dom';
import { useLocation } from 'react-router-dom';

function Logo() {
    const { pathname } = useLocation();
    const style = pathname !== "/login" && pathname !== "/signup" ? "w-6 sm:w-10" : "w-10"
    return (
        <Link to="/">
            <img src={siteLogo} alt="twitter-logo" className={`${style}`} />
        </Link>
    );
}

export default Logo;