import BankForms from "../components/BankForms";
import ServicePage from "./ServicePage";

export default function Deposit() {
  return (
    <ServicePage title="Deposit" description="Prepare a clear bank deposit form with guidance for each field.">
      <BankForms language="en" />
    </ServicePage>
  );
}
