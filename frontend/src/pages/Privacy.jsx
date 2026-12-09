export default function Privacy() {
  return <article className="card space-y-5 text-sm text-slate-600 max-w-3xl">
    <h1 className="text-2xl font-bold text-slate-800">Privacy &amp; data use</h1>
    <p>This is a public portfolio demo with no login. Visitors can view and change the shared watchlist and view saved analyses. There are no private accounts or personal portfolios; do not enter sensitive information.</p>
    <h2 className="font-semibold text-slate-800">Research and AI</h2>
    <p>Quotes, history and earnings are requested from Yahoo Finance through yfinance. When you choose Generate AI Analysis, a catalog of public company and market facts is sent through OpenRouter to a free model provider. The backend API key and the entire watchlist are not part of the AI prompt.</p>
    <p>AI requests require no-data-collection and zero-data-retention routing. Provider and safety-retention policies still apply; if a compatible free provider is unavailable, generation fails safely and saved research can remain visible. No independent news research or personalized investment advice is provided.</p>
    <h2 className="font-semibold text-slate-800">Storage and retention</h2>
    <p>The backend stores your watchlist, latest analyses, model/method provenance and temporary market snapshots. At most 100 latest-symbol analyses and 256 snapshots are retained. Analyses may remain until replaced or the owner deletes stored research. Provider-budget and IP rate-limit records expire by their window; expired rows are cleared during later budget checks. Hosting providers may retain operational logs under their own policies.</p>
    <p>The app does not require a sign-in cookie or password. A short in-memory watchlist cache is used; backend API credentials are never stored in browser storage. AI generation uses a shared free budget and can be temporarily unavailable when rate limits are reached.</p>
    <h2 className="font-semibold text-slate-800">Your controls</h2>
    <p>Remove individual symbols from the shared Watchlist. To erase all saved research and temporary market snapshots, the site maintainer can run the documented backend data-deletion command. Host backups must be managed separately.</p>
    <h2 className="font-semibold text-slate-800">Limits</h2>
    <p>Source data can be delayed, incomplete or wrong. Retrieval time and price time are different. All available supporting observations and concerns are shown; absence of a listed concern is not a low-risk rating. Check company filings and independent sources before making decisions.</p>
  </article>
}
