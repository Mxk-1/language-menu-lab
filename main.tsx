import { createRoot } from "react-dom/client";
import { CountryMenu } from "./countries/country-menu";

createRoot(document.getElementById("root")!).render(<CountryMenu first="zh" />);
