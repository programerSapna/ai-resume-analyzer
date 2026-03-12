import CandidateForm from "./components/CandidateForm";
import AnalyzeResults from "./components/AnalyzeResults";

function App() {
  return (
    <div className="min-h-screen w-full bg-gradient-to-br from-gray-100 to-gray-200">

      {/* Top Header */}
      <div className="w-full bg-black text-white text-center py-4 text-xl font-semibold shadow">
        AI Job Funnel
      </div>

      {/* Main Content */}
      <div className="flex items-center justify-center p-10">
        <div className="w-full max-w-3xl">
          <CandidateForm />
          <AnalyzeResults />
        </div>
      </div>

    </div>
  );
}

export default App;