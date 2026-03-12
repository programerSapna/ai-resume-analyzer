interface Props {
  label: string;
  value: string;
  placeholder?: string;
  onChange: (value: string) => void;
}

const Input = ({ label, value, onChange, placeholder }: Props) => (
  <div className="flex flex-col">
    <label className="mb-1 text-sm font-medium text-gray-700">{label}</label>
    <input
      className="border rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
      value={value}
      placeholder={placeholder}
      onChange={e => onChange(e.target.value)}
    />
  </div>
);

export default Input;
