import type { JobRole } from "../types/agent";

interface Props {
  role: JobRole;
}

const badgeColor = (value: string) => {
  switch (value) {
    case "High": return "bg-green-100 text-green-700";
    case "Medium": return "bg-yellow-100 text-yellow-700";
    default: return "bg-red-100 text-red-700";
  }
};

const RoleCard = ({ role }: Props) => (
  <article className="bg-white rounded-xl shadow-md p-6 hover:shadow-lg transition">
    <h3 className="text-xl font-semibold text-gray-900 mb-2">{role.role}</h3>
    <p className="text-sm text-gray-600 mb-4">{role.reason}</p>
    <div className="flex flex-wrap gap-2">
      <span className={`px-3 py-1 text-xs rounded-full ${badgeColor(role.demand)}`}>Demand: {role.demand}</span>
      <span className={`px-3 py-1 text-xs rounded-full ${badgeColor(role.difficulty)}`}>Difficulty: {role.difficulty}</span>
    </div>
  </article>
);

export default RoleCard;
