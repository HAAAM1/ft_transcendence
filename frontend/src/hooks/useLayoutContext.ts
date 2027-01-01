import type { Dispatch, SetStateAction } from "react";
import { useOutletContext } from "react-router";

export type LayoutContext = {
  onOpenSideBar: Dispatch<SetStateAction<boolean>>;
  onlineById: Record<number, boolean | null>;
};

export function useLayoutContext()
{
  return useOutletContext<LayoutContext>();
}
