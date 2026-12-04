import { BrowserRouter, Routes, Route } from "react-router-dom";

import Dashboard from "./pages/Dashboard";
import Deposit from "./pages/Deposit";
import Withdrawal from "./pages/Withdrawal";
import Loan from "./pages/Loan";
import LoanApprovals from "./pages/LoanApprovals";

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/deposit" element={<Deposit />} />
        <Route path="/withdrawal" element={<Withdrawal />} />
        <Route path="/loan" element={<Loan />} />
        <Route path="/loan-approvals" element={<LoanApprovals />} />
      </Routes>
    </BrowserRouter>
  );
}
