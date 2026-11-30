import FormHeader from "./FormHeader";
import FormSwitch from "./FormSwitch";
import GoogleSignIn from "./GoogleSignIn";
import SeparatorLine from "./SeparatorLine";
import { useForm } from "react-hook-form"
import { zodResolver } from "@hookform/resolvers/zod"
import { z } from "zod"

const schema = z.object({
    name: z
        .string()
        .min(1, "Name is required")
        .max(50, "Max length is 50"),
    email: z
        .string()
        .min(1, "Email is required")
        .email("Invalid email"),
    password: z
        .string()
        .min(1, "Password is required")
        .min(8, "Min length is 8")

})


function SignUp() {
    const {
        register,
        handleSubmit,
        formState: { errors },
    } = useForm({
        resolver: zodResolver(schema),
    })

    const onSubmit = (data) => {
        console.log("Valid form data:", data)
    }

    return (
        <div className="w-full flex flex-col items-center p-10">
            <FormHeader text="Sign up" />
           
            <form className="flex flex-col w-full" onSubmit={handleSubmit(onSubmit)}>
                <label htmlFor="name" className="label">Name</label>
                <input className="input mb-0"  {...register("name")} type="text" id="name" autoFocus />
                <p className="form-err-msg">{errors.name?.message}</p>
                <label htmlFor="email" className="label">Email</label>
                <input className="input mb-0" {...register("email")} id="email" />
                <p className="form-err-msg">{errors.email?.message}</p>
                <label htmlFor="password" className="label">Password</label>
                <input className="input mb-0"  {...register("password")} type="password" id="password" />
                <p className="form-err-msg">{errors.password?.message}</p>
                <button className="btn mt-2" type="submit">Sign up</button>
            </form>
             <FormSwitch text={"Already have an account?"} link="/login" name="Log in" />
            <SeparatorLine />
            <GoogleSignIn />
        </div>
    );
}

export default SignUp;