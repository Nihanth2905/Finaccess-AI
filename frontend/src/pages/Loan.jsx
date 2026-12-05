import Guide from "../components/Guide";
import ServicePage from "./ServicePage";

export default function Loan() {
  return (
    <ServicePage titleKey="loanPageTitle" descriptionKey="loanPageDescription">
      {(language) => <Guide language={language} />}
    </ServicePage>
  );
}
