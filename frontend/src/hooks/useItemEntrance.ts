import { useReducedMotion } from "motion/react";

export default function useItemEntrance()
{
  const reduceMotion = useReducedMotion();

  return {
    initial: reduceMotion ? false : { opacity: 0, y: 6 },
    animate: { opacity: 1, y: 0 },
    transition: { duration: 0.2, ease: "easeOut" as const },
  };
}
