import googleLogo from '../assets/google-logo.png'

function GoogleSignIn() {
    return (
        <form className="w-full mb-5 rounded-full">
            <div tabIndex={0} className="flex justify-center items-center btn bg-light-bg text-ink-black border border-ink-slate dark:border-0 \
                hover:brightness-97 focus:brightness-97 dark:hover:brightness-90 dark:focus:brightness-90 focus:outline-none">
                <img src={googleLogo} className="size-6 me-2" alt="google-logo" />
                <span>Continue with Google</span>
            </div>
        </form>
    );
}

export default GoogleSignIn;