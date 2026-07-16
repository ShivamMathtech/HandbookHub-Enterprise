export type User = {
  id: string;
  email: string;
  full_name: string;
  role: "reader" | "admin";
};

export type Handbook = {
  id: string;
  slug: string;
  title: string;
  subtitle: string;
  description: string;
  author: string;
  category: string;
  tags: string[];
  cover_url: string | null;
  page_count: number;
  status: string;
  is_featured: boolean;
  has_file: boolean;
  average_rating: number;
  ratings_count: number;
  created_at: string;
};

export type InteractionState = {
  handbook_id: string;
  current_page: number;
  percent_complete: number;
  rating: number | null;
  is_favorite: boolean;
  is_bookmarked: boolean;
  note: string;
};

export type LibraryItem = {
  handbook: Handbook;
  current_page: number;
  percent_complete: number;
  rating: number | null;
  is_favorite: boolean;
  is_bookmarked: boolean;
  note: string;
};

export type LibraryDashboard = {
  items: LibraryItem[];
  continue_reading: LibraryItem[];
  favorites: LibraryItem[];
  rated: LibraryItem[];
  totals: Record<string, number>;
};
