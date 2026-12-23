interface UploadProgressProps {
    progress: number;
    label: string;
}

export default function UploadProgress({ progress, label }: UploadProgressProps)
{
  return (
    <div className="my-3 text-sm">
      <div className="mb-1 flex items-center justify-between gap-2">
        <span role="status">{label}</span>
        <bdi className="tabular-nums">{progress}%</bdi>
      </div>
      <div
        role="progressbar"
        aria-label={label}
        aria-valuenow={progress}
        className="h-1.5 overflow-hidden rounded-full bg-primary/15"
      >
        <div className="h-full rounded-full bg-primary" style={{ width: `${progress}%` }} />
      </div>
    </div>
  );
}
