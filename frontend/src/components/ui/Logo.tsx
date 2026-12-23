import logo from "../../assets/echos.svg";
import { Link } from "react-router";

export function EchosBrand({ large = false, nameClass = "" }: { large?: boolean; nameClass?: string }) {
  return (
    <span dir="ltr" className="inline-flex w-fit items-center gap-0.5 whitespace-nowrap font-display font-extrabold tracking-tight">
      <img src={logo} alt="echos" className={large ? "size-14" : "size-8 sm:size-10"} />
      <span aria-hidden="true" className={`${large ? "text-4xl drop-shadow-sm" : "text-xl sm:text-2xl"} ${nameClass}`}>
        chos
      </span>
    </span>
  );
}

export default function Logo({ nameClass }: { nameClass?: string }) {
  return (
    <Link to="/" className="flex w-fit">
      <EchosBrand nameClass={nameClass} />
    </Link>
  );
}
