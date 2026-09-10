import Dashboard from "@/components/Dashboard";

// Demo 1: zero-touch autonomous fix (postal code normalization, GREEN tier).
export default function DemoAutonomousFixPage() {
  return <Dashboard initialScenarioId="postal-green" />;
}
