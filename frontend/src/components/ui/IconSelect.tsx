import { CaretDownIcon, type Icon } from "@phosphor-icons/react";

interface IconSelectProps {
  icon: Icon;
  label: string;
  value: string;
  onChange: (value: string) => void;
  options: { value: string; label: string }[];
}

export default function IconSelect({ icon: LeadingIcon, label, value, onChange, options }: IconSelectProps)
{
  return (
    <div className="relative flex items-center">
      <LeadingIcon aria-hidden="true" size={20} className="pointer-events-none absolute inset-s-4 text-primary" />
      <select
        aria-label={label}
        className="h-11 cursor-pointer appearance-none rounded-full border border-rule-light bg-card-light ps-11 pe-10 text-sm font-semibold transition-colors hover:border-primary focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary dark:border-rule-dim dark:bg-card-dim dark:hover:border-primary"
        value={value}
        onChange={event => onChange(event.target.value)}
      >
        {options.map(option => (
          <option className="bg-light-bg dark:bg-dark-bg" key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </select>
      <CaretDownIcon aria-hidden="true" size={14} weight="bold" className="pointer-events-none absolute inset-e-4" />
    </div>
  );
}
