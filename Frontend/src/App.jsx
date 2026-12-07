import { Routes, Route } from "react-router-dom";
import Navbar from "./components/Navbar";
import Home from "./pages/Home";
import Results from "./pages/Results";
import Candidate from "./pages/Candidate";
import Candidates from "./pages/Candidates";

function App() {
  return (
    <>
      <Navbar />
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/results" element={<Results />} />
        <Route path="/candidate/:id" element={<Candidate />} />
        <Route path="/candidates" element={<Candidates />} />
      </Routes>
    </>
  );
}

export default App;
