export declare const VERSION: string;

export declare class DramaAPIError extends Error {
  /** HTTP status: 401 bad key, 404 unknown series, 429 quota used, 503 not playable, 0 network. */
  code: number;
  constructor(code: number, message: string);
}

/** 401/403: the key is missing, wrong, expired or not activated yet. */
export declare class AuthenticationError extends DramaAPIError {}
/** 404: unknown provider, series or episode. */
export declare class NotFoundError extends DramaAPIError {}
/** 429: the daily quota is used up, or too many requests in a short time. */
export declare class QuotaExceededError extends DramaAPIError {}
/** 503: the episode is locked or removed on the source platform. */
export declare class UnavailableError extends DramaAPIError {}

export interface Series {
  id: string;
  title: string;
  description?: string;
  thumbnail?: string;
  totalEpisodes: number;
  language: string;
  provider: string;
  genres?: string[];
  tags?: string[];
}

export interface SearchResponse {
  status: true;
  keyword: string;
  lang: string | null;
  page: number;
  hasMore: boolean;
  totalResults: number;
  results: Series[];
}

export interface HomeResponse {
  status: true;
  provider: string;
  page: number;
  hasMore: boolean;
  results: Series[];
}

export interface Episode {
  number: number;
  season: number;
  title: string;
  locked?: boolean;
}

export interface EpisodesResponse {
  status: true;
  provider: string;
  dramaId: string;
  totalEpisodes: number;
  page: number;
  hasMore: boolean;
  episodes: Episode[];
}

export interface Subtitle { language: string; label: string; url: string; }

export interface PlayResponse {
  status: true;
  provider: string;
  dramaId: string;
  episode: number;
  streamUrl: string;
  format: "HLS" | "MP4" | string;
  subtitles?: Subtitle[];
}

export interface ClientOptions {
  baseUrl?: string;
  /** Milliseconds, default 30000. */
  timeout?: number;
  fetch?: typeof fetch;
}

export declare class DramaAPI {
  constructor(apiKey?: string, options?: ClientOptions);
  status(): Promise<any>;
  providers(): Promise<any>;
  search(keyword: string, opts?: { provider?: string | string[]; lang?: string; page?: number; limit?: number }): Promise<SearchResponse>;
  home(provider: string, opts?: { lang?: string; page?: number; limit?: number }): Promise<HomeResponse>;
  detail(provider: string, seriesId: string): Promise<{ status: true; provider: string; drama: Series }>;
  episodes(provider: string, seriesId: string, opts?: { page?: number; limit?: number }): Promise<EpisodesResponse>;
  iterEpisodes(provider: string, seriesId: string, opts?: { limit?: number }): AsyncGenerator<Episode>;
  play(provider: string, seriesId: string, episode: number): Promise<PlayResponse>;
}

export default DramaAPI;
