import Logo from './Logo';

function FormHeader({ text }) {
    return (
        <header className="flex flex-col items-center mb-10">
            <Logo />
            <h1 className="h1 mt-5">{text}</h1>
        </header>
    );
}

export default FormHeader;