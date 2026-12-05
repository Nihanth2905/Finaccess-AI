import ServicePage from "./ServicePage";
import { getCopy } from "../services/copy";

export default function LoanApprovals() {
  return (
    <ServicePage titleKey="loanApprovalsPageTitle" descriptionKey="loanApprovalsPageDescription">
      {(language) => {
        const { approvalChecklistTitle, approvalChecklistItems } = getCopy(language);
        return (
      <div className="rounded-2xl bg-emerald-50 p-5 text-slate-700">
        <h2 className="font-extrabold text-slate-950">{approvalChecklistTitle}</h2>
        <ul className="mt-3 list-disc space-y-2 pl-5">
          {approvalChecklistItems.map((item) => <li key={item}>{item}</li>)}
        </ul>
      </div>
        );
      }}
    </ServicePage>
  );
}
