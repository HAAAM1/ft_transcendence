import { ArrowLeftIcon as ArrowLeft } from "@phosphor-icons/react";
import { useNavigate } from 'react-router';

interface BackButtonProps {
    fallbackPath?: string;
}

function BackButton({ fallbackPath  = "/" }: BackButtonProps) {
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
            aria-hidden="false"
            aria-label="Go back"
            className="p-2 rounded-full pill me-2 cursor-pointer absolute start-3"
        >
            <ArrowLeft weight="bold" size={20} className="text-ink-black dark:text-ink-white" />
        </button>
    );
}


export default BackButton;
