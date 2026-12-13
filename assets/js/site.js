/* PaNIC Study Room — site switch. Loaded first, without defer, by index.html and maintenance.html.

   maintenance: true  → every visit goes to /maintenance.html
   maintenance: false → the study room is open; /maintenance.html sends visitors back to it
   reopen: text shown as the reopening date on the maintenance page, e.g. "20/12/2026" (null = not announced)

   This file is served with no-cache (vercel.json), so a change takes effect on the next visit after deploy. */
window.PANIC_SITE = {
  maintenance: true,
  reopen: null
};

(() => {
  const onPage = /^\/maintenance(\.html)?\/?$/.test(location.pathname);
  if (window.PANIC_SITE.maintenance && !onPage) location.replace('/maintenance.html');
  else if (!window.PANIC_SITE.maintenance && onPage) location.replace('/');
})();
