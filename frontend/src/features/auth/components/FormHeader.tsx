import Logo from '../../../components/ui/Logo';

interface FormHeaderProps {
    text: string;
}

function FormHeader({ text }: FormHeaderProps) {
    return (
        <header className="flex flex-col items-center mb-10">
            <Logo />
            <h1 className="h1 text-ink-black mt-5">{text}</h1>
        </header>
    );
}

export default FormHeader;
