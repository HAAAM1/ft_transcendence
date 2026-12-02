import { useTranslation } from 'react-i18next';
import FormHeader from './FormHeader';
import FormSwitch from './FormSwitch';
import GoogleSignIn from './GoogleSignIn';
import SeparatorLine from './SeparatorLine';


function LogIn() {

    const {t} = useTranslation("login")
    return (
        <div className="w-full flex flex-col items-center p-10">
            <FormHeader text={t("title")} />
            <FormSwitch text={t("formswitch.text")} link="/signup" name={t("formswitch.name")} />
            <GoogleSignIn />
            <SeparatorLine />
            <form className="flex flex-col w-full">
                <label for="email" className="label">{t("label.email")}</label>
                <input className="input" type="email" name="email" id="email" autoFocus />
                <label for="password" className="label">{t("label.password")}</label>
                <input className="input" type="password" name="password" id="password" />
                <button className="btn mt-2" type="submit">{t("button.submit")}</button>
            </form>
        </div>
    );
}

export default LogIn;