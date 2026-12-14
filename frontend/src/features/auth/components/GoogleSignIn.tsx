import { useTranslation } from 'react-i18next';
import googleLogo from '../assets/google-logo.png'

function GoogleSignIn() {
    const {t} = useTranslation("google_sign_in")
    return (
        <div className="w-full mb-5 rounded-full ">
            <button className="flex w-full justify-center items-center btn bg-light-bg text-ink-black border border-ink-slate \
                hover:brightness-98 focus:brightness-98 focus:outline-none">
                <img src={googleLogo} className="size-6 me-2" alt="google-logo" />
                <span>{t("button_text")}</span>
            </button>
        </div>
    );
}

export default GoogleSignIn;