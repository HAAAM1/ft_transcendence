import { CircleNotchIcon } from "@phosphor-icons/react";

export function LoadingSpinner() {
    return (
        <div role="status" aria-label="Loading" className="sticky top-0 grid h-dvh place-items-center bg-light-bg text-ink-black dark:bg-dark-bg dark:text-ink-white">
            <CircleNotchIcon aria-hidden="true" size={40} className="animate-spin text-primary" />
        </div>
    );
}
