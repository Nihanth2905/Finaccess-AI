import Guide from "../components/Guide";
import ServicePage from "./ServicePage";

export default function Loan() {
  return (
    <ServicePage title="Loan application" description="Get plain-language help with common loan questions and documents.">
      <Guide language="en" />
    </ServicePage>
  );
}
