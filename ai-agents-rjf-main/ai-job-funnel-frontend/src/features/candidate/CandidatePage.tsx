import CandidateForm from "../../components/CandidateForm";
import AnalyzeResults from "../../components/AnalyzeResults";

const CandidatePage = () => {
  return (
    <div className="max-w-3xl mx-auto mt-10">
      <CandidateForm />
      <AnalyzeResults />
    </div>
  );
};

export default CandidatePage;