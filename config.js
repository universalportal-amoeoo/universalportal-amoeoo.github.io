/* Universal Portal site configuration. PUBLIC FILE: never put any secret, API key or token here. */
window.PORTAL_CONFIG = {
  mode: "DEMO",
  registerTo: "calamaro+register@mail.grokbot.com",
  newTenantTo: "calamaro@mail.grokbot.com",
  /* No payment provider is used. Tokens are granted by hand by the operator (demo only). */
  payments: "demo",
  /* Client-side gate: SHA-256 hex compared in assets/gate.js. The password is not stored here. This is not real security. */
  gate: { hash: "426a4fb059b10945a42555154a184b735c9351e092f2c1f5b08785c17207e073" },
  /* Giscus comments: Discussions on this repo, Announcements category, mapped by pathname. */
  giscus: {
    repo: "universalportal-amoeoo/universalportal-amoeoo.github.io",
    repoId: "R_kgDOV_IvFw",
    category: "Announcements",
    categoryId: "DIC_kwDOV_IvF84DMKnP"
  },
  /* GoatCounter site code. Empty = off (visitor counts stay "not collected"). */
  goatcounter: ""
};
