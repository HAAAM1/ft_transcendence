import { Link } from 'react-router-dom';

function FormSwitch({ text, link, name }) {
    return (
        <div className="m-3">
            <p className="text-ink-gray dark:text-ink-slate">{text} <Link to={link} className="link">{name}</Link></p>
        </div>
    );
}

export default FormSwitch;