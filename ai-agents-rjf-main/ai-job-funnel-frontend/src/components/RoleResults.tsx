import { useAppSelector } from "../app/hooks";
import RoleCard from "./RoleCard";



const RoleResults = () => {
  const { data: roles, status } = useAppSelector(state => state.roles);
  console.log('roles, status', roles, status);
  // if (loading === true) return null;
  // if (loading === true) return <p className="mt-10 text-center text-gray-600">🔍 AI Agent is analyzing your profile...</p>;
  // if (status === "error") return <p className="mt-10 text-center text-red-600">Something went wrong. Please try again.</p>;
  // if (roles && roles.length === 0) return <p className="mt-10 text-center text-gray-500">No suitable roles found.</p>;

  return (
    <section className="mt-12">
      <h2 className="text-2xl font-bold text-gray-900 mb-6 text-center">🎯 Recommended Job Roles</h2>
      <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
        {roles && roles.map((role, index) => <RoleCard key={index} role={role} />)}
      </div>
    </section>
  );
};

export default RoleResults;
