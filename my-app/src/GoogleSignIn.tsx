import { useTranslation } from 'react-i18next';
import googleLogo from '../assets/google-logo.png'

function GoogleSignIn() {
    const {t} = useTranslation("google_sign_in")
    return (
        <div className="w-full mb-5 rounded-full">
            <button className="flex w-full justify-center items-center btn bg-light-bg text-ink-black border border-ink-slate dark:border-0 \
                hover:brightness-97 focus:brightness-97 dark:hover:brightness-90 dark:focus:brightness-90 focus:outline-none">
                <img src={googleLogo} className="size-6 me-2" alt="google-logo" />
                <span>{t("button_text")}</span>
            </button>
        </div>
    );
}

export default GoogleSignIn;