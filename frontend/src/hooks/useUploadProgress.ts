import { useState } from "react";
import type { AxiosProgressEvent } from "axios";

export function useUploadProgress()
{
  const [progress, setProgress] = useState(0);

  function onUploadProgress({ loaded, total }: AxiosProgressEvent)
  {
    if (total)
    {
      setProgress(Math.floor(loaded * 100 / total));
    }
  }

  return { progress, onUploadProgress, resetProgress: () => setProgress(0) };
}
