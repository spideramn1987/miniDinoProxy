/**
 * RS-KLD10 ("Mini Dinosaur Egg") App-Emulating Lovelace Dashboard Card
 * Emulates all 4 pages (Ocean Wave, Star, Music, Scene) and persistent controls
 * of the vendor Smart Night Light (com.zoqin.bolang / device_0_2) mobile app.
 *
 * Uses 100% self-contained inline vector SVGs so every icon renders crisply
 * across Windows, Android, iOS, macOS, Linux, and wall-tablet WebViews.
 */

const CARD_VERSION = "1.1.8";

const SVG_PATHS = {
  power: `<path d="M12 3v9"/><path d="M18.36 6.64a9 9 0 1 1-12.73 0"/>`,
  timer: `<circle cx="12" cy="13" r="8"/><path d="M12 9v4l2.6 1.6"/><path d="M9.5 2h5"/>`,
  mic: `<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0"/><path d="M12 18v3"/><path d="M8.5 21h7"/>`,
  close: `<path d="M18 6L6 18M6 6l12 12"/>`,
  bookmark: `<path d="M6 3h12a1 1 0 0 1 1 1v17l-7-4-7 4V4a1 1 0 0 1 1-1z"/>`,
  trash: `<path d="M4 7h16"/><path d="M9 7V4h6v3"/><path d="M6.5 7l.8 12.5a1.5 1.5 0 0 0 1.5 1.5h6.4a1.5 1.5 0 0 0 1.5-1.5L17.5 7"/>`,
  check: `<path d="M5 12.5l4.5 4.5L19 7.5"/>`,
  plus: `<path d="M12 5v14M5 12h14"/>`,
  whiteBri: `<circle cx="11" cy="13" r="3.6"/><path d="M11 6v1.6M11 18.4V20M4 13h1.6M16.4 13H18M6.1 8.1l1.1 1.1M14.8 16.8l1.1 1.1M15.9 8.1l-1.1 1.1M7.2 16.8l-1.1 1.1"/><circle cx="19" cy="5.5" r="2.2" fill="currentColor" stroke="none"/>`,
  rgbBri: `<circle cx="11" cy="13" r="3.6"/><path d="M11 6v1.6M11 18.4V20M4 13h1.6M16.4 13H18M6.1 8.1l1.1 1.1M14.8 16.8l1.1 1.1M15.9 8.1l-1.1 1.1M7.2 16.8l-1.1 1.1"/><circle cx="19" cy="5.5" r="2.4" stroke="#2ee58d" stroke-width="1.8"/>`,
  saturation: `<circle cx="12" cy="12" r="8.5"/><path d="M12 3.5a8.5 8.5 0 0 0 0 17z" fill="currentColor" stroke="none"/>`,
  waves: `<path d="M3 7.5c2-2 4-2 6 0s4 2 6 0 4-2 6 0"/><path d="M3 12.5c2-2 4-2 6 0s4 2 6 0 4-2 6 0"/><path d="M3 17.5c2-2 4-2 6 0s4 2 6 0 4-2 6 0"/>`,
  sparkles: `<path d="M11 3l1.8 4.7L17.5 9.5l-4.7 1.8L11 16l-1.8-4.7L4.5 9.5l4.7-1.8z"/><path d="M18.5 15l.9 2.1 2.1.9-2.1.9-.9 2.1-.9-2.1-2.1-.9 2.1-.9z"/>`,
  bluetooth: `<path d="M6.5 6.5l11 11L12 22.5v-21l5.5 5.5-11 11"/>`,
  speaker: `<path d="M11 5L6 9H2.5v6H6l5 4V5z"/><path d="M15.5 8.5a5 5 0 0 1 0 7"/><path d="M18.8 5.5a9.5 9.5 0 0 1 0 13"/>`,
  volumeLow: `<path d="M11 5L6 9H2.5v6H6l5 4V5z"/><path d="M15.5 8.8a4.8 4.8 0 0 1 0 6.4"/>`,
  repeatOne: `<path d="M17 2l3.5 3.5L17 9"/><path d="M3 11V9a3.5 3.5 0 0 1 3.5-3.5h14"/><path d="M7 22l-3.5-3.5L7 15"/><path d="M21 13v2a3.5 3.5 0 0 1-3.5 3.5h-14"/><path d="M11.2 10.2h1.3v4.6"/>`,
  repeatAll: `<path d="M17 2l3.5 3.5L17 9"/><path d="M3 11V9a3.5 3.5 0 0 1 3.5-3.5h14"/><path d="M7 22l-3.5-3.5L7 15"/><path d="M21 13v2a3.5 3.5 0 0 1-3.5 3.5h-14"/>`,
  playlist: `<path d="M14 17V5l6-1.5v3"/><circle cx="11.5" cy="17" r="2.5"/><path d="M3 6h7M3 10.5h7M3 15h4.5"/>`,
  headphones: `<path d="M4 17v-5a8 8 0 0 1 16 0v5"/><rect x="2.5" y="14" width="3.5" height="6" rx="1.5"/><rect x="18" y="14" width="3.5" height="6" rx="1.5"/>`,
  equalizer: `<path d="M5 20V10M10 20V4M15 20v-8M20 20V7"/>`,
  prev: `<path d="M6 6v12"/><path d="M18 6l-9 6 9 6V6z" fill="currentColor"/>`,
  play: `<path d="M8 5.2v13.6l11-6.8z" fill="currentColor" stroke="none"/>`,
  pause: `<rect x="6.5" y="5" width="4" height="14" rx="1" fill="currentColor" stroke="none"/><rect x="13.5" y="5" width="4" height="14" rx="1" fill="currentColor" stroke="none"/>`,
  next: `<path d="M18 6v12"/><path d="M6 6l9 6-9 6V6z" fill="currentColor"/>`,
  musicNote: `<path d="M9 18V6l10-2.5v12"/><circle cx="6.5" cy="18" r="2.6" fill="currentColor"/><circle cx="16.5" cy="15.5" r="2.6" fill="currentColor"/>`,
  rain: `<path d="M7 15.5h10a4 4 0 0 0 .6-7.95A5.5 5.5 0 0 0 7.2 6.3 3.8 3.8 0 0 0 7 15.5z"/><path d="M8.5 18.2l-1 2.4M12.5 18.2l-1 2.4M16.5 18.2l-1 2.4"/>`,
  moon: `<path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z"/>`,
  bird: `<path d="M3 13c3.5-3 7-2.5 9.5.5 2-3.5 5.5-4.5 8.5-2.5-2.2 2.5-4.5 5.5-9 6.5-3.5.8-6.5-.8-9-4.5z"/>`,
  droplet: `<path d="M12 3.5c0 0-6.5 7.1-6.5 11.5a6.5 6.5 0 0 0 13 0C18.5 10.6 12 3.5 12 3.5z"/>`,
  flame: `<path d="M12 3c2.5 3.5 5.5 6.2 5.5 10.2a5.5 5.5 0 0 1-11 0c0-2.6 1.4-4.8 3-6.7.3 1.8 1.2 2.8 2.2 3.2-.3-2.3.5-4.7 2.3-6.7z"/>`,
  bolt: `<path d="M13 2L4.5 13.5H12L11 22l8.5-11.5H12L13 2z"/>`,
  sun: `<path d="M4 17h16"/><path d="M7 17a5 5 0 0 1 10 0"/><path d="M12 6v2.5M5.6 9.6l1.8 1.8M18.4 9.6l-1.8 1.8"/><path d="M6 20.5h12"/>`,
  cloud: `<path d="M6.5 18h11a4.2 4.2 0 0 0 .5-8.37A5.8 5.8 0 0 0 6.8 8.3 4 4 0 0 0 6.5 18z"/>`,
  tree: `<path d="M12 3L6 11h3.5L5.5 17h13l-4-6H18L12 3z"/><path d="M12 17v4"/>`,
  leaf: `<path d="M19.5 4.5c-7.5 0-13 4.5-14 12 7.5-1 12-6.5 14-12z"/><path d="M5.5 16.5L13 10"/>`,
  flower: `<circle cx="12" cy="12" r="2.3"/><circle cx="12" cy="6.8" r="2.4"/><circle cx="16.8" cy="10.2" r="2.4"/><circle cx="15" cy="15.8" r="2.4"/><circle cx="9" cy="15.8" r="2.4"/><circle cx="7.2" cy="10.2" r="2.4"/>`,
  snowflake: `<path d="M12 3v18M4.2 7.5l15.6 9M19.8 7.5l-15.6 9"/><path d="M10 5l2 2 2-2M10 19l2-2 2 2"/>`,
  heart: `<path d="M12 20.5s-7.5-4.7-7.5-10.3a4.3 4.3 0 0 1 7.5-2.8 4.3 4.3 0 0 1 7.5 2.8c0 5.6-7.5 10.3-7.5 10.3z"/>`,
  palette: `<circle cx="12" cy="12" r="8.5"/><circle cx="9" cy="10" r="1.2" fill="currentColor"/><circle cx="12.5" cy="8.2" r="1.2" fill="currentColor"/><circle cx="15.5" cy="10.8" r="1.2" fill="currentColor"/>`,
  orb: `<circle cx="12" cy="12" r="7.5"/><path d="M9 9.5a3.5 3.5 0 0 1 4-1"/>`,
  trophy: `<path d="M7 4h10v5a5 5 0 0 1-10 0V4z"/><path d="M7 6H4.5a2.5 2.5 0 0 0 2.5 3M17 6h2.5A2.5 2.5 0 0 1 17 9"/><path d="M12 14v4M8.5 20h7"/>`,
  gift: `<rect x="4" y="9" width="16" height="11" rx="1.5"/><path d="M12 9v11M4 13h16"/><path d="M12 9C9.5 9 8 7.5 8 6s1.8-2 4 1c2.2-3 4-2.5 4-1s-1.5 3-4 3z"/>`,
  rocket: `<path d="M12 3c3.5 2.5 5 6.5 4.5 11.5L12 17l-4.5-2.5C7 9.5 8.5 5.5 12 3z"/><circle cx="12" cy="10" r="1.8"/><path d="M7.5 13.5L5 16.5l2.5.5M16.5 13.5l2.5 3-2.5.5"/>`,
  campNight: `<path d="M9 4.5a3.2 3.2 0 1 0 3.2 3.2A2.6 2.6 0 0 1 9 4.5z"/><path d="M8 20l5.5-9.5L19 20H8z"/><path d="M13.5 10.5L11 20"/><circle cx="17.5" cy="6.5" r="0.9" fill="currentColor" stroke="none"/>`,
  storm: `<path d="M7 15h10a3.8 3.8 0 0 0 .5-7.57A5.3 5.3 0 0 0 7.2 6.2 3.6 3.6 0 0 0 7 15z"/><path d="M13 13l-2.5 4.2h3L11.5 21"/>`,
  stream: `<path d="M3.5 11L8 5.5l3.5 4L15.5 5l5 6"/><path d="M12 11c-3.5 1.5-3.5 3.5 0 5s3.5 3.5-1 5"/>`,
  train: `<rect x="6.5" y="5.5" width="11" height="12" rx="2"/><path d="M9.5 3.5h5M12 3.5v2M6.5 11.5h11"/><circle cx="9.3" cy="14.6" r="0.9" fill="currentColor" stroke="none"/><circle cx="14.7" cy="14.6" r="0.9" fill="currentColor" stroke="none"/><path d="M8.5 17.5L6.5 21M15.5 17.5l2 3.5M7.5 19.5h9"/>`,
  dino: `<path d="M4 20v-5c0-5 3.5-9 8.5-9H18a2 2 0 0 1 2 2v2.2L15.5 11l3.8 2.2-.8 1.8H13v5"/><path d="M21 9.5l1.5-.8M21.2 11.5h1.6"/><circle cx="15.2" cy="8.3" r="0.9" fill="currentColor" stroke="none"/>`,
};

function svgIcon(name, size = 20) {
  const body = SVG_PATHS[name] || SVG_PATHS.sparkles;
  return `<svg class="v-icon" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${body}</svg>`;
}

const DUAL_CHIPS = [
  { id: "RB", label: "R B", effect: "Dual: RB", bg: "linear-gradient(135deg, #ff1744 0%, #2979ff 100%)" },
  { id: "RG", label: "R G", effect: "Dual: RG", bg: "linear-gradient(135deg, #ff1744 0%, #00e676 100%)" },
  { id: "RW", label: "R W", effect: "Dual: RW", bg: "linear-gradient(135deg, #ff1744 0%, #f5f7ff 100%)" },
  { id: "BG", label: "B G", effect: "Dual: BG", bg: "linear-gradient(135deg, #2979ff 0%, #00e676 100%)" },
  { id: "BW", label: "B W", effect: "Dual: BW", bg: "linear-gradient(135deg, #2979ff 0%, #f5f7ff 100%)" },
  { id: "GW", label: "G W", effect: "Dual: GW", bg: "linear-gradient(135deg, #00e676 0%, #f5f7ff 100%)" },
];

