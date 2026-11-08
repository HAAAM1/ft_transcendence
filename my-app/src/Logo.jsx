import siteLogo from '../assets/logo.png'
import { Link } from 'react-router-dom';

function Logo() {
    return (
        <Link to="/">
            <img src={siteLogo} alt="twitter-logo" className="w-6 sm:w-10" />
        </Link>
    );
}

export default Logo;