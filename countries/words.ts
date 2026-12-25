/** The menu's languages, each by its own name, and what the page's `lang` says for it. */
export const LANGS = ["en", "de", "es", "fr", "ar", "hi", "it", "ja", "ko", "pt", "ru", "th", "tr", "zh"] as const;
export type Lang = (typeof LANGS)[number];
/** The shorter list /scenes/countries shows, for the video of the three added last (the user, 2026-12-21). */
export const SEVEN: readonly Lang[] = ["en", "de", "es", "fr", "ar", "hi", "ja"];
export const LANG_NAMES: Record<Lang, string> = { en: "English", de: "Deutsch", es: "Español", pt: "Português", fr: "Français", tr: "Türkçe", ar: "العربية", hi: "हिन्दी", it: "Italiano", ja: "日本語", ko: "한국어", ru: "Русский", th: "ไทย", zh: "简体中文" };
export const LANG_TAGS: Record<Lang, string> = { en: "en", de: "de", es: "es", pt: "pt", fr: "fr", tr: "tr", ar: "ar", hi: "hi", it: "it", ja: "ja", ko: "ko", ru: "ru", th: "th", zh: "zh-Hans" };
/** A word cut into the pieces that may move alone: letters; in Hindi a consonant with everything written onto it; in
    Arabic, whose letters join, whole words; in Thai a consonant with its leading vowel and the marks above and below it. */
export const lettersOf = (word: string) => word.match(/[\u0600-\u06ff]+|(?:[\u0915-\u0939\u0958-\u095f]\u093c?\u094d)*[\u0915-\u0939\u0958-\u095f]\u093c?[\u0900-\u0903\u093e-\u094d]*|[\u0904-\u0914][\u0900-\u0903]*|[\u0e40-\u0e44]?[\u0e01-\u0e2e][\u0e31\u0e33-\u0e3a\u0e47-\u0e4e]*|./gu) ?? [];

/** The menu's words, as the site's own translations have them (lib/i18n/messages); the site itself has no French, Arabic or Hindi. */
export const WORDS = {
  feedback: { en: "Feedback", de: "Feedback", es: "Comentarios", pt: "Feedback", fr: "Avis", tr: "Geri bildirim", ar: "ملاحظات", hi: "फ़ीडबैक", it: "Feedback", ja: "フィードバック", ko: "피드백", ru: "Отзывы", th: "ความคิดเห็น", zh: "反馈" },
  follow: { en: "Follow on X", de: "Auf X folgen", es: "Síguenos en X", pt: "Seguir no X", fr: "Suivre sur X", tr: "X'te takip et", ar: "تابعنا على X", hi: "X पर फ़ॉलो करें", it: "Seguici su X", ja: "Xでフォロー", ko: "X에서 팔로우", ru: "Мы в X", th: "ติดตามบน X", zh: "在 X 上关注" },
  theme: { en: "Theme", de: "Theme", es: "Tema", pt: "Tema", fr: "Thème", tr: "Tema", ar: "المظهر", hi: "थीम", it: "Tema", ja: "テーマ", ko: "테마", ru: "Тема", th: "ธีม", zh: "主题" },
  columns: { en: "Columns", de: "Spalten", es: "Columnas", pt: "Colunas", fr: "Colonnes", tr: "Sütunlar", ar: "الأعمدة", hi: "कॉलम", it: "Colonne", ja: "カラム", ko: "열", ru: "Столбцы", th: "คอลัมน์", zh: "列" },
  language: { en: "Language", de: "Sprache", es: "Idioma", pt: "Idioma", fr: "Langue", tr: "Dil", ar: "اللغة", hi: "भाषा", it: "Lingua", ja: "言語", ko: "언어", ru: "Язык", th: "ภาษา", zh: "语言" },
  pricing: { en: "Pricing", de: "Preise", es: "Precios", pt: "Preços", fr: "Tarifs", tr: "Fiyatlar", ar: "الأسعار", hi: "कीमतें", it: "Prezzi", ja: "料金", ko: "요금", ru: "Цены", th: "ราคา", zh: "定价" },
  login: { en: "Log in", de: "Anmelden", es: "Iniciar sesión", pt: "Entrar", fr: "Connexion", tr: "Giriş yap", ar: "تسجيل الدخول", hi: "लॉग इन", it: "Accedi", ja: "ログイン", ko: "로그인", ru: "Войти", th: "เข้าสู่ระบบ", zh: "登录" },
} satisfies Record<string, Record<Lang, string>>;
