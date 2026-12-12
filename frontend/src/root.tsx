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

export function Layout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <head>
        <meta charSet="UTF-8" />
        <meta
          name="viewport"
          content="width=device-width, initial-scale=1.0"
        />
        <link rel="icon" type="image/png" href="/favicon.png" />
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
        <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:ital,wght@0,200..800;1,200..800&display=swap" rel="stylesheet" />
        <meta name="viewport" content="width=device-width, initial-scale=1.0" />
        <title>My App</title>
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

export default function Root() {
  return (
    <StrictMode>
      <IconContext.Provider value={{ "aria-hidden": true }}>
        <LanguageProvider>
          <div className={`flex justify-center min-h-screen bg-light-bg text-ink-black dark:bg-dark-bg dark:text-ink-white break-all font-sans`} >
            <Outlet />
          </div>
        </LanguageProvider>
      </IconContext.Provider>
    </StrictMode >
  );
}
