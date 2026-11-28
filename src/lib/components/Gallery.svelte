<script lang="ts">
  import type { GalleryItem, GalleryManifest } from '#lib/types/gallery.js';

  let { manifest }: { manifest: GalleryManifest } = $props();

  let selectedCategory = $state('all');
  let lightboxIndex = $state<number | null>(null);

  let visibleItems = $derived(
    selectedCategory === 'all'
      ? manifest.items
      : manifest.items.filter((item) => item.category === selectedCategory)
  );
  let activeItem = $derived<GalleryItem | null>(
    lightboxIndex === null ? null : (visibleItems[lightboxIndex] ?? null)
  );

  function categoryName(categoryId: string) {
    return manifest.categories.find((category) => category.id === categoryId)?.name ?? categoryId;
  }

  function selectCategory(categoryId: string) {
    selectedCategory = categoryId;
    lightboxIndex = null;
  }

  function openLightbox(index: number) {
    lightboxIndex = index;
    const element = document.querySelector<HTMLDialogElement>('.lightbox');
    if (element && !element.open) {
      element.showModal();
    }
  }

  function closeLightbox() {
    document.querySelector<HTMLDialogElement>('.lightbox')?.close();
  }

  function move(direction: -1 | 1) {
    if (!visibleItems.length) return;
    lightboxIndex = ((lightboxIndex ?? 0) + direction + visibleItems.length) % visibleItems.length;
  }

  function handleKeydown(event: KeyboardEvent) {
    if (event.key === 'ArrowLeft') {
      event.preventDefault();
      move(-1);
    }
    if (event.key === 'ArrowRight') {
      event.preventDefault();
      move(1);
    }
  }

  $effect(() => {
    if (lightboxIndex === null) return;
    document.body.style.overflow = 'hidden';
    return () => {
      document.body.style.overflow = '';
    };
  });
</script>

