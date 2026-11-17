import { Link } from 'react-router-dom';
import { faArrowLeft } from '@fortawesome/free-solid-svg-icons';
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';


function BackButton({ path }) {
    return (
        <Link to={path} className="p-2 rounded-full border border-rule-light dark:border-rule-dim pill me-2">
            <FontAwesomeIcon icon={faArrowLeft} className="text-ink-black dark:text-ink-white cursor-pointer" />
        </Link>
    );
}

export default BackButton;