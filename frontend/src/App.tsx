import { ChangeMethods } from "./components/ChangeMethods";
import { CostEstimator } from "./components/CostEstimator";
import { SizeComparison } from "./components/SizeComparison";
import { SourcesFooter } from "./components/SourcesFooter";
import { Section } from "./Section";

export default function App() {
  return (
    <main>
      <header className="hero">
        <h1>Databricks Apps compute sizes</h1>
        <p>Every value below comes from Databricks documentation and is stored in Lakebase.</p>
      </header>
      <Section title="Compare sizes"><SizeComparison /></Section>
      <Section title="Estimate DBUs"><CostEstimator /></Section>
      <Section title="How to change an app's size"><ChangeMethods /></Section>
      <footer><Section title="Sources"><SourcesFooter /></Section></footer>
    </main>
  );
}