<section class="gallery-section" id="gallery" aria-labelledby="gallery-title">
  <div class="section-heading">
    <div>
      <p class="kicker">Explore the archive</p>
      <h2 id="gallery-title">The collection</h2>
    </div>
    <p class="result-count" aria-live="polite">
      {visibleItems.length} {visibleItems.length === 1 ? 'photograph' : 'photographs'}
    </p>
  </div>

  <div class="filters" role="group" aria-label="Filter photos by category">
    <button
      type="button"
      class="filter"
      class:active={selectedCategory === 'all'}
      aria-pressed={selectedCategory === 'all'}
      onclick={() => selectCategory('all')}
    >
      <span>All</span>
      <span class="count">{manifest.items.length}</span>
    </button>
    {#each manifest.categories as category}
      <button
        type="button"
        class="filter"
        class:active={selectedCategory === category.id}
        aria-pressed={selectedCategory === category.id}
        onclick={() => selectCategory(category.id)}
      >
        <span>{category.name}</span>
        <span class="count">{category.count}</span>
      </button>
    {/each}
  </div>

  {#if visibleItems.length}
    <div class="grid">
      {#each visibleItems as item, index}
        <article class="card" style={`--delay: ${Math.min(index, 8) * 45}ms`}>
          <button type="button" class="card-button" onclick={() => openLightbox(index)} aria-label={`View ${item.title}`}>
            <span class="photo-frame">
              <picture>
                <source
                  type="image/webp"
                  srcset={`${item.thumbnail.webp} 480w, ${item.image.webp} 1600w`}
                  sizes="(max-width: 640px) 100vw, (max-width: 960px) 50vw, 33vw"
                />
                <img
                  src={item.thumbnail.jpg}
                  srcset={`${item.thumbnail.jpg} 480w, ${item.image.jpg} 1600w`}
                  sizes="(max-width: 640px) 100vw, (max-width: 960px) 50vw, 33vw"
                  alt={item.alt}
                  width="480"
                  height="480"
                  loading="lazy"
                  decoding="async"
                />
              </picture>
              <span class="shade" aria-hidden="true"></span>
              <span class="card-caption">
                <span class="category">{categoryName(item.category)}</span>
                <span class="title">{item.title}</span>
              </span>
              <span class="view-icon" aria-hidden="true">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7">
                  <path d="M15 3h6v6M9 21H3v-6M21 3l-7 7M3 21l7-7" />
                </svg>
              </span>
            </span>
          </button>
        </article>
      {/each}
    </div>
  {:else}
    <div class="empty-state" role="status">
      <span class="empty-mark" aria-hidden="true">+</span>
      <h3>No photographs yet</h3>
      <p>Add images under a category folder and run the gallery generator.</p>
    </div>
  {/if}
</section>

<dialog
  class="lightbox"
  aria-label="Photo viewer"
  onclose={() => (lightboxIndex = null)}
  onclick={(event) => {
    if (event.target === event.currentTarget) closeLightbox();
  }}
  onkeydown={handleKeydown}
>
  {#if activeItem}
    <div class="lightbox-shell">
      <button type="button" class="icon-button close" onclick={closeLightbox} aria-label="Close photo viewer">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
          <path d="m6 6 12 12M18 6 6 18" />
        </svg>
      </button>

      {#if visibleItems.length > 1}
        <button type="button" class="icon-button previous" onclick={() => move(-1)} aria-label="Previous photograph">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
            <path d="m15 18-6-6 6-6" />
          </svg>
        </button>
      {/if}

      <figure class="lightbox-figure">
        <picture>
          <source type="image/webp" srcset={activeItem.image.webp} />
          <img
            src={activeItem.image.jpg}
            alt={activeItem.alt}
            width={activeItem.width}
            height={activeItem.height}
          />
        </picture>
        <figcaption>
          <span>{categoryName(activeItem.category)}</span>
          <strong>{activeItem.title}</strong>
        </figcaption>
      </figure>

      {#if visibleItems.length > 1}
        <button type="button" class="icon-button next" onclick={() => move(1)} aria-label="Next photograph">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
            <path d="m9 18 6-6-6-6" />
          </svg>
        </button>
      {/if}

      <span class="lightbox-counter">{String((lightboxIndex ?? 0) + 1).padStart(2, '0')} / {String(visibleItems.length).padStart(2, '0')}</span>
    </div>
  {/if}
</dialog>

<style>
  .gallery-section {
    width: min(1240px, 100%);
    margin: 0 auto;
    padding: 72px 28px 104px;
  }

  .section-heading {
    display: flex;
    align-items: end;
    justify-content: space-between;
    gap: 24px;
    margin-bottom: 28px;
  }

  .kicker {
    margin: 0 0 10px;
    color: #8a5a3b;
    font-size: 0.72rem;
    font-weight: 750;
    letter-spacing: 0.18em;
    text-transform: uppercase;
  }

  h2 {
    margin: 0;
    color: #171915;
    font-family: Georgia, "Times New Roman", serif;
    font-size: clamp(2.3rem, 5vw, 4.4rem);
    font-weight: 400;
    letter-spacing: -0.045em;
    line-height: 0.95;
  }

  .result-count {
    margin: 0 0 4px;
    color: #73766d;
    font-size: 0.86rem;
    white-space: nowrap;
  }

  .filters {
    display: flex;
    gap: 9px;
    margin-bottom: 34px;
    padding-bottom: 4px;
    overflow-x: auto;
    scrollbar-width: none;
  }

  .filters::-webkit-scrollbar {
    display: none;
  }

  .filter {
    display: inline-flex;
    flex: 0 0 auto;
    align-items: center;
    gap: 10px;
    min-height: 42px;
    padding: 0 16px;
    border: 1px solid #dcded6;
    border-radius: 999px;
    color: #4d5148;
    background: rgba(255, 255, 255, 0.62);
    font: inherit;
    font-size: 0.84rem;
    font-weight: 650;
    cursor: pointer;
    transition:
      color 180ms ease,
      background 180ms ease,
      border-color 180ms ease,
      transform 180ms ease;
  }

  .filter:hover {
    transform: translateY(-1px);
    border-color: #aeb2a6;
  }

  .filter.active {
    border-color: #1d241c;
    color: #fff;
    background: #1d241c;
  }

  .filter:focus-visible,
  .card-button:focus-visible,
  .icon-button:focus-visible {
    outline: 3px solid #b7794d;
    outline-offset: 4px;
  }

  .count {
    display: inline-grid;
    min-width: 22px;
    height: 22px;
    place-items: center;
    padding: 0 6px;
    border-radius: 999px;
    color: #777c70;
    background: #eceee7;
    font-size: 0.7rem;
    font-variant-numeric: tabular-nums;
  }

  .filter.active .count {
    color: #1d241c;
    background: #f3f0e7;
  }

  .grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 20px;
  }

  .card {
    min-width: 0;
    animation: rise-in 520ms both;
    animation-delay: var(--delay);
  }

  .card-button {
    display: block;
    width: 100%;
    padding: 0;
    border: 0;
    border-radius: 20px;
    background: transparent;
    font: inherit;
    text-align: left;
    cursor: zoom-in;
  }

  .photo-frame {
    position: relative;
    display: block;
    aspect-ratio: 1;
    overflow: hidden;
    border-radius: 20px;
    background: #dfe2da;
    box-shadow: 0 14px 40px rgba(35, 40, 31, 0.08);
    isolation: isolate;
  }

  picture {
    display: block;
    width: 100%;
    height: 100%;
  }

  img {
    display: block;
    width: 100%;
    height: 100%;
    object-fit: cover;
    transition: transform 650ms cubic-bezier(0.2, 0.75, 0.25, 1);
  }

  .shade {
    position: absolute;
    inset: 0;
    z-index: 1;
    background: linear-gradient(180deg, transparent 42%, rgba(10, 14, 10, 0.76) 100%);
    opacity: 0.78;
    transition: opacity 250ms ease;
  }

  .card-caption {
    position: absolute;
    right: 22px;
    bottom: 20px;
    left: 22px;
    z-index: 2;
    display: flex;
    flex-direction: column;
    gap: 5px;
    color: #fff;
    transform: translateY(5px);
    transition: transform 250ms ease;
  }

  .category {
    color: rgba(255, 255, 255, 0.7);
    font-size: 0.66rem;
    font-weight: 700;
    letter-spacing: 0.15em;
    text-transform: uppercase;
  }

  .title {
    overflow: hidden;
    font-family: Georgia, "Times New Roman", serif;
    font-size: clamp(1.25rem, 2.2vw, 1.75rem);
    line-height: 1.1;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .view-icon {
    position: absolute;
    top: 18px;
    right: 18px;
    z-index: 2;
    display: grid;
    width: 38px;
    height: 38px;
    place-items: center;
    border: 1px solid rgba(255, 255, 255, 0.42);
    border-radius: 50%;
    color: #fff;
    background: rgba(15, 20, 15, 0.16);
    opacity: 0;
    transform: scale(0.85);
    backdrop-filter: blur(8px);
    transition:
      opacity 220ms ease,
      transform 220ms ease;
  }

  .view-icon svg {
    width: 17px;
    height: 17px;
  }

  .card-button:hover img,
  .card-button:focus-visible img {
    transform: scale(1.045);
  }

  .card-button:hover .card-caption,
  .card-button:focus-visible .card-caption,
  .card-button:hover .view-icon,
  .card-button:focus-visible .view-icon {
    transform: translateY(0) scale(1);
    opacity: 1;
  }

  .empty-state {
    display: grid;
    min-height: 320px;
    place-items: center;
    align-content: center;
    padding: 40px;
    border: 1px dashed #cfd3c7;
    border-radius: 22px;
    color: #6f7568;
    background: rgba(255, 255, 255, 0.5);
    text-align: center;
  }

  .empty-mark {
    display: grid;
    width: 52px;
    height: 52px;
    place-items: center;
    margin-bottom: 16px;
    border-radius: 50%;
    color: #fff;
    background: #283025;
    font-size: 1.8rem;
    font-weight: 300;
  }

  .empty-state h3 {
    margin: 0 0 8px;
    color: #20251e;
    font-family: Georgia, "Times New Roman", serif;
    font-size: 1.8rem;
    font-weight: 400;
  }

  .empty-state p {
    max-width: 420px;
    margin: 0;
    font-size: 0.9rem;
    line-height: 1.6;
  }

  .lightbox {
    width: min(1220px, 96vw);
    height: min(900px, 92vh);
    max-width: none;
    max-height: none;
    padding: 0;
    overflow: hidden;
    border: 0;
    border-radius: 22px;
    color: #fff;
    background: #0c100d;
    box-shadow: 0 30px 100px rgba(0, 0, 0, 0.55);
  }

  .lightbox::backdrop {
    background: rgba(5, 8, 6, 0.82);
    backdrop-filter: blur(12px);
  }

  .lightbox-shell {
    position: relative;
    display: grid;
    width: 100%;
    height: 100%;
    place-items: center;
    padding: 54px 86px 74px;
    background:
      radial-gradient(circle at 50% 35%, rgba(72, 83, 70, 0.2), transparent 55%),
      #0c100d;
  }

  .lightbox-figure {
    display: grid;
    width: 100%;
    height: 100%;
    min-width: 0;
    min-height: 0;
    margin: 0;
    place-items: center;
    grid-template-rows: minmax(0, 1fr) auto;
    gap: 16px;
  }

  .lightbox-figure picture {
    display: grid;
    width: 100%;
    height: 100%;
    min-height: 0;
    place-items: center;
  }

  .lightbox-figure img {
    width: auto;
    height: auto;
    max-width: 100%;
    max-height: 100%;
    object-fit: contain;
    border-radius: 8px;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.35);
  }

  .lightbox-figure figcaption {
    display: flex;
    align-items: baseline;
    gap: 14px;
    max-width: 100%;
  }

  .lightbox-figure figcaption span {
    flex: 0 0 auto;
    color: #aeb7aa;
    font-size: 0.66rem;
    font-weight: 700;
    letter-spacing: 0.14em;
    text-transform: uppercase;
  }

  .lightbox-figure figcaption strong {
    overflow: hidden;
    font-family: Georgia, "Times New Roman", serif;
    font-size: 1.35rem;
    font-weight: 400;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .icon-button {
    position: absolute;
    z-index: 2;
    display: grid;
    width: 44px;
    height: 44px;
    place-items: center;
    border: 1px solid rgba(255, 255, 255, 0.2);
    border-radius: 50%;
    color: #fff;
    background: rgba(255, 255, 255, 0.06);
    cursor: pointer;
    transition:
      background 180ms ease,
      border-color 180ms ease;
  }

  .icon-button:hover {
    border-color: rgba(255, 255, 255, 0.45);
    background: rgba(255, 255, 255, 0.13);
  }

  .icon-button svg {
    width: 21px;
    height: 21px;
  }

  .close {
    top: 18px;
    right: 18px;
  }

  .previous {
    top: 50%;
    left: 20px;
    transform: translateY(-50%);
  }

  .next {
    top: 50%;
    right: 20px;
    transform: translateY(-50%);
  }

  .lightbox-counter {
    position: absolute;
    right: 24px;
    bottom: 20px;
    color: #9da79a;
    font-size: 0.72rem;
    font-variant-numeric: tabular-nums;
    letter-spacing: 0.12em;
  }

  @keyframes rise-in {
    from {
      opacity: 0;
      transform: translateY(16px);
    }
    to {
      opacity: 1;
      transform: translateY(0);
    }
  }

  @media (max-width: 960px) {
    .grid {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }
  }

  @media (max-width: 640px) {
    .gallery-section {
      padding: 48px 18px 72px;
    }

    .section-heading {
      align-items: start;
      flex-direction: column;
      gap: 12px;
    }

    .result-count {
      margin: 0;
    }

    .filters {
      margin-right: -18px;
      padding-right: 18px;
    }

    .grid {
      grid-template-columns: 1fr;
      gap: 16px;
    }

    .photo-frame,
    .card-button {
      border-radius: 17px;
    }

    .view-icon {
      opacity: 1;
      transform: none;
    }

    .lightbox {
      width: 100vw;
      height: 100dvh;
      border-radius: 0;
    }

    .lightbox-shell {
      padding: 62px 16px 78px;
    }

    .previous {
      left: 12px;
    }

    .next {
      right: 12px;
    }

    .lightbox-figure figcaption {
      align-items: start;
      flex-direction: column;
      gap: 5px;
    }
  }

  @media (prefers-reduced-motion: reduce) {
    .card {
      animation: none;
    }

    img,
    .card-caption,
    .view-icon,
    .filter {
      transition: none;
    }
  }
</style>
