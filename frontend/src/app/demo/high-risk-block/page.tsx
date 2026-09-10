import Dashboard from "@/components/Dashboard";

// Demo 2: high-risk block requiring dual-key maker-checker sign-off (UOM drift, RED tier).
export default function DemoHighRiskBlockPage() {
  return <Dashboard initialScenarioId="uom-red" />;
}
