import logo from "./assets/echos.svg";
import {
  Links,
  Meta,
  Outlet,
  Scripts,
  ScrollRestoration,
} from "react-router";
import { StrictMode } from 'react'
import LanguageProvider from './providers/LanguageProvider';
import { IconContext } from "@phosphor-icons/react";
import { Toaster } from 'sonner';

export function Layout({
  children,
}: {
  children: React.ReactNode;
})
{
  return (
    <html lang="en">
      <head>
        <meta charSet="UTF-8" />
        <meta
          name="viewport"
          content="width=device-width, initial-scale=1.0"
        />
        <link rel="icon" type="image/svg+xml" href={logo} />
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
        <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:ital,wght@0,200..800;1,200..800&display=swap" rel="stylesheet" />
        <meta name="viewport" content="width=device-width, initial-scale=1.0" />
        <title>Echos</title>
        <Meta />
        <Links />
      </head>
      <body>
        {children}
        <ScrollRestoration />
        <Scripts />
      </body>
    </html>
  );
}

import { QueryClientProvider } from "@tanstack/react-query";
import { ReactQueryDevtools } from "@tanstack/react-query-devtools";
import { queryClient } from "./queryClient";

// TypeScript only:
declare global {
  interface Window {
    __TANSTACK_QUERY_CLIENT__:
      import('@tanstack/query-core')
        .QueryClient
  }
}
if (typeof window !== "undefined")
{
  window.__TANSTACK_QUERY_CLIENT__ = queryClient;
}
import { client } from "./client/client.gen";

client.setConfig({
  credentials: "include",
  throwOnError: true

})

import { LoadingSpinner } from "./components/ui/LoadingSpinner";

export function HydrateFallback()
{
  return <LoadingSpinner />;
}

export default function Root()
{
  return (
    <StrictMode>
      <IconContext.Provider value={{ "aria-hidden": true }}>
        <QueryClientProvider client={queryClient}>
          <LanguageProvider>
            <Outlet />
            <Toaster position="bottom-right" richColors />
          </LanguageProvider>
		  <ReactQueryDevtools initialIsOpen={false} />
        </QueryClientProvider>
      </IconContext.Provider>
    </StrictMode >
  );
}
