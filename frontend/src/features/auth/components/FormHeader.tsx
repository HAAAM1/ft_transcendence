import { CreateAccountError } from '../../../client';
import Logo from '../../../components/ui/Logo';

interface FormHeaderProps {
    text: string;
    isError: boolean;
    error: Error | CreateAccountError | null;
}

function FormHeader({ isError, error, text }: FormHeaderProps) {
    return (
        <header className="flex flex-col items-center mb-10">
            <Logo />
            <h1 className="h1 text-ink-black mt-5">{text}</h1>
            {/* {isError && error && "message" in error && (
                <p>Error: {String(error.message)}</p>
            )} */}
        </header>
    );
}

export default FormHeader;
