import { Link, useLocation } from "react-router";

function Logo()
{
  const { pathname } = useLocation();
  const size = pathname === "/login" ? "size-15" : "size-8 sm:size-10";

  return (
    <Link to="/">
      <img src="/logo.svg" alt="Echos" className={size} />
    </Link>
  );
}

export default Logo;
