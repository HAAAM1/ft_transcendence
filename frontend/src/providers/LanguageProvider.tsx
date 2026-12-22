import { useEffect } from "react";
import { useTranslation } from "react-i18next";
import '../i18n'


export default function LanguageProvider({children})
{
    const {i18n}  = useTranslation()
    useEffect(()=>
    {
        const dir:string = i18n.dir(i18n.language)
        document.documentElement.dir = dir;
        document.documentElement.lang = i18n.language;
    }, [i18n])
    return <>
        {children}
    </>
}