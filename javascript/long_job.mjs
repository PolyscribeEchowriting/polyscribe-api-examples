// Submit a rewrite without waiting, then poll until it is ready.
// Usage: node long_job.mjs "Your text here" [style]
import { submit, waitFor } from "./polyscribe.mjs";

const text = process.argv[2] ?? "Artificial intelligence has fundamentally transformed modern business operations.";
const style = process.argv[3] ?? "casual";

try {
  const job = await submit(text, style);
  console.error(`Submitted ${job.id} (status: ${job.status})`);
  const result = await waitFor(job.id);
  console.log(result.text);
} catch (err) {
  console.error(`Polyscribe error: ${err.message}`);
  process.exit(1);
}
