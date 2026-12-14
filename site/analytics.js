/* Google Analytics 4 with Consent Mode v2 (Thai PDPA-friendly).
   Until the visitor accepts, GA only receives cookieless, anonymous pings.
   Loads the site's Google tag container (GTM-M227HSSJ → GA4 property G-MRKCKFHZRC);
   empty TAG_ID = analytics off. */
(() => {
  const TAG_ID = "GTM-M227HSSJ";
  window.track = () => {};
  if (!TAG_ID) return;

  window.dataLayer = window.dataLayer || [];
  function gtag() { dataLayer.push(arguments); }
  window.gtag = gtag;
  const saved = localStorage.getItem("consent");   // "granted" | "denied" | null
  gtag("consent", "default", {
    ad_storage: "denied", ad_user_data: "denied", ad_personalization: "denied",
    analytics_storage: saved === "granted" ? "granted" : "denied",
  });
  gtag("js", new Date());
  const s = document.createElement("script");
  s.async = true; s.src = "https://www.googletagmanager.com/gtm.js?id=" + TAG_ID;
  document.head.appendChild(s);

  // small helper for app events (mode switch, project opened, ...)
  window.track = (name, params) => { try { gtag("event", name, params || {}); } catch (e) {} };

  if (saved) return;
  const th = /^th\b/i.test(localStorage.getItem("lang") || navigator.language || "");
  const bar = document.createElement("div");
  bar.id = "consent";
  bar.innerHTML = th
    ? `เราใช้ Google Analytics เพื่อนับจำนวนผู้เข้าชม (ไม่มีโฆษณา) อนุญาตให้ใช้คุกกี้หรือไม่? <button data-c="granted">ยอมรับ</button><button data-c="denied">ไม่ยอมรับ</button>`
    : `We use Google Analytics to count visitors (no ads). Allow analytics cookies? <button data-c="granted">Accept</button><button data-c="denied">No thanks</button>`;
  bar.addEventListener("click", (e) => {
    const b = e.target.closest("button[data-c]"); if (!b) return;
    localStorage.setItem("consent", b.dataset.c);
    gtag("consent", "update", { analytics_storage: b.dataset.c });
    bar.remove();
  });
  const add = () => document.body.appendChild(bar);
  document.body ? add() : document.addEventListener("DOMContentLoaded", add);
})();
