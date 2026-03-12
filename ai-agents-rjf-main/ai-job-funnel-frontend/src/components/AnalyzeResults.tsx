import { useAppSelector } from "../app/hooks";

const AnalyzeResults = () => {
  const { data, status, error } = useAppSelector(
    (state) => state.analyze
  );

  
  if (status === "loading") {
    return (
      <div className="mt-8 text-center text-gray-600">
        AI is analyzing your input...
      </div>
    );
  }

  if (status === "error") {
    return (
      <div className="mt-8 text-center text-red-600">
         {error || "Something went wrong"}
      </div>
    );
  }

  // 💤 Nothing Yet
  if (!data) return null;

 
  return (
    <div className="mt-8 bg-white rounded-xl shadow-lg p-6 border border-gray-200">
      <h2 className="text-xl font-bold mb-4">
        Analysis Result
      </h2>

      <p className="mb-2">
        <strong>Mode:</strong> {data.mode}
      </p>

      <p className="mb-4">
        <strong>Status:</strong> {data.status}
      </p>

      <div className="bg-gray-100 p-4 rounded-md whitespace-pre-wrap text-sm">
        {typeof data.result === "string"
          ? data.result
          : JSON.stringify(data.result, null, 2)}
      </div>
    </div>
  );
};

export default AnalyzeResults;