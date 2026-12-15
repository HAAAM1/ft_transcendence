import { useMutation } from "@tanstack/react-query";
import { createSessionRouteMutation } from "../client/@tanstack/react-query.gen";
import { SessionCreate, SessionsService } from "../client";



export function useLogin()
{
	return useMutation({
		mutationFn: (credentials: SessionCreate)=>{
			return SessionsService.createSessionRoute({body:credentials})
		}
	});
}

export function useLogout()
{
	return useMutation({
		mutationFn: ()=>{
			return SessionsService.deleteCurrentSession()
		}
	})
}
