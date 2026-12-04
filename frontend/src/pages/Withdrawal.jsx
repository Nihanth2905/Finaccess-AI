import BankForms from "../components/BankForms";
import ServicePage from "./ServicePage";

export default function Withdrawal() {
  return (
    <ServicePage title="Withdrawal" description="Prepare a bank withdrawal form and review the information before printing.">
      <BankForms language="en" />
    </ServicePage>
  );
}
