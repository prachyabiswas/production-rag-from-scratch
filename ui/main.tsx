import { createRoot } from "react-dom/client";
import Assistant from "./Assistant";
import "./style.css";

createRoot(document.getElementById("root")!).render(<Assistant token={(window as any).API_TOKEN ?? ""} />);