const SCENE_CATALOG = {
  Passion: [
    { idx: 0, name: "Single colors", key: "Passion: Single colors", grad: "radial-gradient(circle at 30% 30%, #ff5252, #b71c1c)", icon: "orb" },
    { idx: 1, name: "Mixed colors", key: "Passion: Mixed colors", grad: "linear-gradient(135deg, #ff4081, #7c4dff, #00e5ff)", icon: "palette" },
    { idx: 2, name: "Multi-colors", key: "Passion: Multi-colors", grad: "conic-gradient(#ff1744, #ffea00, #00e676, #2979ff, #d500f9, #ff1744)", icon: "sparkles" },
  ],
  Nature: [
    { idx: 0, name: "Spring", key: "Nature: Spring", grad: "linear-gradient(160deg, #ff9a9e 0%, #a8e063 100%)", icon: "flower" },
    { idx: 1, name: "Summer", key: "Nature: Summer", grad: "linear-gradient(160deg, #4facfe 0%, #00f2fe 55%, #43e97b 100%)", icon: "sun" },
    { idx: 2, name: "Autumn", key: "Nature: Autumn", grad: "linear-gradient(160deg, #f83600 0%, #f9d423 100%)", icon: "leaf" },
    { idx: 3, name: "Winter", key: "Nature: Winter", grad: "linear-gradient(160deg, #e0eafc 0%, #6dd5ed 55%, #2193b0 100%)", icon: "snowflake" },
    { idx: 4, name: "Coral red", key: "Nature: Coral red", grad: "radial-gradient(circle at 35% 30%, #ff8a65, #d84315)", icon: "orb" },
    { idx: 5, name: "Tangerine", key: "Nature: Tangerine", grad: "radial-gradient(circle at 35% 30%, #ffb74d, #ef6c00)", icon: "orb" },
    { idx: 6, name: "Light yellow", key: "Nature: Light yellow", grad: "radial-gradient(circle at 35% 30%, #fff59d, #fbc02d)", icon: "sun" },
    { idx: 7, name: "Emerald", key: "Nature: Emerald", grad: "radial-gradient(circle at 35% 30%, #69f0ae, #00897b)", icon: "leaf" },
    { idx: 8, name: "Aquamarine", key: "Nature: Aquamarine", grad: "radial-gradient(circle at 35% 30%, #84ffff, #00acc1)", icon: "droplet" },
    { idx: 9, name: "Dodger blue", key: "Nature: Dodger blue", grad: "radial-gradient(circle at 35% 30%, #82b1ff, #1565c0)", icon: "waves" },
    { idx: 10, name: "Violet", key: "Nature: Violet", grad: "radial-gradient(circle at 35% 30%, #ea80fc, #6a1b9a)", icon: "sparkles" },
  ],
  Medley: [
    { idx: 0, name: "Dynamic", key: "Medley: Dynamic", grad: "linear-gradient(135deg, #00c6ff, #f7971e, #ffd200)", icon: "bolt" },
    { idx: 1, name: "Prairie", key: "Medley: Prairie", grad: "linear-gradient(180deg, #56ccf2 0%, #56ab2f 60%, #a8e063 100%)", icon: "leaf" },
    { idx: 2, name: "Multi-colors", key: "Medley: Multi-colors", grad: "conic-gradient(#ff1744, #ff9100, #ffee00, #00e676, #00b0ff, #d500f9, #ff1744)", icon: "palette" },
    { idx: 3, name: "Splendid", key: "Medley: Splendid", grad: "linear-gradient(135deg, #f6d365 0%, #fda085 50%, #a18cd1 100%)", icon: "sparkles" },
    { idx: 4, name: "Gorgeous", key: "Medley: Gorgeous", grad: "linear-gradient(135deg, #fbc2eb 0%, #a6c1ee 50%, #f5576c 100%)", icon: "sparkles" },
    { idx: 5, name: "Blue Sky", key: "Medley: Blue Sky", grad: "linear-gradient(180deg, #2193b0 0%, #6dd5ed 65%, #ffffff 100%)", icon: "cloud" },
    { idx: 6, name: "Sunrise", key: "Medley: Sunrise", grad: "linear-gradient(180deg, #1e3c72 0%, #f3904f 65%, #ffd200 100%)", icon: "sun" },
    { idx: 7, name: "Sunset", key: "Medley: Sunset", grad: "linear-gradient(180deg, #3b1d5e 0%, #ff512f 55%, #f09819 100%)", icon: "sun" },
    { idx: 8, name: "Ocean", key: "Medley: Ocean", grad: "linear-gradient(180deg, #005c97 0%, #00d2ff 70%, #a8ff78 100%)", icon: "waves" },
    { idx: 9, name: "Forest", key: "Medley: Forest", grad: "linear-gradient(160deg, #134e5e 0%, #71b280 100%)", icon: "tree" },
    { idx: 10, name: "Campfire", key: "Medley: Campfire", grad: "radial-gradient(circle at 50% 65%, #ffea00, #ff3d00, #3e1008)", icon: "flame" },
    { idx: 11, name: "Strobe", key: "Medley: Strobe", grad: "repeating-linear-gradient(45deg, #ffffff 0 8px, #111936 8px 16px)", icon: "bolt" },
    { idx: 12, name: "Flash", key: "Medley: Flash", grad: "radial-gradient(circle, #ffffff 0%, #00e5ff 45%, #1a237e 100%)", icon: "sparkles" },
    { idx: 13, name: "Breathe", key: "Medley: Breathe", grad: "radial-gradient(circle, #69f0ae 0%, #00b0ff 55%, #0d1b3e 100%)", icon: "waves" },
    { idx: 14, name: "Dreamlike", key: "Medley: Dreamlike", grad: "linear-gradient(135deg, #a18cd1 0%, #fbc2eb 50%, #8fd3f4 100%)", icon: "moon" },
    { idx: 15, name: "Mediterranean", key: "Medley: Mediterranean", grad: "linear-gradient(160deg, #0072ff 0%, #00c6ff 60%, #f5f7fa 100%)", icon: "waves" },
    { idx: 16, name: "Flashing", key: "Medley: Flashing", grad: "linear-gradient(135deg, #ff00cc 0%, #333399 50%, #00ffcc 100%)", icon: "bolt" },
    { idx: 17, name: "Romance", key: "Medley: Romance", grad: "linear-gradient(135deg, #ff758c 0%, #ff7eb3 55%, #7b1fa2 100%)", icon: "heart" },
    { idx: 18, name: "Passion", key: "Medley: Passion", grad: "linear-gradient(135deg, #ff0844 0%, #ffb199 100%)", icon: "flame" },
    { idx: 19, name: "Soft", key: "Medley: Soft", grad: "linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%)", icon: "moon" },
    { idx: 20, name: "Peace", key: "Medley: Peace", grad: "linear-gradient(135deg, #89f7fe 0%, #66a6ff 100%)", icon: "bird" },
    { idx: 21, name: "Leisure", key: "Medley: Leisure", grad: "linear-gradient(135deg, #96fbc4 0%, #f9f586 100%)", icon: "leaf" },
  ],
  Festival: [
    { idx: 0, name: "Birthday", key: "Festival: Birthday", grad: "linear-gradient(135deg, #ff9a9e 0%, #fecfef 55%, #f6d365 100%)", icon: "gift" },
    { idx: 1, name: "Anniversary", key: "Festival: Anniversary", grad: "linear-gradient(135deg, #e52d27 0%, #b31217 100%)", icon: "heart" },
    { idx: 2, name: "Independent", key: "Festival: Independent", grad: "linear-gradient(135deg, #d32f2f 0%, #ffffff 50%, #1976d2 100%)", icon: "sparkles" },
    { idx: 3, name: "Victory", key: "Festival: Victory", grad: "linear-gradient(135deg, #f7971e 0%, #ffd200 100%)", icon: "trophy" },
    { idx: 4, name: "Easter", key: "Festival: Easter", grad: "linear-gradient(135deg, #84fab0 0%, #8fd3f4 55%, #fccb90 100%)", icon: "flower" },
    { idx: 5, name: "Halloween", key: "Festival: Halloween", grad: "linear-gradient(135deg, #ff6f00 0%, #4a148c 75%, #120024 100%)", icon: "moon" },
    { idx: 6, name: "Christmas", key: "Festival: Christmas", grad: "linear-gradient(135deg, #1b5e20 0%, #00e676 48%, #d50000 100%)", icon: "tree" },
    { idx: 7, name: "Valentine", key: "Festival: Valentine", grad: "linear-gradient(135deg, #ff0844 0%, #ff758c 65%, #ffb199 100%)", icon: "heart" },
    { idx: 8, name: "Thanksgiving", key: "Festival: Thanksgiving", grad: "linear-gradient(135deg, #d84315 0%, #ffb300 100%)", icon: "leaf" },
  ],
  Theme: [
    { idx: 0, name: "Romance", key: "Theme: Romance", grad: "linear-gradient(135deg, #f953c6 0%, #b91d73 100%)", icon: "heart" },
    { idx: 1, name: "Gallop", key: "Theme: Gallop", grad: "linear-gradient(135deg, #00b09b 0%, #96c93d 55%, #00e5ff 100%)", icon: "bolt" },
    { idx: 2, name: "Motivated", key: "Theme: Motivated", grad: "linear-gradient(135deg, #f12711 0%, #f5af19 100%)", icon: "rocket" },
  ],
};

const WHITE_NOISE_TRACKS = [
  { idx: 0, option: "Ocean Waves", label: "Ocean Waves", icon: "waves" },
  { idx: 1, option: "White Noise", label: "White Noise", icon: "equalizer" },
  { idx: 2, option: "Summer Night", label: "Summer Night", icon: "campNight" },
  { idx: 3, option: "Thunderstorm", label: "Thunderstorm", icon: "storm" },
  { idx: 4, option: "Mountain Stream", label: "Mountain Stream", icon: "stream" },
  { idx: 5, option: "Rain", label: "Rain", icon: "rain" },
  { idx: 6, option: "Train", label: "Train", icon: "train" },
  { idx: 7, option: "Dinosaur Roar", label: "Dinosaur Roar", icon: "dino" },
];

const RHYTHM_SCENES = [
  { idx: 0, option: "Rock", icon: "bolt" },
  { idx: 1, option: "Jazz", icon: "musicNote" },
  { idx: 2, option: "Classical", icon: "playlist" },
  { idx: 3, option: "Ball Game", icon: "trophy" },
  { idx: 4, option: "Game", icon: "equalizer" },
];

const WAVE_SPEEDS = ["Stop", "Slow", "Medium", "Fast"];
const PAGES = ["Ocean Wave", "Star", "Music", "Scene"];

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function sanitizeHexColor(val, fallback = "#00e5ff") {
  const s = String(val || "").trim();
  return /^#[0-9a-fA-F]{6}$/.test(s) ? s.toLowerCase() : fallback;
}

function clampByte(val) {
  const n = Math.round(Number(val));
  return Number.isFinite(n) ? Math.max(0, Math.min(255, n)) : 0;
}

function hslToRgb(h, s = 1, l = 0.5) {
  const c = (1 - Math.abs(2 * l - 1)) * s;
  const x = c * (1 - Math.abs(((h / 60) % 2) - 1));
  const m = l - c / 2;
  let r = 0, g = 0, b = 0;
  if (h < 60) [r, g, b] = [c, x, 0];
  else if (h < 120) [r, g, b] = [x, c, 0];
  else if (h < 180) [r, g, b] = [0, c, x];
  else if (h < 240) [r, g, b] = [0, x, c];
  else if (h < 300) [r, g, b] = [x, 0, c];
  else [r, g, b] = [c, 0, x];
  return [
    Math.round((r + m) * 255),
    Math.round((g + m) * 255),
    Math.round((b + m) * 255),
  ];
}

function rgbToHue(r, g, b) {
  const rf = r / 255, gf = g / 255, bf = b / 255;
  const max = Math.max(rf, gf, bf), min = Math.min(rf, gf, bf);
  const d = max - min;
  if (d === 0) return 240;
  let h = 0;
  if (max === rf) h = ((gf - bf) / d) % 6;
  else if (max === gf) h = (bf - rf) / d + 2;
  else h = (rf - gf) / d + 4;
  h = Math.round(h * 60);
  return h < 0 ? h + 360 : h;
}

