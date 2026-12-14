import Logo from "../components/ui/Logo";
import img from '../assets/social_media.png'
import GoogleSignIn from "../features/auth/components/GoogleSignIn";
import { EnvelopeSimpleIcon as EnvelopeSimple } from "@phosphor-icons/react";
import { Link } from "react-router";

export default function LandingPage() {
    return (
        <>
            {/* <nav className="flex p-3 justify-between items-center w-7xl max-w-full py-2">
                <Logo />
                <div className="flex gap-2">
                    <Link to={"/login"} className="btn-outline">Sign in</Link>
                    <Link to={"/signup"} className="btn">Sign up</Link>
                </div>
            </nav> */}
            <div className="grid 2md:grid-cols-2 items-center h-full max-w-full">
                <div className="flex flex-col max-w-100 mx-auto 2md:max-w-130 p-4">
                    <div className="text-center mb-30 flex flex-col gap-10">
                        <h1 className="large-text">Share Your Moments</h1>
                        <h1 className="large-text text-primary">Inspire the World</h1>
                    </div>
                    <div>
                        <GoogleSignIn />
                        <Link to={"/signup"} className="btn flex justify-center items-center gap-3">
                            <EnvelopeSimple size={24} />
                            Continue with email
                        </Link>
                        <p className="mt-2 text-xs text-center">By clicking Continue, you agree to company name <a href="#" className="link">Privacy Policy</a>.</p>
                    </div>
                </div>
                <img src={img} className="hidden 2md:block min-w-0" />
            </div>
        </>
    );
}