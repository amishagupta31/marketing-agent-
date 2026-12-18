export const ST: Record<string, [string, string]> = {
  planned: ["Planned", "t-neutral"],
  making: ["Being made", "t-info"],
  working: ["Claude is working", "t-info"],
  ready: ["Needs review", "t-warn"],
  changes: ["Claude is fixing", "t-info"],
  input: ["Needs your input", "t-warn"],
  approved: ["Approved", "t-good"],
  posted: ["Posted", "t-done"],
  paused: ["Paused", "t-neutral"],
  archived: ["Archived", "t-neutral"],
  missed: ["Date passed", "t-bad"],
  draft: ["Script draft", "t-info"],
  review: ["Video to review", "t-warn"],
  generating: ["Generating", "t-info"],
  done: ["Done", "t-done"],
  future: ["Later", "t-neutral"],
  dropped: ["Archived", "t-neutral"],
};

export const TYPES: Record<string, [string, string]> = {
  reel: ["Reel", "film"],
  ai: ["AI reel", "sparkles"],
  carousel: ["Carousel", "layers"],
  story: ["Story", "phone"],
  meme: ["Post", "image"],
};

export const ISTAT: Record<string, [string, string]> = {
  waiting: ["Needs your word", "t-warn"],
  idea: ["New", "t-neutral"],
  making: ["Claude is on it", "t-info"],
  planned: ["Planned", "t-good"],
  made: ["Made", "t-done"],
  future: ["Later", "t-neutral"],
  dropped: ["Discarded", "t-neutral"],
};

export const RULES = [
  "Goal: viral, followers, masons + contractors + architects.",
  "Nothing goes live without Sharad's OK on that exact version, song included.",
  "No AI of Tiku ji. Real bag photos only.",
  "No invented numbers, claims, customers or tests.",
  'No place name by default. If needed: "Karnal & Germany".',
  "Change only what Sharad asks. Anything else is a suggestion first.",
  "Claude says what it will make, with which tool and what it costs, before generating anything.",
  "Turn on Instagram's AI label for AI-made visuals.",
];

export const DEF_BIZ = [
  { id: "gomax", name: "GoMax Industries", logo: "/media/logo.png" },
  { id: "mehshafa", name: "Mehshafa" },
];

export const DEF_ACCOUNTS = [
  { id: "main", business: "gomax", name: "GoMax old account", handle: "@_gomax_industries", postedBy: "team" },
  { id: "new", business: "gomax", name: "GoMax new account", handle: "@gomaxindustries", postedBy: "claude" },
  { id: "mehshafa", business: "mehshafa", name: "Mehshafa", handle: "", postedBy: "claude" },
];

export const TABS: [string, string, string][] = [
  ["inbox", "Inbox", "inbox"],
  ["calendar", "Calendar", "calendar"],
  ["content", "Content", "grid"],
  ["ideas", "Ideas", "bulb"],
  ["insights", "Insights", "chart"],
];

export const TAB_TITLES: Record<string, string> = {
  inbox: "inbox",
  calendar: "the plan",
  content: "all content",
  ideas: "idea board",
  insights: "growth insights",
  settings: "Settings",
  admin: "platform admin",
};

export const TAB_SUBS: Record<string, string> = {
  inbox: "",
  calendar: "Two weeks at a glance. Tap any post to open it.",
  content: "Every reel, carousel, story and AI reel in one place.",
  ideas: "Say yes with Make it, pick a date with Schedule, or keep it for later.",
  insights: "Followers, reach and what the agents found.",
  settings: "Account, agents, rules and data.",
  admin: "Workspaces, agents, rules and platform settings.",
};

export const ITYPES: [string, string][] = [
  ["funny","Funny"],["knowledge","Knowledge"],["real","Real"],["tiku","Tiku"],
  ["human","Human"],["game","Game"],["meme","Meme"],["story","Story"],
  ["ai","AI"],["collab","Collab"],["trend","Trend copy"],
];
