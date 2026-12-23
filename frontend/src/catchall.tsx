import LegalLinks from "./components/layout/LegalLinks";
import img from './assets/404.png'

export default function Component()
{
    return (
        <div className="flex min-h-dvh flex-col items-center justify-center gap-4 bg-light-bg dark:bg-dark-bg w-full">
            <img src={img} className="max-h-[80dvh] object-contain" alt="404" />
            <LegalLinks />
        </div>
    );
}