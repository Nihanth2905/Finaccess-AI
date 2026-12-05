import BankForms from "../components/BankForms";
import ServicePage from "./ServicePage";

export default function Withdrawal() {
  return (
    <ServicePage titleKey="withdrawalPageTitle" descriptionKey="withdrawalPageDescription">
      {(language) => <BankForms language={language} />}
    </ServicePage>
  );
}