class RSKLD10Card extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._config = {};
    this._hass = null;
    this._activePage = 0;
    this._sceneCategory = "Medley";
    this._activeModal = null;
    this._toastMsg = "";
    this._toastTimer = null;
    this._draggingWheel = false;
    this._draggingSlider = null;
    this._wheelHue = 240;
    this._throttleTimers = {};
    this._customScenes = this._loadCustomScenes();
    this._draftScene = {
      name: "Aurora Pulse",
      colors: ["#ff0066", "#00e5ff", "#7c4dff"],
      color_action: 2,
      change_rate: 70,
      wave_speed: 2,
      laser_enabled: true,
      laser_brightness: 80,
      laser_breathe: false,
      white_enabled: false,
    };
    this._draftPreset = {
      name: "",
      include_audio: true,
      include_sleep_timer: true,
    };
    this._lastSavedPresetsSig = null;
    this._built = false;
  }

  static getConfigElement() {
    return document.createElement("rs-kld10-card-editor");
  }

  static getStubConfig(hass) {
    let entity = "";
    if (hass && hass.states) {
      const match = Object.keys(hass.states).find(
        (eid) =>
          eid.startsWith("light.") &&
          hass.states[eid].attributes &&
          hass.states[eid].attributes.rs_kld10_key === "ocean_wave"
      );
      if (match) entity = match;
    }
    return {
      title: "Mini Dinosaur Egg",
      entity,
      default_tab: "Ocean Wave",
    };
  }

  setConfig(config) {
    if (!config) throw new Error("Invalid configuration");
    this._config = {
      title: "Mini Dinosaur Egg",
      default_tab: "Ocean Wave",
      ...config,
    };
    const idx = PAGES.findIndex(
      (p) => p.toLowerCase() === String(this._config.default_tab).toLowerCase()
    );
    if (idx >= 0 && !this._built) this._activePage = idx;
    if (this._built) this._syncUI();
  }

  getCardSize() {
    return 8;
  }

  set hass(hass) {
    this._hass = hass;
    if (!this._built) {
      this._buildDOM();
      this._built = true;
    }
    this._syncUI();
  }

  _loadCustomScenes() {
    try {
      const raw = localStorage.getItem("rs_kld10_custom_scenes_v1");
      if (raw) {
        const parsed = JSON.parse(raw);
        if (Array.isArray(parsed) && parsed.length) {
          const sanitized = parsed
            .filter((item) => item && typeof item === "object")
            .slice(0, 8)
            .map((item) => {
              const rawColors = Array.isArray(item.colors) ? item.colors : [];
              const colors = rawColors
                .slice(0, 8)
                .map((c) => sanitizeHexColor(c));
              return {
                name:
                  String(item.name || "Custom Scene")
                    .trim()
                    .slice(0, 64) || "Custom Scene",
                colors: colors.length ? colors : ["#00e5ff"],
                color_action: Math.max(
                  0,
                  Math.min(2, Math.round(Number(item.color_action) || 0))
                ),
                change_rate: Math.max(
                  1,
                  Math.min(100, Math.round(Number(item.change_rate) || 70))
                ),
                wave_speed: Math.max(
                  0,
                  Math.min(3, Math.round(Number(item.wave_speed) || 2))
                ),
                laser_enabled: Boolean(item.laser_enabled ?? true),
                laser_brightness: Math.max(
                  1,
                  Math.min(100, Math.round(Number(item.laser_brightness) || 80))
                ),
                laser_breathe: Boolean(item.laser_breathe ?? false),
                white_enabled: Boolean(item.white_enabled ?? false),
              };
            });
          if (sanitized.length) return sanitized;
        }
      }
    } catch (_e) {
      // ignore storage restrictions
    }
    return [
      {
        name: "Northern Lights",
        colors: ["#00e676", "#00b0ff", "#651fff"],
        color_action: 2,
        change_rate: 65,
        wave_speed: 2,
        laser_enabled: true,
        laser_brightness: 75,
        laser_breathe: true,
        white_enabled: false,
      },
      {
        name: "Cyber Nebula",
        colors: ["#ff0055", "#7c4dff", "#00e5ff"],
        color_action: 2,
        change_rate: 80,
        wave_speed: 3,
        laser_enabled: true,
        laser_brightness: 100,
        laser_breathe: false,
        white_enabled: false,
      },
    ];
  }

  _saveCustomScenes() {
    try {
      localStorage.setItem(
        "rs_kld10_custom_scenes_v1",
        JSON.stringify(this._customScenes.slice(0, 8))
      );
    } catch (_e) {
      // ignore
    }
  }

  _resolveDevice() {
    const states = (this._hass && this._hass.states) || {};
    let targetAddress = (this._config.address || "").toUpperCase() || null;
    let primaryObj = null;

    if (this._config.entity && states[this._config.entity]) {
      primaryObj = states[this._config.entity];
      if (primaryObj.attributes && primaryObj.attributes.rs_kld10_address) {
        targetAddress = primaryObj.attributes.rs_kld10_address;
      }
    }

    if (!targetAddress) {
      for (const eid of Object.keys(states)) {
        const st = states[eid];
        if (
          st &&
          st.attributes &&
          st.attributes.rs_kld10_key === "ocean_wave" &&
          st.attributes.rs_kld10_address
        ) {
          primaryObj = st;
          targetAddress = st.attributes.rs_kld10_address;
          break;
        }
      }
    }

    const entitiesByKey = {};
    if (targetAddress) {
      for (const eid of Object.keys(states)) {
        const st = states[eid];
        if (
          st &&
          st.attributes &&
          st.attributes.rs_kld10_address === targetAddress &&
          st.attributes.rs_kld10_key
        ) {
          entitiesByKey[st.attributes.rs_kld10_key] = eid;
        }
      }
    } else if (this._config.entity) {
      const base = this._config.entity
        .replace(/^light\./, "")
        .replace(/_ocean_wave$/, "");
      const guessMap = {
        ocean_wave: `light.${base}_ocean_wave`,
        star_laser: `light.${base}_star_laser`,
        master_power: `switch.${base}_master_power`,
        ocean_power: `switch.${base}_ocean_wave_power`,
        white_channel: `switch.${base}_white_channel`,
        colour_channel: `switch.${base}_colour_channel`,
        ocean_breathe: `switch.${base}_ocean_wave_breathe`,
        star_breathe: `switch.${base}_star_breathe`,
        sound_reactive: `switch.${base}_sound_reactive_mic`,
        wave_speed: `select.${base}_wave_speed`,
        audio_source: `select.${base}_audio_source`,
        white_noise_track: `select.${base}_white_noise_track`,
        loop_mode: `select.${base}_loop_mode`,
        rhythm_scene: `select.${base}_music_rhythm_scene`,
        saved_preset: `select.${base}_saved_preset`,
        white_brightness: `number.${base}_white_brightness`,
        colour_brightness: `number.${base}_colour_brightness`,
        colour_saturation: `number.${base}_colour_saturation`,
        star_brightness: `number.${base}_star_brightness`,
        volume: `number.${base}_speaker_volume`,
        mic_sensitivity: `number.${base}_mic_sensitivity`,
        sleep_timer: `number.${base}_sleep_timer`,
        play_pause: `button.${base}_play_pause`,
        previous_track: `button.${base}_previous_track`,
        next_track: `button.${base}_next_track`,
        cancel_sleep_timer: `button.${base}_cancel_sleep_timer`,
      };
      for (const [k, eid] of Object.entries(guessMap)) {
        if (states[eid]) entitiesByKey[k] = eid;
      }
    }

    const oceanEid = entitiesByKey.ocean_wave;
    const oceanState = (oceanEid && states[oceanEid]) || primaryObj;
    const attrs = (oceanState && oceanState.attributes) || {};
    const savedPresetEid = entitiesByKey.saved_preset;
    const savedPresetObj = savedPresetEid && states[savedPresetEid];
    let savedPresets = Array.isArray(attrs.saved_presets)
      ? attrs.saved_presets.filter(Boolean)
      : [];
    if (
      !savedPresets.length &&
      savedPresetObj &&
      savedPresetObj.attributes &&
      Array.isArray(savedPresetObj.attributes.options)
    ) {
      savedPresets = savedPresetObj.attributes.options.filter(
        (opt) => opt && opt !== "(No saved presets)"
      );
    }

    const state = {
      found: Boolean(oceanState || Object.keys(entitiesByKey).length > 0),
      available: oceanState ? oceanState.state !== "unavailable" : false,
      connected: attrs.connected !== undefined ? Boolean(attrs.connected) : true,
      master_power:
        attrs.master_power !== undefined
          ? Boolean(attrs.master_power)
          : oceanState
          ? oceanState.state === "on"
          : true,
      ocean_power:
        attrs.ocean_power !== undefined ? Boolean(attrs.ocean_power) : true,
      white_switch:
        attrs.white_switch !== undefined ? Boolean(attrs.white_switch) : true,
      rgb_switch:
        attrs.rgb_switch !== undefined ? Boolean(attrs.rgb_switch) : true,
      laser_switch:
        attrs.laser_switch !== undefined ? Boolean(attrs.laser_switch) : true,
      white_brightness: Number(attrs.white_brightness ?? 100),
      rgb_brightness: Number(attrs.rgb_brightness ?? 100),
      star_brightness: Number(attrs.star_brightness ?? 100),
      rgb_color: Array.isArray(attrs.rgb_color)
        ? attrs.rgb_color
        : [0, 68, 255],
      rgb_saturation: Number(attrs.rgb_saturation ?? 100),
      ocean_breathe: Boolean(attrs.ocean_breathe ?? false),
      star_breathe: Boolean(attrs.star_breathe ?? false),
      wave_speed: Number(attrs.wave_speed ?? 2),
      wave_speed_name:
        attrs.wave_speed_name || WAVE_SPEEDS[Number(attrs.wave_speed ?? 2)] || "Medium",
      sound_reactive: Boolean(attrs.sound_reactive ?? false),
      audio_playing: Boolean(attrs.audio_playing ?? false),
      mic_sensitivity: Number(attrs.mic_sensitivity ?? 50),
      rhythm_scene: Number(attrs.rhythm_scene ?? 0),
      rhythm_scene_name: attrs.rhythm_scene_name || "Rock",
      volume: Number(attrs.volume ?? 18),
      white_noise_mode: Boolean(attrs.white_noise_mode ?? false),
      white_noise_track: Number(attrs.white_noise_track ?? 0),
      all_loop: attrs.all_loop !== undefined ? Boolean(attrs.all_loop) : true,
      sleep_timer_remaining_minutes: Number(
        attrs.sleep_timer_remaining_minutes ?? 0
      ),
      active_effect: attrs.active_effect || attrs.effect || null,
      saved_presets: savedPresets,
      active_saved_preset: attrs.active_saved_preset || null,
    };

    return { entitiesByKey, state, targetAddress };
  }

  _showToast(msg) {
    this._toastMsg = msg;
    const el = this.shadowRoot.getElementById("toast");
    if (el) {
      el.textContent = msg;
      el.classList.add("visible");
    }
    clearTimeout(this._toastTimer);
    this._toastTimer = setTimeout(() => {
      if (el) el.classList.remove("visible");
    }, 2400);
  }

  _throttled(key, delayMs, fn) {
    const now = Date.now();
    const entry = this._throttleTimers[key] || { last: 0, timer: null };
    clearTimeout(entry.timer);
    const elapsed = now - entry.last;
    if (elapsed >= delayMs) {
      entry.last = now;
      this._throttleTimers[key] = entry;
      fn();
    } else {
      entry.timer = setTimeout(() => {
        entry.last = Date.now();
        fn();
      }, delayMs - elapsed);
      this._throttleTimers[key] = entry;
    }
  }

  _callEntityService(domain, service, key, extra = {}) {
    if (!this._hass) return;
    const { entitiesByKey } = this._resolveDevice();
    const entity_id = entitiesByKey[key];
    if (!entity_id) {
      this._showToast(`Entity '${key}' not found`);
      return;
    }
    this._hass.callService(domain, service, { entity_id, ...extra });
  }

  _callDomainService(service, data = {}) {
    if (!this._hass) return;
    const { targetAddress } = this._resolveDevice();
    const payload =
      targetAddress && service !== "delete_preset" && !data.address && !data.device_id
        ? { address: targetAddress, ...data }
        : data;
    this._hass.callService("rs_kld10", service, payload);
  }

  _buildDOM() {
    this.shadowRoot.innerHTML = `
      <style>
        :host {
          display: block;
          --mint: #2ee58d;
          --mint-glow: rgba(46, 229, 141, 0.42);
          --bg-deep: #050b1c;
          --bg-mid: #0a1b42;
          --panel-glass: rgba(13, 27, 62, 0.62);
          --border-glass: rgba(130, 175, 255, 0.16);
          --text-main: #f2f6ff;
          --text-muted: rgba(215, 228, 255, 0.64);
          font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
          user-select: none;
          -webkit-user-select: none;
        }
        .v-icon {
          display: inline-block;
          vertical-align: middle;
          flex-shrink: 0;
          pointer-events: none;
        }
        ha-card, .card-shell {
          position: relative;
          overflow: hidden;
          border-radius: 24px;
          background:
            radial-gradient(circle at 18% 20%, var(--nebula-a, rgba(28, 86, 214, 0.42)) 0%, transparent 52%),
            radial-gradient(circle at 82% 32%, var(--nebula-b, rgba(0, 198, 255, 0.24)) 0%, transparent 55%),
            radial-gradient(circle at 50% 85%, rgba(16, 44, 112, 0.55) 0%, transparent 65%),
            linear-gradient(180deg, #06102a 0%, #091a3e 52%, #040917 100%);
          color: var(--text-main);
          box-shadow: 0 16px 38px rgba(0, 0, 0, 0.48), inset 0 1px 0 rgba(255, 255, 255, 0.1);
          border: 1px solid var(--border-glass);
          padding: 18px 18px 16px;
        }
        .topbar {
          display: flex;
          align-items: center;
          justify-content: space-between;
          gap: 8px;
          margin-bottom: 6px;
        }
        .title-wrap {
          display: flex;
          flex-direction: column;
        }
        .device-title {
          font-size: 1.08rem;
          font-weight: 600;
          letter-spacing: 0.2px;
        }
        .status-row {
          display: flex;
          align-items: center;
          gap: 8px;
          margin-top: 2px;
          font-size: 0.74rem;
          color: var(--text-muted);
        }
        .conn-dot {
          width: 7px;
          height: 7px;
          border-radius: 50%;
          background: var(--mint);
          box-shadow: 0 0 8px var(--mint);
        }
        .conn-dot.offline {
          background: #ff5252;
          box-shadow: none;
        }
        .topbar-actions {
          display: flex;
          align-items: center;
          gap: 6px;
          flex-shrink: 0;
        }
        .preset-pill {
          display: inline-flex;
          align-items: center;
          gap: 5px;
          padding: 5px 11px;
          border-radius: 999px;
          font-size: 0.74rem;
          font-weight: 600;
          background: rgba(255, 255, 255, 0.08);
          color: #e4eeff;
          border: 1px solid rgba(255, 255, 255, 0.18);
          cursor: pointer;
          transition: all 0.18s ease;
          max-width: 146px;
        }
        .preset-pill:hover, .preset-pill.active {
          background: rgba(46, 229, 141, 0.16);
          color: var(--mint);
          border-color: rgba(46, 229, 141, 0.45);
        }
        .preset-pill-text {
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }
        .saved-strip {
          display: none;
          align-items: center;
          gap: 6px;
          overflow-x: auto;
          padding: 2px 0 6px;
          margin: -2px 0 8px;
        }
        .saved-strip.has-items {
          display: flex;
        }
        .saved-chip {
          flex: 0 0 auto;
          display: inline-flex;
          align-items: center;
          gap: 5px;
          padding: 4px 10px;
          border-radius: 999px;
          background: rgba(255, 255, 255, 0.07);
          border: 1px solid rgba(255, 255, 255, 0.16);
          color: #e7f0ff;
          font-size: 0.72rem;
          font-weight: 500;
          cursor: pointer;
          transition: all 0.16s ease;
        }
        .saved-chip.active {
          background: rgba(46, 229, 141, 0.2);
          border-color: var(--mint);
          color: var(--mint);
          font-weight: 600;
        }
        .saved-chip.save-new {
          background: transparent;
          border-style: dashed;
          color: var(--text-muted);
        }
        .preset-save-card {
          background: rgba(5, 12, 30, 0.52);
          border: 1px solid rgba(130, 175, 255, 0.18);
          border-radius: 14px;
          padding: 12px;
          margin-bottom: 14px;
        }
        .preset-hint {
          font-size: 0.75rem;
          color: var(--text-muted);
          line-height: 1.4;
          margin: 0 0 10px;
        }
        .preset-check-row {
          display: flex;
          align-items: center;
          justify-content: space-between;
          font-size: 0.78rem;
          color: #e4eeff;
          padding: 5px 0;
        }
        .preset-list {
          display: flex;
          flex-direction: column;
          gap: 7px;
          max-height: 180px;
          overflow-y: auto;
        }
        .preset-item {
          display: grid;
          grid-template-columns: 1fr 34px;
          gap: 6px;
          align-items: center;
        }
        .preset-del-btn {
          width: 34px;
          height: 36px;
          border-radius: 10px;
          border: 1px solid rgba(255, 82, 82, 0.3);
          background: rgba(255, 82, 82, 0.12);
          color: #ff8a80;
          display: flex;
          align-items: center;
          justify-content: center;
          cursor: pointer;
          padding: 0;
        }
        .yaml-hint {
          margin-top: 12px;
          padding: 8px 10px;
          border-radius: 10px;
          background: rgba(3, 8, 20, 0.72);
          border: 1px solid rgba(255, 255, 255, 0.1);
          font-family: Consolas, Monaco, monospace;
          font-size: 0.71rem;
          color: #b9d2ff;
          white-space: pre-wrap;
          user-select: text;
          -webkit-user-select: text;
        }
        .timer-pill {
          display: none;
          align-items: center;
          gap: 5px;
          padding: 4px 10px;
          border-radius: 999px;
          font-size: 0.73rem;
          font-weight: 600;
          background: rgba(46, 229, 141, 0.16);
          color: var(--mint);
          border: 1px solid rgba(46, 229, 141, 0.4);
          cursor: pointer;
        }
        .timer-pill.active {
          display: inline-flex;
        }

        /* 4-Tab App Switcher + Vendor Pill Dots */
        .page-header {
          text-align: center;
          margin: 4px 0 12px;
        }
        .page-name {
          font-size: 0.92rem;
          font-weight: 500;
          color: #e5eeff;
          margin-bottom: 6px;
        }
        .indicator-dots {
          display: inline-flex;
          gap: 6px;
          align-items: center;
          margin-bottom: 10px;
        }
        .dot-pill {
          width: 14px;
          height: 5px;
          border-radius: 4px;
          background: rgba(255, 255, 255, 0.35);
          transition: all 0.22s ease;
          cursor: pointer;
        }
        .dot-pill.active {
          width: 22px;
          background: var(--mint);
          box-shadow: 0 0 10px var(--mint-glow);
        }
        .tab-bar {
          display: grid;
          grid-template-columns: repeat(4, 1fr);
          gap: 6px;
          background: rgba(4, 10, 26, 0.55);
          padding: 4px;
          border-radius: 14px;
          border: 1px solid rgba(255, 255, 255, 0.08);
        }
        .tab-btn {
          background: transparent;
          border: none;
          color: var(--text-muted);
          font-size: 0.78rem;
          font-weight: 600;
          padding: 7px 4px;
          border-radius: 10px;
          cursor: pointer;
          transition: all 0.18s ease;
        }
        .tab-btn.active {
          background: rgba(46, 229, 141, 0.2);
          color: var(--mint);
          box-shadow: inset 0 0 0 1px rgba(46, 229, 141, 0.4);
        }

        .viewport {
          transition: opacity 0.25s ease, filter 0.25s ease;
          min-height: 392px;
        }
        .viewport.power-off {
          opacity: 0.45;
          filter: saturate(0.5);
        }
        .page {
          display: none;
          animation: fadeIn 0.2s ease;
        }
        .page.active {
          display: block;
        }
        @keyframes fadeIn {
          from { opacity: 0; transform: translateY(4px); }
          to { opacity: 1; transform: translateY(0); }
        }

        /* Page 1: Ocean Wave */
        .wheel-stage {
          display: grid;
          grid-template-columns: 1fr 74px;
          align-items: center;
          gap: 10px;
          margin: 6px 0 14px;
        }
        .wheel-box {
          position: relative;
          width: 224px;
          height: 224px;
          margin: 0 auto;
          touch-action: none;
        }
        .hue-ring {
          position: absolute;
          inset: 0;
          border-radius: 50%;
          background: conic-gradient(
            from 0deg,
            #ff0000 0deg,
            #ffff00 60deg,
            #00ff00 120deg,
            #00ffff 180deg,
            #0000ff 240deg,
            #ff00ff 300deg,
            #ff0000 360deg
          );
          -webkit-mask: radial-gradient(transparent 45%, #000 46%);
          mask: radial-gradient(transparent 45%, #000 46%);
          box-shadow: 0 0 26px rgba(0, 0, 0, 0.45);
          cursor: crosshair;
        }
        .wheel-center {
          position: absolute;
          inset: 27%;
          border-radius: 50%;
          background: radial-gradient(circle at 38% 32%, var(--orb-inner, #4d88ff), var(--orb-outer, #0a1f5c));
          box-shadow: 0 0 26px var(--orb-glow, rgba(45, 118, 255, 0.5)), inset 0 0 16px rgba(255, 255, 255, 0.28);
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          pointer-events: none;
          border: 1px solid rgba(255, 255, 255, 0.22);
        }
        .wheel-center svg {
          width: 46px;
          height: 46px;
          stroke: rgba(255, 255, 255, 0.9);
          fill: none;
        }
        .wheel-thumb {
          position: absolute;
          width: 34px;
          height: 34px;
          margin: -17px 0 0 -17px;
          border-radius: 50%;
          border: 3px solid #e9f1ff;
          box-shadow: 0 3px 12px rgba(0, 0, 0, 0.6);
          pointer-events: none;
          transition: transform 0.06s linear;
        }

        .side-toggles {
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: 12px;
        }
        .subpower-btn {
          width: 42px;
          height: 42px;
          border-radius: 50%;
          border: 1px solid rgba(255, 255, 255, 0.18);
          background: rgba(255, 255, 255, 0.1);
          color: #d8e4ff;
          display: flex;
          align-items: center;
          justify-content: center;
          cursor: pointer;
          transition: all 0.2s ease;
          padding: 0;
        }
        .subpower-btn.on {
          background: var(--mint);
          color: #042414;
          border-color: var(--mint);
          box-shadow: 0 0 16px var(--mint-glow);
        }
        .toggle-item {
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: 4px;
        }
        .pill-switch {
          width: 44px;
          height: 23px;
          border-radius: 999px;
          background: rgba(255, 255, 255, 0.22);
          border: none;
          position: relative;
          cursor: pointer;
          padding: 0;
          transition: background 0.2s ease;
        }
        .pill-switch::after {
          content: "";
          position: absolute;
          top: 2px;
          left: 2px;
          width: 19px;
          height: 19px;
          border-radius: 50%;
          background: #ffffff;
          box-shadow: 0 1px 4px rgba(0, 0, 0, 0.4);
          transition: transform 0.2s ease;
        }
        .pill-switch.on {
          background: var(--mint);
        }
        .pill-switch.on::after {
          transform: translateX(21px);
        }
        .toggle-label {
          font-size: 0.72rem;
          color: #dce7ff;
        }

        /* 6 Dual-Color Chips */
        .dual-row {
          display: flex;
          justify-content: space-between;
          gap: 8px;
          margin: 8px 4px 16px;
        }
        .dual-chip {
          width: 40px;
          height: 40px;
          border-radius: 50%;
          border: 2px solid rgba(255, 255, 255, 0.22);
          color: #ffffff;
          font-size: 0.68rem;
          font-weight: 700;
          letter-spacing: 0.5px;
          text-shadow: 0 1px 3px rgba(0, 0, 0, 0.85);
          cursor: pointer;
          display: flex;
          align-items: center;
          justify-content: center;
          transition: transform 0.16s ease, box-shadow 0.16s ease;
        }
        .dual-chip:hover {
          transform: scale(1.06);
        }
        .dual-chip.active {
          border-color: var(--mint);
          box-shadow: 0 0 0 3px rgba(46, 229, 141, 0.32);
        }

        /* Sliders */
        .slider-group {
          display: flex;
          flex-direction: column;
          gap: 11px;
          margin-bottom: 14px;
        }
        .slider-row {
          display: grid;
          grid-template-columns: 28px 1fr 42px;
          align-items: center;
          gap: 10px;
          transition: opacity 0.2s ease;
        }
        .slider-row.dimmed {
          opacity: 0.36;
        }
        .slider-icon {
          display: flex;
          align-items: center;
          justify-content: center;
          color: rgba(225, 236, 255, 0.85);
        }
        .slider-val {
          font-size: 0.74rem;
          text-align: right;
          color: var(--text-muted);
          font-variant-numeric: tabular-nums;
        }
        input[type="range"] {
          -webkit-appearance: none;
          appearance: none;
          width: 100%;
          height: 4px;
          border-radius: 4px;
          background: rgba(255, 255, 255, 0.22);
          outline: none;
          cursor: pointer;
        }
        input[type="range"]::-webkit-slider-thumb {
          -webkit-appearance: none;
          appearance: none;
          width: 18px;
          height: 18px;
          border-radius: 50%;
          background: #ffffff;
          border: 3px solid var(--mint);
          box-shadow: 0 0 8px var(--mint-glow);
          cursor: pointer;
        }
        input[type="range"]::-moz-range-thumb {
          width: 14px;
          height: 14px;
          border-radius: 50%;
          background: #ffffff;
          border: 3px solid var(--mint);
          box-shadow: 0 0 8px var(--mint-glow);
          cursor: pointer;
        }

        /* 4-Node Connected Wave Speed Bar */
        .speed-row {
          display: grid;
          grid-template-columns: 28px 1fr;
          align-items: center;
          gap: 10px;
          margin-top: 4px;
        }
        .speed-track {
          position: relative;
          display: flex;
          justify-content: space-between;
          align-items: flex-start;
          padding: 4px 6px 0;
        }
        .speed-track::before {
          content: "";
          position: absolute;
          top: 13px;
          left: 20px;
          right: 20px;
          height: 2px;
          background: rgba(255, 255, 255, 0.24);
          z-index: 0;
        }
        .speed-stop {
          position: relative;
          z-index: 1;
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: 6px;
          background: none;
          border: none;
          color: var(--text-muted);
          cursor: pointer;
          padding: 0;
          font-size: 0.74rem;
        }
        .speed-node {
          width: 18px;
          height: 18px;
          border-radius: 50%;
          background: #ffffff;
          border: 3px solid rgba(15, 28, 58, 0.9);
          transition: all 0.18s ease;
        }
        .speed-stop.active {
          color: #ffffff;
          font-weight: 600;
        }
        .speed-stop.active .speed-node {
          transform: scale(1.24);
          border-color: var(--mint);
          box-shadow: 0 0 12px var(--mint-glow);
        }

        /* Page 2: Star Laser */
        .star-stage {
          display: grid;
          grid-template-columns: 1fr 74px;
          align-items: center;
          gap: 10px;
          margin: 18px 0 26px;
        }
        .star-orb {
          position: relative;
          width: 214px;
          height: 214px;
          margin: 0 auto;
          border-radius: 50%;
          background: radial-gradient(circle at 50% 50%, rgba(16, 62, 46, 0.7), rgba(5, 13, 28, 0.95));
          border: 1px solid rgba(46, 229, 141, 0.28);
          box-shadow: 0 0 36px rgba(46, 229, 141, 0.16), inset 0 0 28px rgba(46, 229, 141, 0.14);
          overflow: hidden;
        }
        .star-field {
          position: absolute;
          inset: 0;
          background-image:
            radial-gradient(2px 2px at 24% 30%, #5eff9e, transparent),
            radial-gradient(2.5px 2.5px at 66% 24%, #5eff9e, transparent),
            radial-gradient(1.8px 1.8px at 48% 52%, #9effc2, transparent),
            radial-gradient(2.2px 2.2px at 76% 64%, #5eff9e, transparent),
            radial-gradient(1.6px 1.6px at 30% 72%, #5eff9e, transparent),
            radial-gradient(2px 2px at 56% 80%, #80ffb4, transparent),
            radial-gradient(1.5px 1.5px at 18% 54%, #5eff9e, transparent),
            radial-gradient(2.4px 2.4px at 40% 20%, #80ffb4, transparent),
            radial-gradient(1.8px 1.8px at 82% 42%, #5eff9e, transparent);
          transition: opacity 0.25s ease;
        }
        .star-field.breathe {
          animation: starBreathe 2.8s ease-in-out infinite;
        }
        @keyframes starBreathe {
          0%, 100% { opacity: 0.22; transform: scale(0.98); }
          50% { opacity: 1; transform: scale(1.02); }
        }

        /* Page 3: Music */
        .music-stage {
          display: grid;
          grid-template-columns: 1fr 78px;
          align-items: center;
          gap: 8px;
          margin: 10px 0 14px;
        }
        .music-halo {
          width: 196px;
          height: 196px;
          margin: 0 auto;
          border-radius: 50%;
          display: flex;
          align-items: center;
          justify-content: center;
          background:
            radial-gradient(circle, rgba(46, 229, 141, 0.35) 0%, rgba(0, 140, 255, 0.26) 44%, rgba(0, 110, 255, 0.1) 64%, transparent 72%);
          position: relative;
        }
        .music-halo::before, .music-halo::after {
          content: "";
          position: absolute;
          border-radius: 50%;
          border: 2px solid rgba(74, 188, 255, 0.28);
        }
        .music-halo::before { inset: 14px; }
        .music-halo::after { inset: 30px; border-color: rgba(46, 229, 141, 0.35); }
        .music-halo.playing::before {
          animation: ringPulse 2s ease-in-out infinite;
        }
        @keyframes ringPulse {
          0%, 100% { transform: scale(0.97); opacity: 0.5; }
          50% { transform: scale(1.04); opacity: 1; }
        }
        .music-core {
          width: 106px;
          height: 106px;
          border-radius: 50%;
          background: linear-gradient(145deg, #1b68ff, #00d49a);
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          box-shadow: 0 8px 24px rgba(0, 140, 255, 0.45);
          text-align: center;
          padding: 8px;
          color: #ffffff;
        }
        .music-core-icon {
          display: flex;
          align-items: center;
          justify-content: center;
          height: 40px;
        }
        .music-core-sub {
          font-size: 0.67rem;
          font-weight: 600;
          margin-top: 5px;
          color: rgba(255, 255, 255, 0.92);
          max-width: 92px;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }
        .dual-mode-col {
          display: flex;
          flex-direction: column;
          gap: 14px;
          align-items: flex-end;
        }
        .mode-capsule {
          display: inline-flex;
          background: rgba(255, 255, 255, 0.12);
          border-radius: 999px;
          padding: 3px;
          border: 1px solid rgba(255, 255, 255, 0.14);
        }
        .cap-opt {
          border: none;
          background: transparent;
          color: var(--text-muted);
          width: 32px;
          height: 26px;
          border-radius: 999px;
          cursor: pointer;
          display: flex;
          align-items: center;
          justify-content: center;
          padding: 0;
        }
        .cap-opt.active {
          background: #2b7bff;
          color: #ffffff;
          box-shadow: 0 0 10px rgba(43, 123, 255, 0.55);
        }
        .music-subtools {
          display: flex;
          justify-content: flex-end;
          gap: 12px;
          margin: 4px 6px 14px;
        }
        .mini-tool-btn {
          width: 34px;
          height: 34px;
          border-radius: 50%;
          border: 1px solid rgba(255, 255, 255, 0.24);
          background: rgba(255, 255, 255, 0.07);
          color: #e4eeff;
          cursor: pointer;
          display: flex;
          align-items: center;
          justify-content: center;
          padding: 0;
        }
        .mini-tool-btn:hover {
          border-color: var(--mint);
          color: var(--mint);
        }
        .transport-row {
          display: flex;
          align-items: center;
          justify-content: center;
          gap: 32px;
          margin-bottom: 18px;
        }
        .skip-btn {
          background: none;
          border: none;
          color: #e2ecff;
          cursor: pointer;
          padding: 6px;
          display: flex;
          align-items: center;
          justify-content: center;
        }
        .play-btn {
          width: 52px;
          height: 52px;
          border-radius: 50%;
          border: 1.5px solid rgba(255, 255, 255, 0.35);
          background: rgba(255, 255, 255, 0.08);
          color: #ffffff;
          cursor: pointer;
          display: flex;
          align-items: center;
          justify-content: center;
          transition: all 0.2s ease;
          padding: 0;
        }
        .play-btn.playing {
          background: var(--mint);
          border-color: var(--mint);
          color: #052616;
          box-shadow: 0 0 18px var(--mint-glow);
        }
        .vol-step-row {
          display: flex;
          justify-content: space-between;
          padding: 4px 36px 0;
        }
        .step-btn {
          background: none;
          border: none;
          color: #dce7ff;
          font-size: 1.35rem;
          font-weight: 500;
          cursor: pointer;
          padding: 2px 10px;
        }

        /* Page 4: Scene */
        .custom-scene-bar {
          display: flex;
          align-items: center;
          justify-content: space-between;
          background: rgba(8, 19, 44, 0.55);
          border: 1px solid rgba(255, 255, 255, 0.1);
          border-radius: 14px;
          padding: 10px 12px;
          margin-bottom: 10px;
        }
        .create-btn {
          background: rgba(46, 229, 141, 0.14);
          color: var(--mint);
          border: 1px solid rgba(46, 229, 141, 0.5);
          border-radius: 999px;
          padding: 4px 12px;
          font-size: 0.76rem;
          font-weight: 600;
          cursor: pointer;
        }
        .custom-chips {
          display: flex;
          gap: 8px;
          overflow-x: auto;
          padding-bottom: 6px;
          margin-bottom: 8px;
        }
        .custom-chip {
          flex: 0 0 auto;
          display: inline-flex;
          align-items: center;
          gap: 5px;
          padding: 5px 11px;
          border-radius: 999px;
          background: rgba(255, 255, 255, 0.09);
          border: 1px solid rgba(255, 255, 255, 0.16);
          color: #eaf1ff;
          font-size: 0.74rem;
          cursor: pointer;
        }
        .cat-tabs {
          display: flex;
          gap: 6px;
          overflow-x: auto;
          padding-bottom: 6px;
          margin-bottom: 10px;
        }
        .cat-pill {
          flex: 0 0 auto;
          border: none;
          background: transparent;
          color: var(--text-muted);
          font-size: 0.78rem;
          font-weight: 600;
          padding: 5px 12px;
          border-radius: 999px;
          cursor: pointer;
        }
        .cat-pill.active {
          background: var(--mint);
          color: #042414;
        }
        .scene-grid {
          display: grid;
          grid-template-columns: repeat(3, 1fr);
          gap: 12px 10px;
          max-height: 268px;
          overflow-y: auto;
          padding: 4px 2px 6px;
        }
        .scene-card {
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: 6px;
          background: none;
          border: none;
          color: #e6efff;
          cursor: pointer;
          padding: 4px;
        }
        .scene-disc {
          width: 58px;
          height: 58px;
          border-radius: 50%;
          display: flex;
          align-items: center;
          justify-content: center;
          color: #ffffff;
          filter: drop-shadow(0 1px 2px rgba(0, 0, 0, 0.35));
          border: 2px solid rgba(255, 255, 255, 0.24);
          box-shadow: 0 6px 14px rgba(0, 0, 0, 0.35);
          transition: transform 0.16s ease, box-shadow 0.16s ease;
        }
        .scene-disc svg {
          filter: drop-shadow(0 1px 3px rgba(0, 0, 0, 0.55));
        }
        .scene-card:hover .scene-disc {
          transform: translateY(-2px) scale(1.04);
        }
        .scene-card.active .scene-disc {
          border-color: var(--mint);
          box-shadow: 0 0 0 3px rgba(46, 229, 141, 0.35), 0 6px 16px rgba(0, 0, 0, 0.45);
        }
        .scene-card.active .scene-title {
          color: var(--mint);
          font-weight: 600;
        }
        .scene-title {
          font-size: 0.73rem;
          text-align: center;
          line-height: 1.15;
        }

        /* Persistent Vendor Bottom Dock (Sleep Timer | Master Power | Sound-Reactive Mic) */
        .bottom-dock {
          display: flex;
          align-items: center;
          justify-content: space-around;
          margin-top: 16px;
          padding-top: 14px;
          border-top: 1px solid rgba(255, 255, 255, 0.1);
        }
        .dock-btn {
          width: 44px;
          height: 44px;
          border-radius: 50%;
          border: 1.5px solid rgba(255, 255, 255, 0.25);
          background: rgba(255, 255, 255, 0.06);
          color: #dce7ff;
          cursor: pointer;
          display: flex;
          align-items: center;
          justify-content: center;
          transition: all 0.2s ease;
          padding: 0;
        }
        .dock-btn.power-main {
          width: 52px;
          height: 52px;
        }
        .dock-btn.active {
          background: var(--mint);
          border-color: var(--mint);
          color: #042414;
          box-shadow: 0 0 18px var(--mint-glow);
        }

        /* Bottom Sheet Modal */
        .modal-backdrop {
          display: none;
          position: absolute;
          inset: 0;
          background: rgba(2, 6, 18, 0.74);
          backdrop-filter: blur(5px);
          z-index: 20;
          align-items: flex-end;
        }
        .modal-backdrop.open {
          display: flex;
        }
        .sheet {
          width: 100%;
          background: linear-gradient(180deg, #102048 0%, #09132c 100%);
          border-top: 1px solid rgba(130, 180, 255, 0.28);
          border-radius: 22px 22px 0 0;
          padding: 16px 18px 18px;
          max-height: 82%;
          overflow-y: auto;
        }
        .sheet-head {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 12px;
        }
        .sheet-title {
          font-size: 0.95rem;
          font-weight: 600;
        }
        .sheet-close {
          background: none;
          border: none;
          color: var(--text-muted);
          cursor: pointer;
          display: flex;
          align-items: center;
          justify-content: center;
          padding: 4px;
        }
        .option-list {
          display: grid;
          grid-template-columns: repeat(2, 1fr);
          gap: 8px;
        }
        .opt-btn {
          display: flex;
          align-items: center;
          gap: 8px;
          padding: 9px 11px;
          border-radius: 12px;
          border: 1px solid rgba(255, 255, 255, 0.14);
          background: rgba(255, 255, 255, 0.05);
          color: #ebf2ff;
          font-size: 0.78rem;
          cursor: pointer;
          text-align: left;
        }
        .opt-btn.active {
          border-color: var(--mint);
          background: rgba(46, 229, 141, 0.18);
          color: var(--mint);
          font-weight: 600;
        }
        .timer-grid {
          display: grid;
          grid-template-columns: repeat(3, 1fr);
          gap: 8px;
          margin-bottom: 12px;
        }
        .action-btn {
          width: 100%;
          padding: 10px;
          border-radius: 12px;
          border: none;
          font-weight: 600;
          font-size: 0.82rem;
          cursor: pointer;
          margin-top: 8px;
        }
        .action-btn.primary {
          background: var(--mint);
          color: #042414;
        }
        .action-btn.danger {
          background: rgba(255, 82, 82, 0.18);
          color: #ff8a80;
          border: 1px solid rgba(255, 82, 82, 0.38);
        }
        .color-stops-row {
          display: flex;
          gap: 8px;
          flex-wrap: wrap;
          align-items: center;
          margin: 8px 0 12px;
        }
        .color-stop-wrap {
          display: flex;
          align-items: center;
          gap: 2px;
        }
        input[type="color"] {
          width: 34px;
          height: 34px;
          border: none;
          border-radius: 50%;
          background: none;
          cursor: pointer;
          padding: 0;
        }
        .field-input {
          width: 100%;
          box-sizing: border-box;
          padding: 8px 10px;
          border-radius: 10px;
          border: 1px solid rgba(255, 255, 255, 0.2);
          background: rgba(0, 0, 0, 0.25);
          color: #ffffff;
          font-size: 0.82rem;
          margin-bottom: 10px;
        }

        .toast {
          position: absolute;
          bottom: 78px;
          left: 50%;
          transform: translateX(-50%) translateY(10px);
          background: rgba(6, 14, 32, 0.92);
          border: 1px solid rgba(46, 229, 141, 0.45);
          color: #eef5ff;
          font-size: 0.76rem;
          padding: 6px 14px;
          border-radius: 999px;
          opacity: 0;
          pointer-events: none;
          transition: all 0.2s ease;
          z-index: 30;
          white-space: nowrap;
        }
        .toast.visible {
          opacity: 1;
          transform: translateX(-50%) translateY(0);
        }
      </style>

      <ha-card class="card-shell" id="cardShell">
        <!-- Top Header -->
        <div class="topbar">
          <div class="title-wrap">
            <div class="device-title" id="deviceTitle">Mini Dinosaur Egg</div>
            <div class="status-row">
              <span class="conn-dot" id="connDot"></span>
              <span id="connText">BLE Proxy Connected</span>
            </div>
          </div>
          <div class="topbar-actions">
            <button class="timer-pill" id="timerBadge" title="Sleep Timer Remaining">
              ${svgIcon("timer", 14)} <span id="timerBadgeText">0m</span>
            </button>
            <button class="preset-pill" id="btnPresets" title="Save or Recall Stored Device Presets">
              ${svgIcon("bookmark", 14)} <span class="preset-pill-text" id="presetsBtnText">Presets</span>
            </button>
          </div>
        </div>

        <!-- Active Page Name, Vendor 4-Pill Dots & Direct Tab Bar -->
        <div class="page-header">
          <div class="page-name" id="pageName">Ocean Wave</div>
          <div class="indicator-dots" id="indicatorDots">
            ${PAGES.map((_, i) => `<span class="dot-pill" data-page="${i}"></span>`).join("")}
          </div>
          <div class="tab-bar" id="tabBar">
            ${PAGES.map((name, i) => `<button class="tab-btn" data-page="${i}">${name}</button>`).join("")}
          </div>
        </div>

        <!-- One-Tap Saved Preset Bar (shown once at least 1 preset is saved) -->
        <div class="saved-strip" id="savedPresetsStrip"></div>

        <!-- Main 4-Tab Viewport -->
        <div class="viewport" id="viewport">
          <!-- TAB 0: OCEAN WAVE -->
          <div class="page" data-page-panel="0">
            <div class="wheel-stage">
              <div class="wheel-box" id="wheelBox">
                <div class="hue-ring" id="hueRing"></div>
                <div class="wheel-center" id="wheelCenter">
                  <svg viewBox="0 0 64 64" stroke-width="2.5" stroke-linecap="round">
                    <path d="M12 38 H52" />
                    <path d="M20 38 A12 12 0 0 1 44 38" />
                    <path d="M32 18 V22 M19 23 L22 26 M45 23 L42 26 M14 31 L18 32 M50 31 L46 32" />
                    <path d="M16 45 Q24 41 32 45 T48 45" />
                  </svg>
                </div>
                <div class="wheel-thumb" id="wheelThumb"></div>
              </div>

              <div class="side-toggles">
                <button class="subpower-btn" id="btnOceanPower" title="Ocean Wave Power">${svgIcon("power", 20)}</button>
                <div class="toggle-item">
                  <button class="pill-switch" id="swWhite"></button>
                  <span class="toggle-label">White</span>
                </div>
                <div class="toggle-item">
                  <button class="pill-switch" id="swColour"></button>
                  <span class="toggle-label">Colour</span>
                </div>
                <div class="toggle-item">
                  <button class="pill-switch" id="swOceanBreathe"></button>
                  <span class="toggle-label">Breathe</span>
                </div>
              </div>
            </div>

            <div class="dual-row" id="dualRow">
              ${DUAL_CHIPS.map(
                (c) =>
                  `<button class="dual-chip" data-dual="${c.id}" data-effect="${c.effect}" style="background:${c.bg}">${c.label}</button>`
              ).join("")}
            </div>

            <div class="slider-group">
              <div class="slider-row" id="rowWhiteBri">
                <span class="slider-icon" title="White Brightness">${svgIcon("whiteBri", 21)}</span>
                <input type="range" id="slWhiteBri" min="1" max="100" value="100" />
                <span class="slider-val" id="valWhiteBri">100%</span>
              </div>
              <div class="slider-row" id="rowRgbBri">
                <span class="slider-icon" title="Colour Brightness">${svgIcon("rgbBri", 21)}</span>
                <input type="range" id="slRgbBri" min="1" max="100" value="100" />
                <span class="slider-val" id="valRgbBri">100%</span>
              </div>
              <div class="slider-row" id="rowRgbSat">
                <span class="slider-icon" title="Colour Saturation">${svgIcon("saturation", 19)}</span>
                <input type="range" id="slRgbSat" min="1" max="100" value="100" />
                <span class="slider-val" id="valRgbSat">100%</span>
              </div>
            </div>

            <div class="speed-row">
              <span class="slider-icon" title="Ocean Wave Rotation Speed">${svgIcon("waves", 20)}</span>
              <div class="speed-track" id="speedTrack">
                ${WAVE_SPEEDS.map(
                  (label, idx) => `
                  <button class="speed-stop" data-speed="${idx}">
                    <span class="speed-node"></span>
                    <span>${label}</span>
                  </button>`
                ).join("")}
              </div>
            </div>
          </div>

          <!-- TAB 1: STAR -->
          <div class="page" data-page-panel="1">
            <div class="star-stage">
              <div class="star-orb">
                <div class="star-field" id="starField"></div>
              </div>
              <div class="side-toggles">
                <button class="subpower-btn" id="btnStarPower" title="Star Laser Power">${svgIcon("power", 20)}</button>
                <div class="toggle-item">
                  <button class="pill-switch" id="swStarBreathe"></button>
                  <span class="toggle-label">Breathe</span>
                </div>
              </div>
            </div>

            <div class="slider-group" style="margin-top: 28px;">
              <div class="slider-row" id="rowStarBri">
                <span class="slider-icon" title="Star Laser Brightness">${svgIcon("sparkles", 20)}</span>
                <input type="range" id="slStarBri" min="1" max="100" value="100" />
                <span class="slider-val" id="valStarBri">100%</span>
              </div>
            </div>
          </div>

          <!-- TAB 2: MUSIC -->
          <div class="page" data-page-panel="2">
            <div class="music-stage">
              <div class="music-halo" id="musicHalo">
                <div class="music-core" id="musicCore">
                  <div class="music-core-icon" id="musicCoreIcon">${svgIcon("musicNote", 38)}</div>
                  <div class="music-core-sub" id="musicCoreSub">Bluetooth</div>
                </div>
              </div>
              <div class="dual-mode-col">
                <div class="mode-capsule" title="Audio Source: Bluetooth vs Built-in White Noise">
                  <button class="cap-opt" id="btnSrcBt" title="Bluetooth Speaker">${svgIcon("bluetooth", 16)}</button>
                  <button class="cap-opt" id="btnSrcWn" title="Built-in White Noise">${svgIcon("speaker", 16)}</button>
                </div>
                <div class="mode-capsule" title="Loop Mode: Single Repeat vs All Loop">
                  <button class="cap-opt" id="btnLoopOne" title="Single Track Repeat">${svgIcon("repeatOne", 16)}</button>
                  <button class="cap-opt" id="btnLoopAll" title="All Tracks Loop">${svgIcon("repeatAll", 16)}</button>
                </div>
              </div>
            </div>

            <div class="music-subtools">
              <button class="mini-tool-btn" id="btnOpenTracks" title="White Noise / Lullaby Tracks">${svgIcon("playlist", 17)}</button>
              <button class="mini-tool-btn" id="btnOpenSens" title="Microphone Sensitivity">${svgIcon("headphones", 17)}</button>
              <button class="mini-tool-btn" id="btnOpenRhythm" title="Sound-Reactive Rhythm Scenes">${svgIcon("equalizer", 17)}</button>
            </div>

            <div class="transport-row">
              <button class="skip-btn" id="btnPrev" title="Previous Track">${svgIcon("prev", 22)}</button>
              <button class="play-btn" id="btnPlayPause" title="Play / Pause" data-icon="play">${svgIcon("play", 24)}</button>
              <button class="skip-btn" id="btnNext" title="Next Track">${svgIcon("next", 22)}</button>
            </div>

            <div class="slider-row">
              <span class="slider-icon" title="Speaker Volume">${svgIcon("volumeLow", 20)}</span>
              <input type="range" id="slVolume" min="0" max="30" value="18" />
              <span class="slider-val" id="valVolume">18</span>
            </div>
            <div class="vol-step-row">
              <button class="step-btn" id="btnVolDown" aria-label="Volume Down">-</button>
              <button class="step-btn" id="btnVolUp" aria-label="Volume Up">+</button>
            </div>
          </div>

          <!-- TAB 3: SCENE -->
          <div class="page" data-page-panel="3">
            <div class="custom-scene-bar">
              <span style="font-size:0.84rem;font-weight:600;">Custom Scene</span>
              <button class="create-btn" id="btnOpenCustom">+ Create</button>
            </div>
            <div class="custom-chips" id="customSceneChips"></div>

            <div style="font-size:0.82rem;font-weight:600;margin:4px 0 8px;">Recommend Scene</div>
            <div class="cat-tabs" id="catTabs">
              ${Object.keys(SCENE_CATALOG)
                .map((cat) => `<button class="cat-pill" data-cat="${cat}">${cat}</button>`)
                .join("")}
            </div>
            <div class="scene-grid" id="sceneGrid"></div>
          </div>
        </div>

        <!-- Persistent Bottom Bar (matching Smart Night Light app) -->
        <div class="bottom-dock">
          <button class="dock-btn" id="btnDockTimer" title="Countdown Sleep Timer">${svgIcon("timer", 20)}</button>
          <button class="dock-btn power-main" id="btnDockPower" title="Master Power">${svgIcon("power", 24)}</button>
          <button class="dock-btn" id="btnDockMic" title="Sound-Reactive Microphone Mode">${svgIcon("mic", 20)}</button>
        </div>

        <!-- Popup Bottom Sheet -->
        <div class="modal-backdrop" id="modalBackdrop">
          <div class="sheet" id="modalSheet"></div>
        </div>

        <div class="toast" id="toast"></div>
      </ha-card>
    `;

    this._bindEvents();
    this._renderSceneGrid();
    this._renderCustomChips();
  }

  _bindEvents() {
    const root = this.shadowRoot;

    root.querySelectorAll("[data-page]").forEach((el) => {
      el.addEventListener("click", () => {
        this._activePage = Number(el.dataset.page);
        this._syncUI();
      });
    });

    const vp = root.getElementById("viewport");
    let touchStartX = null;
    let touchStartY = null;
    vp.addEventListener(
      "touchstart",
      (e) => {
        const tag = (e.target && e.target.tagName) || "";
        if (tag === "INPUT" || e.target.id === "hueRing") {
          touchStartX = null;
          return;
        }
        touchStartX = e.touches[0].clientX;
        touchStartY = e.touches[0].clientY;
      },
      { passive: true }
    );
    vp.addEventListener(
      "touchend",
      (e) => {
        if (touchStartX === null) return;
        const dx = e.changedTouches[0].clientX - touchStartX;
        const dy = e.changedTouches[0].clientY - touchStartY;
        if (Math.abs(dx) > 58 && Math.abs(dx) > Math.abs(dy) * 1.4) {
          this._activePage =
            dx < 0
              ? Math.min(3, this._activePage + 1)
              : Math.max(0, this._activePage - 1);
          this._syncUI();
        }
        touchStartX = null;
      },
      { passive: true }
    );

    const wheelBox = root.getElementById("wheelBox");
    const handleWheelPointer = (clientX, clientY, commit = false) => {
      const rect = wheelBox.getBoundingClientRect();
      const cx = rect.left + rect.width / 2;
      const cy = rect.top + rect.height / 2;
      const dx = clientX - cx;
      const dy = clientY - cy;
      const dist = Math.hypot(dx, dy);
      const rOuter = rect.width / 2;
      if (!this._draggingWheel && (dist < rOuter * 0.42 || dist > rOuter * 1.08)) {
        return false;
      }
      let deg = (Math.atan2(dy, dx) * 180) / Math.PI + 90;
      if (deg < 0) deg += 360;
      this._wheelHue = Math.round(deg) % 360;
      const [r, g, b] = hslToRgb(this._wheelHue, 1, 0.5);
      this._positionWheelThumb(this._wheelHue, [r, g, b]);

      const sendColor = () =>
        this._callEntityService("light", "turn_on", "ocean_wave", {
          rgb_color: [r, g, b],
        });
      if (commit) sendColor();
      else this._throttled("wheel", 110, sendColor);
      return true;
    };

    wheelBox.addEventListener("pointerdown", (e) => {
      if (handleWheelPointer(e.clientX, e.clientY, false)) {
        this._draggingWheel = true;
        wheelBox.setPointerCapture(e.pointerId);
      }
    });
    wheelBox.addEventListener("pointermove", (e) => {
      if (this._draggingWheel) handleWheelPointer(e.clientX, e.clientY, false);
    });
    const endWheel = (e) => {
      if (this._draggingWheel) {
        handleWheelPointer(e.clientX, e.clientY, true);
        this._draggingWheel = false;
      }
    };
    wheelBox.addEventListener("pointerup", endWheel);
    wheelBox.addEventListener("pointercancel", () => {
      this._draggingWheel = false;
    });

    root.getElementById("btnOceanPower").addEventListener("click", () => {
      const { state } = this._resolveDevice();
      const next = !(state.master_power && state.ocean_power);
      this._callEntityService(
        "switch",
        next ? "turn_on" : "turn_off",
        "ocean_power"
      );
    });

    root.getElementById("swWhite").addEventListener("click", () => {
      const { state } = this._resolveDevice();
      if (state.white_switch && !state.rgb_switch) {
        this._showToast("At least one Ocean Wave channel must remain on");
        return;
      }
      this._callEntityService(
        "switch",
        state.white_switch ? "turn_off" : "turn_on",
        "white_channel"
      );
    });

    root.getElementById("swColour").addEventListener("click", () => {
      const { state } = this._resolveDevice();
      if (state.rgb_switch && !state.white_switch) {
        this._showToast("At least one Ocean Wave channel must remain on");
        return;
      }
      this._callEntityService(
        "switch",
        state.rgb_switch ? "turn_off" : "turn_on",
        "colour_channel"
      );
    });

    root.getElementById("swOceanBreathe").addEventListener("click", () => {
      const { state } = this._resolveDevice();
      this._callEntityService(
        "switch",
        state.ocean_breathe ? "turn_off" : "turn_on",
        "ocean_breathe"
      );
    });

    root.querySelectorAll("[data-dual]").forEach((btn) => {
      btn.addEventListener("click", () => {
        this._callDomainService("set_dual_color", { preset: btn.dataset.dual });
      });
    });

    const bindSlider = (inputId, valId, suffix, numberKey) => {
      const input = root.getElementById(inputId);
      const valEl = root.getElementById(valId);
      input.addEventListener("pointerdown", () => {
        this._draggingSlider = inputId;
      });
      input.addEventListener("input", () => {
        valEl.textContent = `${input.value}${suffix}`;
        this._throttled(numberKey, 120, () => {
          this._callEntityService("number", "set_value", numberKey, {
            value: Number(input.value),
          });
        });
      });
      input.addEventListener("change", () => {
        this._draggingSlider = null;
        valEl.textContent = `${input.value}${suffix}`;
        this._callEntityService("number", "set_value", numberKey, {
          value: Number(input.value),
        });
      });
    };

    bindSlider("slWhiteBri", "valWhiteBri", "%", "white_brightness");
    bindSlider("slRgbBri", "valRgbBri", "%", "colour_brightness");
    bindSlider("slRgbSat", "valRgbSat", "%", "colour_saturation");
    bindSlider("slStarBri", "valStarBri", "%", "star_brightness");
    bindSlider("slVolume", "valVolume", "", "volume");

    root.querySelectorAll("[data-speed]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const idx = Number(btn.dataset.speed);
        this._callEntityService("select", "select_option", "wave_speed", {
          option: WAVE_SPEEDS[idx],
        });
      });
    });

    root.getElementById("btnStarPower").addEventListener("click", () => {
      const { state } = this._resolveDevice();
      const on = state.master_power && state.laser_switch;
      this._callEntityService(
        "light",
        on ? "turn_off" : "turn_on",
        "star_laser"
      );
    });
    root.getElementById("swStarBreathe").addEventListener("click", () => {
      const { state } = this._resolveDevice();
      this._callEntityService(
        "switch",
        state.star_breathe ? "turn_off" : "turn_on",
        "star_breathe"
      );
    });

    root.getElementById("btnSrcBt").addEventListener("click", () => {
      this._callEntityService("select", "select_option", "audio_source", {
        option: "Bluetooth",
      });
    });
    root.getElementById("btnSrcWn").addEventListener("click", () => {
      this._callEntityService("select", "select_option", "audio_source", {
        option: "White Noise",
      });
    });
    root.getElementById("btnLoopOne").addEventListener("click", () => {
      this._callEntityService("select", "select_option", "loop_mode", {
        option: "Single Repeat",
      });
    });
    root.getElementById("btnLoopAll").addEventListener("click", () => {
      this._callEntityService("select", "select_option", "loop_mode", {
        option: "All Loop",
      });
    });

    root.getElementById("btnPrev").addEventListener("click", () =>
      this._callEntityService("button", "press", "previous_track")
    );
    root.getElementById("btnPlayPause").addEventListener("click", () =>
      this._callEntityService("button", "press", "play_pause")
    );
    root.getElementById("btnNext").addEventListener("click", () =>
      this._callEntityService("button", "press", "next_track")
    );
    root.getElementById("btnVolDown").addEventListener("click", () => {
      const { state } = this._resolveDevice();
      this._callEntityService("number", "set_value", "volume", {
        value: Math.max(0, state.volume - 1),
      });
    });
    root.getElementById("btnVolUp").addEventListener("click", () => {
      const { state } = this._resolveDevice();
      this._callEntityService("number", "set_value", "volume", {
        value: Math.min(30, state.volume + 1),
      });
    });

    root.getElementById("btnOpenTracks").addEventListener("click", () =>
      this._openModal("tracks")
    );
    root.getElementById("btnOpenSens").addEventListener("click", () =>
      this._openModal("sensitivity")
    );
    root.getElementById("btnOpenRhythm").addEventListener("click", () =>
      this._openModal("rhythm")
    );
    root.getElementById("btnOpenCustom").addEventListener("click", () =>
      this._openModal("custom_scene")
    );
    root.getElementById("btnDockTimer").addEventListener("click", () =>
      this._openModal("timer")
    );
    root.getElementById("timerBadge").addEventListener("click", () =>
      this._openModal("timer")
    );
    root.getElementById("btnPresets").addEventListener("click", () =>
      this._openModal("presets")
    );

    root.querySelectorAll("[data-cat]").forEach((btn) => {
      btn.addEventListener("click", () => {
        this._sceneCategory = btn.dataset.cat;
        this._renderSceneGrid();
        this._syncUI();
      });
    });

    root.getElementById("btnDockPower").addEventListener("click", () => {
      const { state } = this._resolveDevice();
      this._callEntityService(
        "switch",
        state.master_power ? "turn_off" : "turn_on",
        "master_power"
      );
    });
    root.getElementById("btnDockMic").addEventListener("click", () => {
      const { state } = this._resolveDevice();
      this._callEntityService(
        "switch",
        state.sound_reactive ? "turn_off" : "turn_on",
        "sound_reactive"
      );
    });

    root.getElementById("modalBackdrop").addEventListener("click", (e) => {
      if (e.target.id === "modalBackdrop") this._closeModal();
    });
  }

  _positionWheelThumb(hueDeg, rgb) {
    const thumb = this.shadowRoot.getElementById("wheelThumb");
    if (!thumb) return;
    const rad = ((hueDeg - 90) * Math.PI) / 180;
    const radiusPct = 36.5;
    const xPct = 50 + radiusPct * Math.cos(rad);
    const yPct = 50 + radiusPct * Math.sin(rad);
    thumb.style.left = `${xPct}%`;
    thumb.style.top = `${yPct}%`;
    thumb.style.background = `rgb(${rgb[0]}, ${rgb[1]}, ${rgb[2]})`;
  }

  _renderSceneGrid() {
    const grid = this.shadowRoot.getElementById("sceneGrid");
    if (!grid) return;
    const items = SCENE_CATALOG[this._sceneCategory] || [];
    const { state } = this._resolveDevice();
    grid.innerHTML = items
      .map(
        (sc) => `
        <button class="scene-card ${state.active_effect === sc.key ? "active" : ""}" data-scene-key="${sc.key}">
          <span class="scene-disc" style="background:${sc.grad}">${svgIcon(sc.icon, 24)}</span>
          <span class="scene-title">${sc.name}</span>
        </button>`
      )
      .join("");
    grid.querySelectorAll("[data-scene-key]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const scene = btn.dataset.sceneKey;
        this._callDomainService("set_preset_scene", { scene });
      });
    });
  }

  _renderCustomChips() {
    const wrap = this.shadowRoot.getElementById("customSceneChips");
    if (!wrap) return;
    wrap.innerHTML = this._customScenes
      .map(
        (cs, idx) =>
          `<button class="custom-chip" data-cs-idx="${idx}">${svgIcon("sparkles", 13)} <span>${this._escapeHtml(cs.name)}</span></button>`
      )
      .join("");
    wrap.querySelectorAll("[data-cs-idx]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const cs = this._customScenes[Number(btn.dataset.csIdx)];
        if (!cs) return;
        this._callDomainService("set_custom_scene", {
          colors: cs.colors,
          color_action: cs.color_action,
          change_rate: cs.change_rate,
          wave_speed: cs.wave_speed,
          laser_enabled: cs.laser_enabled,
          laser_brightness: cs.laser_brightness,
          laser_breathe: cs.laser_breathe,
          white_enabled: cs.white_enabled,
        });
        this._showToast(`Activated "${cs.name}"`);
      });
    });
  }

  _openModal(kind) {
    this._activeModal = kind;
    const backdrop = this.shadowRoot.getElementById("modalBackdrop");
    const sheet = this.shadowRoot.getElementById("modalSheet");
    const { state } = this._resolveDevice();

    if (kind === "tracks") {
      const { entitiesByKey } = this._resolveDevice();
      const wnEid = entitiesByKey.white_noise_track;
      const wnObj = wnEid && this._hass && this._hass.states && this._hass.states[wnEid];
      const backendOpts =
        (wnObj && wnObj.attributes && Array.isArray(wnObj.attributes.options) && wnObj.attributes.options) || [];
      sheet.innerHTML = `
        <div class="sheet-head">
          <span class="sheet-title">Built-in White Noise Sounds</span>
          <button class="sheet-close" id="sheetClose">${svgIcon("close", 18)}</button>
        </div>
        <div class="option-list">
          ${WHITE_NOISE_TRACKS.map(
            (t) => `
            <button class="opt-btn ${state.white_noise_mode && state.white_noise_track === t.idx ? "active" : ""}" data-track-idx="${t.idx}">
              ${svgIcon(t.icon, 17)}
              <span>${t.label}</span>
            </button>`
          ).join("")}
        </div>
      `;
      sheet.querySelectorAll("[data-track-idx]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const idx = Number(btn.dataset.trackIdx);
          const tr = WHITE_NOISE_TRACKS[idx] || WHITE_NOISE_TRACKS[0];
          const option = backendOpts[idx] || tr.option;
          this._callEntityService(
            "select",
            "select_option",
            "white_noise_track",
            { option }
          );
          this._closeModal();
        });
      });
    } else if (kind === "sensitivity") {
      sheet.innerHTML = `
        <div class="sheet-head">
          <span class="sheet-title">Microphone Sensitivity</span>
          <button class="sheet-close" id="sheetClose">${svgIcon("close", 18)}</button>
        </div>
        <div class="slider-row" style="margin: 14px 0 8px;">
          <span class="slider-icon">${svgIcon("mic", 19)}</span>
          <input type="range" id="slModalSens" min="0" max="100" value="${state.mic_sensitivity}" />
          <span class="slider-val" id="valModalSens">${state.mic_sensitivity}%</span>
        </div>
      `;
      const sl = sheet.querySelector("#slModalSens");
      const vl = sheet.querySelector("#valModalSens");
      sl.addEventListener("input", () => {
        vl.textContent = `${sl.value}%`;
        this._throttled("mic_sensitivity", 120, () =>
          this._callEntityService("number", "set_value", "mic_sensitivity", {
            value: Number(sl.value),
          })
        );
      });
      sl.addEventListener("change", () => {
        this._callEntityService("number", "set_value", "mic_sensitivity", {
          value: Number(sl.value),
        });
      });
    } else if (kind === "rhythm") {
      sheet.innerHTML = `
        <div class="sheet-head">
          <span class="sheet-title">Sound-Reactive Rhythm Scene</span>
          <button class="sheet-close" id="sheetClose">${svgIcon("close", 18)}</button>
        </div>
        <div class="option-list">
          ${RHYTHM_SCENES.map(
            (rs) => `
            <button class="opt-btn ${state.rhythm_scene === rs.idx ? "active" : ""}" data-rhythm-opt="${rs.option}">
              ${svgIcon(rs.icon, 17)}
              <span>${rs.option}</span>
            </button>`
          ).join("")}
        </div>
      `;
      sheet.querySelectorAll("[data-rhythm-opt]").forEach((btn) => {
        btn.addEventListener("click", () => {
          this._callEntityService("select", "select_option", "rhythm_scene", {
            option: btn.dataset.rhythmOpt,
          });
          this._closeModal();
        });
      });
    } else if (kind === "timer") {
      const rem = state.sleep_timer_remaining_minutes;
      const presets = [
        { label: "15 min", mins: 15 },
        { label: "30 min", mins: 30 },
        { label: "1 hour", mins: 60 },
        { label: "2 hours", mins: 120 },
        { label: "3 hours", mins: 180 },
        { label: "4 hours", mins: 240 },
      ];
      sheet.innerHTML = `
        <div class="sheet-head">
          <span class="sheet-title">Countdown Sleep Timer (Max 4h)</span>
          <button class="sheet-close" id="sheetClose">${svgIcon("close", 18)}</button>
        </div>
        <div class="timer-grid">
          ${presets
            .map(
              (p) =>
                `<button class="opt-btn ${rem === p.mins ? "active" : ""}" data-timer-mins="${p.mins}" style="justify-content:center;">${p.label}</button>`
            )
            .join("")}
        </div>
        <div class="slider-row" style="margin: 10px 0;">
          <span class="slider-icon">${svgIcon("timer", 19)}</span>
          <input type="range" id="slModalTimer" min="5" max="240" step="5" value="${rem > 0 ? rem : 60}" />
          <span class="slider-val" id="valModalTimer">${rem > 0 ? rem : 60}m</span>
        </div>
        <button class="action-btn primary" id="btnApplyTimer">Set Countdown Timer</button>
        <button class="action-btn danger" id="btnCancelTimer">Cancel Active Timer</button>
      `;
      const sl = sheet.querySelector("#slModalTimer");
      const vl = sheet.querySelector("#valModalTimer");
      sl.addEventListener("input", () => {
        vl.textContent = `${sl.value}m`;
      });
      sheet.querySelectorAll("[data-timer-mins]").forEach((btn) => {
        btn.addEventListener("click", () => {
          this._callEntityService("number", "set_value", "sleep_timer", {
            value: Number(btn.dataset.timerMins),
          });
          this._closeModal();
        });
      });
      sheet.querySelector("#btnApplyTimer").addEventListener("click", () => {
        this._callEntityService("number", "set_value", "sleep_timer", {
          value: Number(sl.value),
        });
        this._closeModal();
      });
      sheet.querySelector("#btnCancelTimer").addEventListener("click", () => {
        this._callEntityService("button", "press", "cancel_sleep_timer");
        this._closeModal();
      });
    } else if (kind === "custom_scene") {
      this._renderCustomSceneModal(sheet);
    } else if (kind === "presets") {
      this._renderPresetsModal(sheet);
    }

    const closeBtn = sheet.querySelector("#sheetClose");
    if (closeBtn) closeBtn.addEventListener("click", () => this._closeModal());
    backdrop.classList.add("open");
  }

  _renderCustomSceneModal(sheet) {
    const d = this._draftScene;
    sheet.innerHTML = `
      <div class="sheet-head">
        <span class="sheet-title">Create Custom Scene (Up to 8 Colors)</span>
        <button class="sheet-close" id="sheetClose">${svgIcon("close", 18)}</button>
      </div>
      <input class="field-input" id="csName" maxlength="64" placeholder="Scene Name" value="${this._escapeHtml(d.name)}" />
      <div style="font-size:0.76rem;color:var(--text-muted);">Color Stops (${d.colors.length}/8):</div>
      <div class="color-stops-row" id="csStops">
        ${d.colors
          .map(
            (hex, i) => `
          <span class="color-stop-wrap">
            <input type="color" data-stop-idx="${i}" value="${sanitizeHexColor(hex)}" />
          </span>`
          )
          .join("")}
        ${d.colors.length < 8 ? `<button class="opt-btn" id="csAddStop" style="padding:5px 10px;">+ Color</button>` : ""}
        ${d.colors.length > 1 ? `<button class="opt-btn" id="csRemStop" style="padding:5px 10px;">- Remove</button>` : ""}
      </div>
      <div class="timer-grid">
        ${["Static", "Flash", "Breathe"]
          .map(
            (m, idx) =>
              `<button class="opt-btn ${d.color_action === idx ? "active" : ""}" data-cs-act="${idx}" style="justify-content:center;">${m}</button>`
          )
          .join("")}
      </div>
      <div class="slider-row" style="margin: 8px 0;">
        <span class="slider-icon" title="Transition Speed">${svgIcon("bolt", 19)}</span>
        <input type="range" id="csRate" min="1" max="100" value="${d.change_rate}" />
        <span class="slider-val" id="csRateVal">${d.change_rate}%</span>
      </div>
      <button class="action-btn primary" id="csSaveRun">Save & Activate Custom Scene</button>
    `;

    sheet.querySelector("#sheetClose").addEventListener("click", () =>
      this._closeModal()
    );
    sheet.querySelector("#csName").addEventListener("input", (e) => {
      d.name = e.target.value;
    });
    sheet.querySelectorAll("[data-stop-idx]").forEach((inp) => {
      inp.addEventListener("input", () => {
        d.colors[Number(inp.dataset.stopIdx)] = inp.value;
      });
    });
    const addBtn = sheet.querySelector("#csAddStop");
    if (addBtn) {
      addBtn.addEventListener("click", () => {
        d.colors.push("#00e5ff");
        this._renderCustomSceneModal(sheet);
      });
    }
    const remBtn = sheet.querySelector("#csRemStop");
    if (remBtn) {
      remBtn.addEventListener("click", () => {
        d.colors.pop();
        this._renderCustomSceneModal(sheet);
      });
    }
    sheet.querySelectorAll("[data-cs-act]").forEach((btn) => {
      btn.addEventListener("click", () => {
        d.color_action = Number(btn.dataset.csAct);
        this._renderCustomSceneModal(sheet);
      });
    }
    );
    const rate = sheet.querySelector("#csRate");
    const rateVal = sheet.querySelector("#csRateVal");
    rate.addEventListener("input", () => {
      d.change_rate = Number(rate.value);
      rateVal.textContent = `${rate.value}%`;
    });
    sheet.querySelector("#csSaveRun").addEventListener("click", () => {
      const saved = {
        ...d,
        name: (d.name || "Custom Scene").trim().slice(0, 64) || "Custom Scene",
        colors: d.colors.slice(0, 8).map((c) => sanitizeHexColor(c)),
      };
      const existingIdx = this._customScenes.findIndex(
        (s) => s.name.toLowerCase() === saved.name.toLowerCase()
      );
      if (existingIdx >= 0) this._customScenes[existingIdx] = saved;
      else if (this._customScenes.length < 8) this._customScenes.push(saved);
      else this._customScenes[this._customScenes.length - 1] = saved;
      this._saveCustomScenes();
      this._renderCustomChips();
      this._callDomainService("set_custom_scene", {
        colors: saved.colors,
        color_action: saved.color_action,
        change_rate: saved.change_rate,
        wave_speed: saved.wave_speed,
        laser_enabled: saved.laser_enabled,
        laser_brightness: saved.laser_brightness,
        laser_breathe: saved.laser_breathe,
        white_enabled: saved.white_enabled,
      });
      this._closeModal();
    });
  }

  _escapeHtml(str) {
    return escapeHtml(str);
  }

  _renderSavedPresetsStrip(state) {
    const strip = this.shadowRoot.getElementById("savedPresetsStrip");
    if (!strip) return;
    const names = state.saved_presets || [];
    const sig = `${names.join("\u0001")}::${state.active_saved_preset || ""}`;
    if (this._lastSavedPresetsSig === sig) return;
    this._lastSavedPresetsSig = sig;

    strip.classList.toggle("has-items", names.length > 0);
    if (!names.length) {
      strip.innerHTML = "";
      return;
    }
    strip.innerHTML =
      names
        .map((n) => {
          const isAct = state.active_saved_preset === n;
          return `<button class="saved-chip ${isAct ? "active" : ""}" data-preset-activate="${this._escapeHtml(n)}">${svgIcon(isAct ? "check" : "bookmark", 12)} <span>${this._escapeHtml(n)}</span></button>`;
        })
        .join("") +
      `<button class="saved-chip save-new" id="btnStripSaveNew" title="Save Current Setup">${svgIcon("plus", 12)} <span>Save</span></button>`;

    strip.querySelectorAll("[data-preset-activate]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const name = btn.dataset.presetActivate;
        this._callDomainService("activate_preset", { name });
        this._showToast(`Recalling "${name}"...`);
      });
    });
    const saveNew = strip.querySelector("#btnStripSaveNew");
    if (saveNew) {
      saveNew.addEventListener("click", () => this._openModal("presets"));
    }
  }

  _renderPresetsModal(sheet) {
    const { state } = this._resolveDevice();
    const dp = this._draftPreset;
    const names = state.saved_presets || [];
    const exampleName = state.active_saved_preset || names[0] || "Bedtime";

    sheet.innerHTML = `
      <div class="sheet-head">
        <span class="sheet-title">Saved Presets & Automation Setup</span>
        <button class="sheet-close" id="sheetClose">${svgIcon("close", 18)}</button>
      </div>

      <div class="preset-save-card">
        <p class="preset-hint">
          Dial in your Ocean Wave, Star laser, Music/White Noise, and Sleep Timer settings, then save them as a named preset to recall anytime or from Home Assistant automations.
        </p>
        <input class="field-input" id="presetNameInput" maxlength="64" placeholder="Preset name (e.g. Bedtime, Movie Nebula)" value="${this._escapeHtml(dp.name)}" />
        <div class="preset-check-row">
          <span>Include Audio / White Noise</span>
          <button class="pill-switch ${dp.include_audio ? "on" : ""}" id="swPresetAudio"></button>
        </div>
        <div class="preset-check-row">
          <span>Include Countdown Sleep Timer</span>
          <button class="pill-switch ${dp.include_sleep_timer ? "on" : ""}" id="swPresetTimer"></button>
        </div>
        <button class="action-btn primary" id="btnSaveCurrentPreset">Save Current Device Setup</button>
      </div>

      <div style="font-size:0.8rem;font-weight:600;margin-bottom:8px;color:#dce7ff;">
        Stored Presets (${names.length})
      </div>
      <div class="preset-list">
        ${
          names.length
            ? names
                .map((n) => {
                  const isAct = state.active_saved_preset === n;
                  const esc = this._escapeHtml(n);
                  return `
                  <div class="preset-item">
                    <button class="opt-btn ${isAct ? "active" : ""}" data-modal-activate="${esc}">
                      ${svgIcon(isAct ? "check" : "bookmark", 16)}
                      <span>${esc}</span>
                    </button>
                    <button class="preset-del-btn" data-modal-delete="${esc}" title="Delete ${esc}">
                      ${svgIcon("trash", 15)}
                    </button>
                  </div>`;
                })
                .join("")
            : `<div style="font-size:0.77rem;color:var(--text-muted);padding:6px 2px;">No presets saved yet. Enter a name above and tap Save Current Device Setup.</div>`
        }
      </div>

      <div class="yaml-hint">action: rs_kld10.activate_preset
data:
  name: "${this._escapeHtml(exampleName)}"</div>
    `;

    sheet.querySelector("#sheetClose").addEventListener("click", () =>
      this._closeModal()
    );
    const nameInp = sheet.querySelector("#presetNameInput");
    nameInp.addEventListener("input", (e) => {
      dp.name = e.target.value;
    });
    sheet.querySelector("#swPresetAudio").addEventListener("click", () => {
      dp.include_audio = !dp.include_audio;
      this._renderPresetsModal(sheet);
    });
    sheet.querySelector("#swPresetTimer").addEventListener("click", () => {
      dp.include_sleep_timer = !dp.include_sleep_timer;
      this._renderPresetsModal(sheet);
    });
    sheet.querySelector("#btnSaveCurrentPreset").addEventListener("click", () => {
      const trimmed = (dp.name || "").trim();
      if (!trimmed) {
        this._showToast("Enter a preset name first");
        nameInp.focus();
        return;
      }
      this._callDomainService("save_preset", {
        name: trimmed,
        include_audio: dp.include_audio,
        include_sleep_timer: dp.include_sleep_timer,
      });
      dp.name = "";
      this._showToast(`Saved preset "${trimmed}"`);
      this._closeModal();
    });

    sheet.querySelectorAll("[data-modal-activate]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const name = btn.dataset.modalActivate;
        this._callDomainService("activate_preset", { name });
        this._showToast(`Activated "${name}"`);
        this._closeModal();
      });
    });
    sheet.querySelectorAll("[data-modal-delete]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const name = btn.dataset.modalDelete;
        this._callDomainService("delete_preset", { name });
        this._showToast(`Deleted "${name}"`);
        this._closeModal();
      });
    });
  }

  _closeModal() {
    this._activeModal = null;
    const backdrop = this.shadowRoot.getElementById("modalBackdrop");
    if (backdrop) backdrop.classList.remove("open");
  }

  _syncUI() {
    if (!this._built) return;
    const root = this.shadowRoot;
    const { state } = this._resolveDevice();

    root.getElementById("deviceTitle").textContent =
      this._config.title || "Mini Dinosaur Egg";
    const connDot = root.getElementById("connDot");
    const connText = root.getElementById("connText");
    if (!state.found) {
      connDot.classList.add("offline");
      connText.textContent = "Waiting for RS-KLD10 entity...";
    } else if (!state.available) {
      connDot.classList.add("offline");
      connText.textContent = "Out of BLE Proxy Range";
    } else {
      connDot.classList.remove("offline");
      connText.textContent = state.connected
        ? state.master_power
          ? "BLE Connected - On"
          : "BLE Connected - Standby"
        : state.master_power
        ? "BLE Ready - On"
        : "BLE Ready - Standby";
    }

    const rem = state.sleep_timer_remaining_minutes;
    const timerBadge = root.getElementById("timerBadge");
    timerBadge.classList.toggle("active", rem > 0);
    if (rem > 0) {
      const h = Math.floor(rem / 60);
      const m = rem % 60;
      root.getElementById("timerBadgeText").textContent =
        h > 0 ? `${h}h ${m}m` : `${m}m`;
    }

    const presetsBtn = root.getElementById("btnPresets");
    const presetsTxt = root.getElementById("presetsBtnText");
    if (presetsBtn && presetsTxt) {
      presetsBtn.classList.toggle("active", Boolean(state.active_saved_preset));
      presetsTxt.textContent = state.active_saved_preset
        ? state.active_saved_preset
        : state.saved_presets.length
        ? `Presets (${state.saved_presets.length})`
        : "Presets";
    }
    this._renderSavedPresetsStrip(state);

    root.getElementById("pageName").textContent = PAGES[this._activePage];
    root.querySelectorAll(".dot-pill").forEach((el, i) =>
      el.classList.toggle("active", i === this._activePage)
    );
    root.querySelectorAll(".tab-btn").forEach((el, i) =>
      el.classList.toggle("active", i === this._activePage)
    );
    root.querySelectorAll("[data-page-panel]").forEach((el) =>
      el.classList.toggle(
        "active",
        Number(el.dataset.pagePanel) === this._activePage
      )
    );

    const [rawR, rawG, rawB] = state.rgb_color;
    const r = clampByte(rawR);
    const g = clampByte(rawG);
    const b = clampByte(rawB);
    const shell = root.getElementById("cardShell");
    shell.style.setProperty("--nebula-a", `rgba(${r}, ${g}, ${b}, 0.34)`);
    shell.style.setProperty(
      "--orb-inner",
      state.rgb_switch
        ? `rgb(${r}, ${g}, ${b})`
        : state.white_switch
        ? "#e8f0ff"
        : "#1c2a4d"
    );
    shell.style.setProperty(
      "--orb-glow",
      `rgba(${r}, ${g}, ${b}, ${state.ocean_power && state.master_power ? 0.55 : 0.12})`
    );
    root
      .getElementById("viewport")
      .classList.toggle("power-off", !state.master_power);

    if (!this._draggingWheel) {
      this._wheelHue = rgbToHue(r, g, b);
      this._positionWheelThumb(this._wheelHue, [r, g, b]);
    }

    const oceanActive = state.master_power && state.ocean_power;
    root.getElementById("btnOceanPower").classList.toggle("on", oceanActive);
    root
      .getElementById("swWhite")
      .classList.toggle("on", oceanActive && state.white_switch);
    root
      .getElementById("swColour")
      .classList.toggle("on", oceanActive && state.rgb_switch);
    root
      .getElementById("swOceanBreathe")
      .classList.toggle("on", state.ocean_breathe);

    root.querySelectorAll("[data-dual]").forEach((btn) => {
      btn.classList.toggle(
        "active",
        state.active_effect === btn.dataset.effect
      );
    });

    const syncSlider = (id, valId, val, suffix, enabled = true, rowId = null) => {
      if (rowId) {
        root.getElementById(rowId).classList.toggle("dimmed", !enabled);
      }
      if (this._draggingSlider === id) return;
      const inp = root.getElementById(id);
      const txt = root.getElementById(valId);
      if (inp) inp.value = String(val);
      if (txt) txt.textContent = `${val}${suffix}`;
    };

    syncSlider(
      "slWhiteBri",
      "valWhiteBri",
      state.white_brightness,
      "%",
      state.white_switch,
      "rowWhiteBri"
    );
    syncSlider(
      "slRgbBri",
      "valRgbBri",
      state.rgb_brightness,
      "%",
      state.rgb_switch,
      "rowRgbBri"
    );
    syncSlider(
      "slRgbSat",
      "valRgbSat",
      state.rgb_saturation,
      "%",
      state.rgb_switch,
      "rowRgbSat"
    );
    syncSlider(
      "slStarBri",
      "valStarBri",
      state.star_brightness,
      "%",
      state.laser_switch,
      "rowStarBri"
    );
    syncSlider("slVolume", "valVolume", state.volume, "");

    root.querySelectorAll("[data-speed]").forEach((btn) => {
      btn.classList.toggle("active", Number(btn.dataset.speed) === state.wave_speed);
    });

    const starOn = state.master_power && state.laser_switch;
    root.getElementById("btnStarPower").classList.toggle("on", starOn);
    root
      .getElementById("swStarBreathe")
      .classList.toggle("on", state.star_breathe);
    const starField = root.getElementById("starField");
    starField.style.opacity = starOn
      ? String(Math.max(0.18, state.star_brightness / 100))
      : "0.06";
    starField.classList.toggle("breathe", starOn && state.star_breathe);

    root
      .getElementById("btnSrcBt")
      .classList.toggle("active", !state.white_noise_mode);
    root
      .getElementById("btnSrcWn")
      .classList.toggle("active", state.white_noise_mode);
    root
      .getElementById("btnLoopOne")
      .classList.toggle("active", !state.all_loop);
    root
      .getElementById("btnLoopAll")
      .classList.toggle("active", state.all_loop);

    const trackInfo =
      WHITE_NOISE_TRACKS[state.white_noise_track] || WHITE_NOISE_TRACKS[0];
    const coreIconName = state.white_noise_mode ? trackInfo.icon : "musicNote";
    const coreIconEl = root.getElementById("musicCoreIcon");
    if (coreIconEl.dataset.icon !== coreIconName) {
      coreIconEl.dataset.icon = coreIconName;
      coreIconEl.innerHTML = svgIcon(coreIconName, 38);
    }
    root.getElementById("musicCoreSub").textContent = state.white_noise_mode
      ? trackInfo.label
      : "Bluetooth";
    root
      .getElementById("musicHalo")
      .classList.toggle("playing", state.audio_playing && state.master_power);

    const playBtn = root.getElementById("btnPlayPause");
    playBtn.classList.toggle("playing", state.audio_playing);
    const playIconName = state.audio_playing ? "pause" : "play";
    if (playBtn.dataset.icon !== playIconName) {
      playBtn.dataset.icon = playIconName;
      playBtn.innerHTML = svgIcon(playIconName, 24);
    }

    root.querySelectorAll("[data-cat]").forEach((btn) =>
      btn.classList.toggle("active", btn.dataset.cat === this._sceneCategory)
    );
    root.querySelectorAll("[data-scene-key]").forEach((btn) =>
      btn.classList.toggle(
        "active",
        btn.dataset.sceneKey === state.active_effect
      )
    );

    root.getElementById("btnDockTimer").classList.toggle("active", rem > 0);
    root
      .getElementById("btnDockPower")
      .classList.toggle("active", state.master_power);
    root
      .getElementById("btnDockMic")
      .classList.toggle("active", state.sound_reactive);
  }
}

