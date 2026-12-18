export type Platform = "ig" | "yt" | "wa";

export type PostStatus =
  | "planned" | "making" | "working" | "ready" | "changes"
  | "input" | "approved" | "posted" | "paused" | "archived" | "missed";

export type IdeaStatus =
  | "waiting" | "idea" | "making" | "planned" | "made" | "future" | "dropped";

export type PostFormat = "Reel" | "Carousel" | "Story" | "Meme" | "AI Reel";

export interface Media {
  src?: string;
  type?: "video" | "image";
  poster?: string;
  slides?: string[];
  download?: string[];
}

export interface Cover {
  src?: string;
  status?: string;
  version?: number;
}

export interface Post {
  id: string;
  title: string;
  format?: PostFormat;
  date?: string;
  time?: string;
  status?: PostStatus;
  version?: number;
  caption?: string;
  media?: Media;
  cover?: Cover;
  hooks?: string[];
  picked?: number;
  needsInput?: string;
  threadPending?: boolean;
  thread?: ThreadMsg[];
  history?: HistoryEntry[];
  business?: string;
  accounts?: string[];
  adsOnly?: boolean;
  driveUrl?: string;
  postedUrl?: string;
  link?: string;
  archivedFrom?: string;
  youtube?: YouTubeData;
  whatsapp?: WhatsAppData;
  messages?: { text: string }[];
}

export interface YouTubeData {
  title?: string;
  description?: string;
  tags?: string[] | string;
  pinned?: string;
  plan?: string;
  time?: string;
  status?: string;
  url?: string;
  state?: string;
}

export interface WhatsAppData {
  text?: string;
  status?: string;
  state?: string;
  date?: string;
}

export interface ThreadMsg {
  who: string;
  name: string;
  text: string;
  when: string;
  attachments?: { id: string; url: string; name: string; type: string }[];
}

export interface HistoryEntry {
  what: string;
  when: string;
  by: string;
}

export interface Task {
  id: string;
  title: string;
  owner?: string;
  done?: boolean;
  doneAt?: string;
  order?: number;
  createdAt?: string;
  business?: string;
}

export interface Idea {
  id: string;
  title: string;
  line?: string;
  type?: string;
  emoji?: string;
  status?: IdeaStatus;
  source?: string;
  added?: string;
  created?: string;
  order?: number;
  business?: string;
  plannedFor?: string;
  refUrl?: string;
  thread?: ThreadMsg[];
  threadPending?: boolean;
}

export interface Agent {
  id: string;
  name?: string;
  schedule?: string;
  lastRun?: string;
  lastNote?: string;
  enabled?: boolean;
}

export interface AiReel {
  id: string;
  title: string;
  status?: string;
  version?: number;
  clips?: { src: string; poster?: string }[];
  thread?: ThreadMsg[];
  threadPending?: boolean;
  business?: string;
}

export interface Report {
  id: string;
  date?: string;
  title?: string;
  actions?: { id: string; label: string }[];
  screens?: { id: string; name: string }[];
  business?: string;
}

export interface Business {
  id: string;
  name: string;
  logo?: string;
  profile?: Record<string, string>;
}

export interface BeatState {
  working?: string[];
  lastNote?: string;
  lastCheck?: string;
}

export interface GoalState {
  target?: number;
  followers?: number;
  updated?: string;
  deadlineLabel?: string;
}

export interface StatsState {
  followers?: { date: string; n: number }[];
  reach?: number;
  impressions?: number;
}

export interface AccountInfo {
  id: string;
  business?: string;
  name: string;
  handle?: string;
  postedBy?: string;
}

export interface AccountsMeta {
  list: AccountInfo[];
}

export interface Approval {
  decision: "yes" | "no";
  version?: number;
  by?: string;
  at?: string;
}
