// Rewrite one piece of text.  Usage: node rewrite.mjs "Your text here" [style]
import { rewrite } from "./polyscribe.mjs";

const text = process.argv[2] ?? "Artificial intelligence has fundamentally transformed modern business operations.";
const style = process.argv[3] ?? "casual";

try {
  const result = await rewrite(text, style);
  console.log(result.text);
  console.error(`\nCredits used: ${result.credits_used}, remaining: ${result.credits_remaining}`);
} catch (err) {
  console.error(`Polyscribe error: ${err.message}`);
  process.exit(1);
}
