import { Link } from 'react-router';

interface FormSwitchProps {
    text: string;
    link: string;
    name: string;
}

function FormSwitch({ text, link, name }: FormSwitchProps) {
    return (
        <div className="m-3">
            <p className="text-ink-gray dark:text-ink-slate font-semibold">{text} <Link to={link} className="link">{name}</Link></p>
        </div>
    );
}

export default FormSwitch;
