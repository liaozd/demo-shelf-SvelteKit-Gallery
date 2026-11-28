<script lang="ts">
  import Gallery from '#lib/components/Gallery.svelte';
  import manifest from '#lib/data/gallery.json';
  import type { GalleryManifest } from '#lib/types/gallery.js';

  const gallery = manifest as GalleryManifest;
  const featured = gallery.items[0];
</script>

<svelte:head>
  <title>Frame — Static Photo Gallery</title>
  <meta
    name="description"
    content="A polished static photo gallery built with SvelteKit, TypeScript, Python, and Nginx."
  />
</svelte:head>

<main>
  <header class="hero">
    <nav class="topbar" aria-label="Primary">
      <a class="brand" href="/" aria-label="Frame gallery home">
        <span class="brand-mark" aria-hidden="true"></span>
        <span>FRAME</span>
      </a>
      <a class="nav-link" href="#gallery">View collection</a>
    </nav>

    <div class="hero-grid">
      <div class="hero-copy">
        <p class="eyebrow"><span></span> A static photography experience</p>
        <h1>Moments,<br /><em>beautifully</em><br />organized.</h1>
        <p class="intro">
          A quiet place for landscapes, architecture, and the natural world. Built to load fast,
          browse effortlessly, and deploy anywhere.
        </p>
        <div class="hero-actions">
          <a class="primary-link" href="#gallery">
            Explore the collection
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">
              <path d="M5 12h14M13 6l6 6-6 6" />
            </svg>
          </a>
          <span class="hero-stat">{gallery.items.length} photos · {gallery.categories.length} collections</span>
        </div>
      </div>

      {#if featured}
        <figure class="featured">
          <picture>
            <source type="image/webp" srcset={featured.image.webp} />
            <img
              src={featured.image.jpg}
              alt={featured.alt}
              width={featured.width}
              height={featured.height}
              fetchpriority="high"
            />
          </picture>
          <span class="featured-index" aria-hidden="true">01</span>
          <figcaption>
            <span>Featured photograph</span>
            <strong>{featured.title}</strong>
          </figcaption>
        </figure>
      {/if}
    </div>

    <div class="hero-footer" aria-hidden="true">
      <span>Scroll to discover</span>
      <span class="line"></span>
      <span>SvelteKit · Python · Nginx</span>
    </div>
  </header>

  <Gallery {manifest} />

  <footer class="site-footer">
    <div>
      <a class="brand footer-brand" href="/" aria-label="Frame gallery home">
        <span class="brand-mark" aria-hidden="true"></span>
        <span>FRAME</span>
      </a>
      <p>A static gallery demo, ready for your own photographs.</p>
    </div>
    <p class="build-note">SvelteKit + TypeScript · Pillow · adapter-static · Docker</p>
  </footer>
</main>

<style>
  .hero {
    position: relative;
    overflow: hidden;
    padding: 0 max(28px, calc((100vw - 1240px) / 2));
    color: #f7f4eb;
    background:
      radial-gradient(circle at 82% 18%, rgba(126, 143, 111, 0.24), transparent 30%),
      radial-gradient(circle at 8% 100%, rgba(115, 76, 49, 0.22), transparent 34%),
      #171c17;
  }

  .hero::before {
    position: absolute;
    inset: 0;
    background-image: linear-gradient(rgba(255, 255, 255, 0.025) 1px, transparent 1px),
      linear-gradient(90deg, rgba(255, 255, 255, 0.025) 1px, transparent 1px);
    background-size: 72px 72px;
    content: "";
    pointer-events: none;
    mask-image: linear-gradient(to bottom, black, transparent 88%);
  }

  .topbar {
    position: relative;
    z-index: 1;
    display: flex;
    align-items: center;
    justify-content: space-between;
    height: 88px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.12);
  }

  .brand {
    display: inline-flex;
    align-items: center;
    gap: 11px;
    color: inherit;
    font-size: 0.82rem;
    font-weight: 800;
    letter-spacing: 0.2em;
    text-decoration: none;
  }

  .brand-mark {
    position: relative;
    width: 22px;
    height: 22px;
    border: 1px solid currentColor;
    border-radius: 50%;
  }

  .brand-mark::after {
    position: absolute;
    top: 5px;
    left: 5px;
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: #c69264;
    content: "";
  }

  .nav-link {
    padding: 10px 0;
    border-bottom: 1px solid rgba(255, 255, 255, 0.45);
    color: #e9e7dc;
    font-size: 0.78rem;
    font-weight: 650;
    letter-spacing: 0.04em;
    text-decoration: none;
    transition: border-color 180ms ease;
  }

  .nav-link:hover {
    border-color: #c69264;
  }

  .hero-grid {
    position: relative;
    z-index: 1;
    display: grid;
    min-height: 650px;
    align-items: center;
    grid-template-columns: minmax(0, 1.05fr) minmax(360px, 0.95fr);
    gap: clamp(48px, 7vw, 104px);
    padding: 64px 0 54px;
  }

  .eyebrow {
    display: flex;
    align-items: center;
    gap: 11px;
    margin: 0 0 26px;
    color: #b8c0b0;
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.17em;
    text-transform: uppercase;
  }

  .eyebrow span {
    width: 26px;
    height: 1px;
    background: #c69264;
  }

  h1 {
    margin: 0;
    font-family: Georgia, "Times New Roman", serif;
    font-size: clamp(4rem, 7.2vw, 7.2rem);
    font-weight: 400;
    letter-spacing: -0.065em;
    line-height: 0.86;
  }

  h1 em {
    color: #c99a70;
    font-weight: 400;
  }

  .intro {
    max-width: 510px;
    margin: 30px 0 0;
    color: #b9c0b3;
    font-size: clamp(0.96rem, 1.3vw, 1.08rem);
    line-height: 1.8;
  }

  .hero-actions {
    display: flex;
    align-items: center;
    gap: 24px;
    margin-top: 36px;
  }

  .primary-link {
    display: inline-flex;
    min-height: 52px;
    align-items: center;
    gap: 14px;
    padding: 0 22px;
    border-radius: 999px;
    color: #1b211a;
    background: #f1eee4;
    font-size: 0.82rem;
    font-weight: 750;
    text-decoration: none;
    transition:
      transform 180ms ease,
      background 180ms ease;
  }

  .primary-link:hover {
    transform: translateY(-2px);
    background: #fffaf0;
  }

  .primary-link svg {
    width: 18px;
    height: 18px;
  }

  .hero-stat {
    color: #949e8f;
    font-size: 0.74rem;
    white-space: nowrap;
  }

  .featured {
    position: relative;
    aspect-ratio: 0.82;
    margin: 0;
    overflow: hidden;
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 180px 180px 24px 24px;
    background: #2a3328;
    box-shadow: 0 35px 90px rgba(0, 0, 0, 0.32);
  }

  .featured::after {
    position: absolute;
    inset: 0;
    background: linear-gradient(180deg, transparent 50%, rgba(7, 12, 8, 0.8) 100%);
    content: "";
  }

  .featured picture,
  .featured img {
    width: 100%;
    height: 100%;
  }

  .featured img {
    object-fit: cover;
  }

  .featured figcaption {
    position: absolute;
    right: 30px;
    bottom: 28px;
    left: 30px;
    z-index: 1;
    display: flex;
    flex-direction: column;
    gap: 7px;
  }

  .featured figcaption span {
    color: rgba(255, 255, 255, 0.66);
    font-size: 0.64rem;
    font-weight: 700;
    letter-spacing: 0.16em;
    text-transform: uppercase;
  }

  .featured figcaption strong {
    font-family: Georgia, "Times New Roman", serif;
    font-size: 2rem;
    font-weight: 400;
  }

  .featured-index {
    position: absolute;
    top: 42px;
    right: 34px;
    z-index: 1;
    color: rgba(255, 255, 255, 0.74);
    font-family: Georgia, "Times New Roman", serif;
    font-size: 1.1rem;
    font-style: italic;
  }

  .hero-footer {
    position: relative;
    z-index: 1;
    display: flex;
    align-items: center;
    gap: 18px;
    padding: 22px 0 26px;
    border-top: 1px solid rgba(255, 255, 255, 0.12);
    color: #8f9989;
    font-size: 0.64rem;
    font-weight: 650;
    letter-spacing: 0.14em;
    text-transform: uppercase;
  }

  .hero-footer .line {
    width: 46px;
    height: 1px;
    background: #65705f;
  }

  .site-footer {
    display: flex;
    width: min(1240px, 100%);
    align-items: end;
    justify-content: space-between;
    gap: 32px;
    margin: 0 auto;
    padding: 42px 28px 52px;
    border-top: 1px solid #d9ddd2;
    color: #687060;
  }

  .footer-brand {
    color: #20261d;
  }

  .site-footer p {
    margin: 12px 0 0;
    font-size: 0.78rem;
    line-height: 1.6;
  }

  .site-footer .build-note {
    margin: 0;
    color: #8a9182;
    font-size: 0.68rem;
    letter-spacing: 0.04em;
    text-align: right;
  }

  @media (max-width: 1000px) {
    .hero-grid {
      min-height: 0;
      grid-template-columns: 1fr 0.82fr;
      gap: 42px;
    }

    h1 {
      font-size: clamp(3.8rem, 8vw, 5.7rem);
    }

    .hero-actions {
      align-items: start;
      flex-direction: column;
      gap: 16px;
    }

    .featured {
      aspect-ratio: 0.76;
    }
  }

  @media (max-width: 760px) {
    .hero {
      padding: 0 20px;
    }

    .topbar {
      height: 74px;
    }

    .hero-grid {
      grid-template-columns: 1fr;
      gap: 46px;
      padding: 54px 0 38px;
    }

    h1 {
      font-size: clamp(3.9rem, 16vw, 6.2rem);
    }

    .intro {
      max-width: 560px;
    }

    .hero-actions {
      align-items: center;
      flex-direction: row;
      flex-wrap: wrap;
    }

    .featured {
      width: min(440px, 88%);
      aspect-ratio: 0.9;
      margin: 0 auto;
      border-radius: 160px 160px 22px 22px;
    }

    .hero-footer {
      justify-content: space-between;
      gap: 10px;
      font-size: 0.56rem;
      letter-spacing: 0.1em;
    }

    .hero-footer .line {
      display: none;
    }

    .site-footer {
      align-items: start;
      flex-direction: column;
      padding: 36px 20px 44px;
    }

    .site-footer .build-note {
      text-align: left;
    }
  }

  @media (max-width: 430px) {
    .nav-link {
      font-size: 0.7rem;
    }

    .hero-actions {
      align-items: start;
      flex-direction: column;
    }

    .featured {
      width: 94%;
    }

    .hero-footer span:last-child {
      display: none;
    }
  }

  @media (prefers-reduced-motion: reduce) {
    .primary-link {
      transition: none;
    }
  }
</style>
