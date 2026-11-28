/* Universal Portal site configuration. PUBLIC FILE: never put any secret, API key or token here. */
window.PORTAL_CONFIG = {
  mode: "DEMO",
  registerTo: "calamaro+register@mail.grokbot.com",
  newTenantTo: "calamaro@mail.grokbot.com",
  /* No payment provider is used. Tokens are granted by hand by the operator (demo only). */
  payments: "demo",
  /* Giscus (comments). Fill after the portal repo exists, enable Discussions on it and run https://giscus.app for the ids. */
  giscus: { repo: "", repoId: "", category: "Announcements", categoryId: "" },
  /* GoatCounter site code, e.g. "universalportal-amoeoo" (needs a GoatCounter site to be created first). Empty = off. */
  goatcounter: ""
};
