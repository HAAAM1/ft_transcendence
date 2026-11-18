import FormHeader from './FormHeader';
import FormSwitch from './FormSwitch';
import GoogleSignIn from './GoogleSignIn';
import SeparatorLine from './SeparatorLine';


function LogIn() {
    return (
        <div className="w-full flex flex-col items-center p-10">
            <FormHeader text={"Log in"} />
            <FormSwitch text={"Don't have an account?"} link="/signup" name="Sign up" />
            <GoogleSignIn />
            <SeparatorLine />
            <form className="flex flex-col w-full">
                <label for="email" className="label">Email</label>
                <input className="input" type="email" name="email" id="email" autoFocus />
                <label for="password" className="label">Password</label>
                <input className="input" type="password" name="password" id="password" />
                <button className="btn mt-2" type="submit">Log in</button>
            </form>
        </div>
    );
}

export default LogIn;