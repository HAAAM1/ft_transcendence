import { Link } from 'react-router-dom';

interface FormSwitchProps {
    text: string;
    link: string;
    name: string;
}

function FormSwitch({ text, link, name }: FormSwitchProps) {
    return (
        <div className="m-3">
            <p className="text-ink-gray dark:text-ink-slate">{text} <Link to={link} className="link">{name}</Link></p>
        </div>
    );
}

export default FormSwitch;
