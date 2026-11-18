import Logo from './Logo';
import { Link } from 'react-router-dom';
import googleLogo from '../assets/google-logo.png'


function LogIn() {
    return (
        <div className="w-full flex flex-col items-center p-10">
            <header className="flex flex-col items-center mb-20">
                <Logo />
                <h1 className="h1 mt-10">Log in</h1>
            </header>
            <div className="mb-3">
                <p className="text-ink-gray dark:text-ink-slate">Don't have an account? <Link className="text-primary underline font-bold">Sign up</Link></p>
            </div>
            <form className="w-full mb-5 rounded-full">
                <div tabIndex={0} className="flex justify-center items-center btn bg-light-bg text-ink-black border border-ink-slate dark:border-0 \
                hover:brightness-97 focus:brightness-97 dark:hover:brightness-90 dark:focus:brightness-90 focus:outline-none">
                    <img src={googleLogo} className="size-6 me-2" alt="google-logo" />
                    <span>Continue with Google</span>
                </div>
            </form>
            <div className="flex w-full items-center text-ink-gray dark:text-ink-slate my-5">
                <hr class="w-1/2 h-px border-0 bg-ink-slate dark:bg-ink-gray" />
                <span className="px-2 text-xs">OR</span>
                <hr class="w-1/2 h-px border-0 bg-ink-slate dark:bg-ink-gray" />
            </div>
            <form className="flex flex-col w-full">
                <label for="email" className="label">Email</label>
                <input className="input" name="email" id="email" />
                <label for="password" className="label">Password</label>
                <input className="input" type="password" name="password" id="password" />
                <button className="btn">Log in</button>
            </form>
        </div>
    );
}

export default LogIn;