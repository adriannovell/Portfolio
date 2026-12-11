// Click-to-play YouTube embeds (keeps pages fast: no iframe until asked)
document.addEventListener("click", (e) => {
  const btn = e.target.closest(".yt-play");
  if (!btn) return;
  const fig = btn.closest(".yt");
  const id = fig.dataset.yt;
  const start = fig.dataset.start ? `&start=${parseInt(fig.dataset.start, 10)}` : "";
  const iframe = document.createElement("iframe");
  iframe.src = `https://www.youtube-nocookie.com/embed/${id}?autoplay=1&rel=0${start}`;
  iframe.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
  iframe.allowFullscreen = true;
  iframe.title = btn.getAttribute("aria-label") || "YouTube video";
  btn.replaceWith(iframe);
});

// Fade sections in as they scroll into view
const io = "IntersectionObserver" in window
  ? new IntersectionObserver((entries) => {
      entries.forEach((en) => { if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); } });
    }, { rootMargin: "0px 0px -8% 0px" })
  : null;
document.querySelectorAll(".card, .group-head, .section-head, .split > *, .strip li").forEach((el) => {
  if (!io) return;
  el.classList.add("reveal");
  io.observe(el);
});
