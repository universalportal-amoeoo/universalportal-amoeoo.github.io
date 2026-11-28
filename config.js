/* Universal Portal site configuration. PUBLIC FILE: never put any secret, API key or token here. */
window.PORTAL_CONFIG = {
  mode: "DEMO",
  registerTo: "calamaro+register@mail.grokbot.com",
  newTenantTo: "calamaro@mail.grokbot.com",
  /* No payment provider is used. Tokens are granted by hand by the operator (demo only). */
  payments: "demo",
  /* Client-side gate: SHA-256 hex compared in assets/gate.js. The password is not stored here. This is not real security. */
  gate: { hash: "8e6793051e7284cfd2355268f54d8f77078491c23dc9ad80dc9b8622ccfb3cb8" },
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
