import CandidateCard from "./CandidateCard";

function ResultTable({ rankedResults }) {
  return (
    <div className="space-y-3">
      {rankedResults.map((candidate, index) => (
        <CandidateCard
          key={candidate.id}
          candidate={candidate}
          rank={index + 1}
        />
      ))}
    </div>
  );
}

export default ResultTable;