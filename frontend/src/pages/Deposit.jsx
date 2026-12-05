import BankForms from "../components/BankForms";
import ServicePage from "./ServicePage";

export default function Deposit() {
  return (
    <ServicePage titleKey="depositPageTitle" descriptionKey="depositPageDescription">
      {(language) => <BankForms language={language} />}
    </ServicePage>
  );
}