class RSKLD10CardEditor extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._config = {};
    this._hass = null;
  }

  setConfig(config) {
    this._config = { ...config };
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    this._render();
  }

  _render() {
    if (!this.shadowRoot) return;
    const lights = this._hass
      ? Object.keys(this._hass.states).filter((eid) => eid.startsWith("light."))
      : [];
    this.shadowRoot.innerHTML = `
      <style>
        .editor { display: flex; flex-direction: column; gap: 12px; padding: 8px 0; }
        label { font-size: 0.85rem; font-weight: 600; display: flex; flex-direction: column; gap: 4px; }
        input, select { padding: 8px; border-radius: 8px; border: 1px solid #8884; font-size: 0.9rem; }
      </style>
      <div class="editor">
        <label>
          Card Title
          <input id="edTitle" type="text" value="${escapeHtml(this._config.title || "Mini Dinosaur Egg")}" />
        </label>
        <label>
          Ocean Wave Light Entity (auto-detected if blank)
          <input id="edEntity" list="rsLights" value="${escapeHtml(this._config.entity || "")}" placeholder="light.mini_dinosaur_egg_ocean_wave" />
          <datalist id="rsLights">
            ${lights.map((eid) => `<option value="${escapeHtml(eid)}"></option>`).join("")}
          </datalist>
        </label>
        <label>
          Default Tab
          <select id="edTab">
            ${PAGES.map(
              (p) =>
                `<option value="${p}" ${this._config.default_tab === p ? "selected" : ""}>${p}</option>`
            ).join("")}
          </select>
        </label>
      </div>
    `;
    const fire = () => {
      this.dispatchEvent(
        new CustomEvent("config-changed", {
          detail: { config: this._config },
          bubbles: true,
          composed: true,
        })
      );
    };
    this.shadowRoot.getElementById("edTitle").addEventListener("input", (e) => {
      this._config = { ...this._config, title: e.target.value };
      fire();
    });
    this.shadowRoot.getElementById("edEntity").addEventListener("change", (e) => {
      this._config = { ...this._config, entity: e.target.value.trim() };
      fire();
    });
    this.shadowRoot.getElementById("edTab").addEventListener("change", (e) => {
      this._config = { ...this._config, default_tab: e.target.value };
      fire();
    });
  }
}

if (!customElements.get("rs-kld10-card")) {
  customElements.define("rs-kld10-card", RSKLD10Card);
}
if (!customElements.get("rs-kld10-card-editor")) {
  customElements.define("rs-kld10-card-editor", RSKLD10CardEditor);
}

window.customCards = window.customCards || [];
if (!window.customCards.some((c) => c.type === "rs-kld10-card")) {
  window.customCards.push({
    type: "rs-kld10-card",
    name: "RS-KLD10 Star Projector Card",
    description:
      "App-emulating 4-tab controller (Ocean Wave, Star, Music, Scene) for the RS-KLD10 Mini Dinosaur Egg star projector.",
    preview: true,
  });
}

console.info(
  `%c RS-KLD10-CARD %c v${CARD_VERSION} `,
  "background:#2ee58d;color:#042414;font-weight:700;padding:2px 6px;border-radius:4px 0 0 4px;",
  "background:#0a1b42;color:#f2f6ff;font-weight:600;padding:2px 6px;border-radius:0 4px 4px 0;"
);
