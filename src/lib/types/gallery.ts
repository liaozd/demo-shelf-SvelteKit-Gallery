export type GalleryImage = {
  webp: string;
  jpg: string;
};

export type GalleryItem = {
  id: string;
  category: string;
  title: string;
  alt: string;
  order: number;
  width: number;
  height: number;
  version: string;
  thumbnail: GalleryImage;
  image: GalleryImage;
};

export type GalleryCategory = {
  id: string;
  name: string;
  count: number;
};

export type GalleryManifest = {
  version: number;
  generatedAt: string;
  categories: GalleryCategory[];
  items: GalleryItem[];
};
