import { faArrowLeft } from '@fortawesome/free-solid-svg-icons';
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { useNavigate } from 'react-router-dom';

function BackButton({ fallbackPath = "/" }) {
    const navigate = useNavigate();

    const handleBack = () => {
        if (window.history.state && window.history.state.idx > 0) {
            navigate(-1);
        } else {
            navigate(fallbackPath, { replace: true });
        }
    };

    return (
        <button 
            type="button"
            onClick={handleBack} 
            aria-label="Go back"
            className="p-2 rounded-full pill me-2 cursor-pointer"
        >
            <FontAwesomeIcon icon={faArrowLeft} className="text-ink-black dark:text-ink-white" />
        </button>
    );
}


export default BackButton;