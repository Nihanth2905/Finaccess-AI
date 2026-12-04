import ServicePage from "./ServicePage";

export default function LoanApprovals() {
  return (
    <ServicePage title="Loan approvals" description="Review loan approval guidance and the information lenders commonly request.">
      <div className="rounded-2xl bg-emerald-50 p-5 text-slate-700">
        <h2 className="font-extrabold text-slate-950">Approval checklist</h2>
        <ul className="mt-3 list-disc space-y-2 pl-5">
          <li>Keep identity and address documents ready.</li>
          <li>Review the interest rate, fees, and repayment schedule.</li>
          <li>Confirm approval messages through the bank’s official channel.</li>
        </ul>
      </div>
    </ServicePage>
  );
}
