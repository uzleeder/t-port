/**
 * Regional travel guide: places to explore in all 14 regions, from the T-Port guide text supplied
 * by the project owner (with its sources). Pictures are UzLeeder Studio illustrations matched by sight from
 * T-Port_All_122_Images.zip (see scripts/guide_images.json); places without a confident match have none.
 *
 * Categories follow the guide's colours: heritage (gold) = historical landmarks and archaeology;
 * culture (violet) = museums, culture and crafts; outdoors (green) = bazaars, parks, nature, modern.
 * Visitor details that change (hours, shows, access) are phrased as "confirm locally", never as facts.
 */

export type GuideCategory = "heritage" | "culture" | "outdoors";

export interface GuidePlace {
  slug: string;
  name: string;
  cat: GuideCategory;
  text: string;
  source: string;
  image?: string;
}

export interface RegionGuide {
  intro: string;
  places: GuidePlace[];
  route?: string;
}

/** Places whose illustration is not used (no confident match). */
const NO_IMAGE = new Set(["fergana/central-park", "khorezm/nurullabay", "karakalpakstan/mizdakhan", "tashkent-region/sukok", "surkhandarya/hakim-al-termezi",
  // New places from the owner’s descriptions with no matching illustration yet. (Center of Islamic
  // Civilization, Tashkent TV Tower and New Tashkent use crops of the owner’s “Explore Tashkent” scene
  // and New Tashkent banner from the same UzLeeder chat, with their text and frames cropped out; the
  // narrow TV Tower crop is widened with a blurred copy of its own sky.)
  "kashkadarya/dorus-saodat",
  "surkhandarya/kirk-kiz", "jizzakh/suffa-plateau", "syrdarya/old-khavos",
]);

const P = (region: string, slug: string, cat: GuideCategory, name: string, text: string, source: string): GuidePlace => ({
  slug,
  name,
  cat,
  text,
  source,
  image: NO_IMAGE.has(`${region}/${slug}`) ? undefined : `/images/guide/${region}/${slug}.webp`,
});

const UNESCO = (n: number) => `https://whc.unesco.org/en/list/${n}`;
const UT = (path: string) => `https://uzbekistan.travel/en/${path}`;
const EXPLORE = (path: string) => `https://exploreuzbekistan.uz/en/${path}`;
const VISIT = (city: string) => `https://www.visituzbek.uz/destinations/${city}`;

export const REGION_GUIDE: Record<string, RegionGuide> = {
  samarkand: {
    intro:
      "Timurid architecture alongside the archaeological remains of ancient Afrasiyab. Beyond the city, Konigil and Urgut give a reason to stay an extra day.",
    route:
      "Day 1: Registan → Bibi-Khanym → Siyob Bazaar → Shah-i-Zinda. Day 2: Gur-e-Amir → Afrasiyab → Ulugh Beg Observatory → Eternal City. Add Konigil or Urgut on day 3.",
    places: [
      P("samarkand", "registan", "heritage", "Registan Square", "Compare Ulugh Beg’s geometric tilework, the animal imagery on Sher-Dor’s portal and Tilya-Kori’s gilded interior. Go in daylight for the interiors and return after dark for the illuminated façades; confirm the light-show schedule for your date.", UNESCO(603)),
      P("samarkand", "shah-i-zinda", "heritage", "Shah-i-Zinda", "A stepped avenue of mausoleums with richly varied tilework. Go early for a quieter visit, wear modest clothing and allow time for the stairs.", UNESCO(603)),
      P("samarkand", "gur-e-amir", "heritage", "Gur-e-Amir", "Amir Timur’s mausoleum, with its ribbed dome and richly decorated interior.", UNESCO(603)),
      P("samarkand", "rukhobod", "heritage", "Rukhobod Mausoleum", "A quieter mausoleum a short walk from Gur-e-Amir.", UNESCO(603)),
      P("samarkand", "bibi-khanym-mosque", "heritage", "Bibi-Khanym Mosque", "The monumental mosque beside Siyob Bazaar.", UNESCO(603)),
      P("samarkand", "bibi-khanym-mausoleum", "heritage", "Bibi-Khanym Mausoleum", "A separate site opposite the mosque; check interior access.", UNESCO(603)),
      P("samarkand", "ulugh-beg-observatory", "culture", "Ulugh Beg Observatory", "The surviving section of the astronomical instrument. Plan it as one stop with the memorial museum.", UNESCO(603)),
      P("samarkand", "ulugh-beg-museum", "culture", "Ulugh Beg Memorial Museum", "Explains how Ulugh Beg’s scientific school used the observatory.", UNESCO(603)),
      P("samarkand", "afrasiyab-museum", "culture", "Afrasiyab Museum", "Excavated material and Sogdian wall paintings give context for Samarkand before the Timurid period. Pair it with the observatory.", "https://whc.unesco.org/en/urban-heritage-atlas/samarkand/"),
      P("samarkand", "state-museum", "culture", "State Museum of the History of Culture", "A broad collection of historical and decorative arts. Confirm current opening days before going.", "https://samshahar.uz/uzc/museums/"),
      P("samarkand", "ayni-house", "culture", "Sadriddin Ayni House Museum", "The writer’s courtyard house, a more intimate visit. Confirm opening days.", "https://samshahar.uz/uzc/museums/"),
      P("samarkand", "konigil", "culture", "Konigil paper-making village", "A working craft process outside the main monument circuit. Ask whether demonstrations are running before travelling out.", "https://43session.unesco.uz/samarkand2025/files/guidebook_compressed.pdf"),
      P("samarkand", "siyob-bazaar", "outdoors", "Siyob Bazaar", "Bread, dried fruit and spices, right beside Bibi-Khanym on the Old City walk.", "https://43session.unesco.uz/samarkand2025/files/guidebook_compressed.pdf"),
      P("samarkand", "eternal-city", "outdoors", "Eternal City at Silk Road Samarkand", "A modern cultural complex within the resort, with recreated streets and craft displays. Visit at dusk for the lighting.", "https://discover.silkroad-samarkand.com/eternal-city"),
      P("samarkand", "urgut-bazaar", "outdoors", "Urgut Bazaar", "A regional excursion for market life. Confirm the best market day locally.", "https://sam.uz/en/travel"),
      P("samarkand", "chor-chinor", "outdoors", "Chor-Chinor", "A historic garden setting near Urgut; pair it with the bazaar.", "https://sam.uz/en/travel"),
    ],
  },
  "tashkent-city": {
    intro: "An arrival or departure stop. The best route connects the Old City, a museum and a few metro stations rather than trying to cover the whole city.",
    places: [
      P("tashkent-city", "hazrati-imam", "heritage", "Hazrati Imam", "The Old City religious ensemble. Check prayer-time access and dress respectfully.", UT("i/tashkent/")),
      P("tashkent-city", "kukeldash", "heritage", "Kukeldash Madrasa", "A historic madrasa near Chorsu.", UT("i/tashkent/")),
      P("tashkent-city", "amir-temur-square", "heritage", "Amir Temur Square", "A natural second stop in the city centre.", UT("i/tashkent/")),
      P("tashkent-city", "applied-arts-museum", "culture", "State Museum of Applied Arts", "Textiles, ceramics and decorative interiors.", UT("i/tashkent/")),
      P("tashkent-city", "timurids-museum", "culture", "State Museum of the History of the Timurids", "Historical context before travelling to Samarkand or Shahrisabz.", UT("i/tashkent/")),
      P("tashkent-city", "chorsu-bazaar", "outdoors", "Chorsu Bazaar", "Works in one urban itinerary with the metro.", UT("i/tashkent/")),
      P("tashkent-city", "metro", "outdoors", "Tashkent Metro", "Pair a few stations with Chorsu.", UT("i/tashkent/")),
      P("tashkent-city", "botanical-garden", "outdoors", "Botanical Garden", "A separate, slower stop.", UT("i/tashkent/")),
      P("tashkent-city", "humo-arena", "outdoors", "Humo Arena", "An event venue with a date-specific programme.", UT("i/tashkent/")),
      P("tashkent-city", "center-islamic-civilization", "culture", "Center of Islamic Civilization", "", UT("o/center-islamic-civilization-tashkent/")),
      P("tashkent-city", "tv-tower", "outdoors", "Tashkent TV Tower", "", UT("i/tashkent/")),
      P("tashkent-city", "new-tashkent", "outdoors", "New Tashkent", "A district still being built: plans can change, so check what is open before you go.", "https://www.president.uz/en/lists/view/9529"),
    ],
  },
  "tashkent-region": {
    intro: "The capital’s mountain and reservoir region. Bostanlyk is the main outdoor cluster; Parkent and Sukok make a separate excursion.",
    places: [
      P("tashkent-region", "charvak-dam", "heritage", "Charvak Dam", "Look for a public viewpoint that shows the dam and reservoir together.", UT("r/tashkent-region/")),
      P("tashkent-region", "parkent-solar-furnace", "culture", "Parkent Solar Furnace", "A science and engineering stop. Confirm whether visitors are admitted and whether a tour needs advance arrangement.", "https://visit-uzbekistan.org/en/destinations/parkent-sukok"),
      P("tashkent-region", "charvak-reservoir", "outdoors", "Charvak Reservoir", "Lakeside scenery.", UT("r/tashkent-region/")),
      P("tashkent-region", "chimgan", "outdoors", "Chimgan", "Mountain outings; check road conditions.", UT("r/tashkent-region/")),
      P("tashkent-region", "beldersay", "outdoors", "Beldersay", "Mountain outings; check lift operation.", UT("r/tashkent-region/")),
      P("tashkent-region", "amirsoy", "outdoors", "Amirsoy", "A resort visit; check lift operation and weather.", UT("r/tashkent-region/")),
      P("tashkent-region", "ugam-chatkal", "outdoors", "Ugam-Chatkal", "Pick a specific trail and confirm its access before departure.", UT("r/tashkent-region/")),
    ],
  },
  bukhara: {
    intro: "The historic centre is best explored on foot. The palace outside the centre and Gijduvan’s ceramic workshops add two different experiences.",
    places: [
      P("bukhara", "poi-kalon", "heritage", "Poi Kalon", "The minaret and facing portals. Start here, then walk to the Ark and Bolo Hauz.", VISIT("bukhara")),
      P("bukhara", "ark", "heritage", "Ark Fortress", "The fortress and its museum collections on city history; check ticket coverage.", VISIT("bukhara")),
      P("bukhara", "bolo-hauz", "heritage", "Bolo Hauz Mosque", "A short walk from the Ark.", VISIT("bukhara")),
      P("bukhara", "samanid-mausoleum", "heritage", "Samanid Mausoleum", "Especially worth seeing for its patterned brickwork.", VISIT("bukhara")),
      P("bukhara", "chor-minor", "heritage", "Chor Minor", "A detour through the lanes if you have time.", VISIT("bukhara")),
      P("bukhara", "sitorai-mohi-khosa", "culture", "Sitorai Mohi-Khosa", "The former emir’s summer palace, for court interiors.", "https://oxusroad.com/en/destinations/bukhara/"),
      P("bukhara", "gijduvan", "culture", "Gijduvan workshops", "Pottery; arrange the workshop separately.", "https://oxusroad.com/en/destinations/bukhara/"),
      P("bukhara", "lyabi-hauz", "outdoors", "Lyabi-Hauz", "Walk from the poolside ensemble through the historic commercial lanes.", VISIT("bukhara")),
      P("bukhara", "toqi-zargaron", "outdoors", "Trading domes and Toqi Zargaron", "A route for architecture, crafts and breaks between visits.", VISIT("bukhara")),
    ],
  },
  khorezm: {
    intro: "Khiva is the base. Most first visits focus on the walled inner city, with time for a palace outside the walls.",
    places: [
      P("khorezm", "itchan-kala", "heritage", "Itchan Kala", "Enter from the West Gate for a first look at the turquoise minaret and the fortified residence.", UNESCO(543)),
      P("khorezm", "kalta-minor", "heritage", "Kalta Minor", "The unfinished turquoise minaret by the West Gate.", UNESCO(543)),
      P("khorezm", "kunya-ark", "heritage", "Kunya Ark", "The fortified residence inside the walls.", UNESCO(543)),
      P("khorezm", "juma-mosque", "heritage", "Juma Mosque", "Known for its wooden-column hall.", UNESCO(543)),
      P("khorezm", "islam-khoja", "heritage", "Islam Khoja", "A minaret and madrasa; confirm whether tower access is open that day.", UNESCO(543)),
      P("khorezm", "tash-hauli", "culture", "Tash Hauli Palace", "Tiled courtyards. Ask which interiors your ticket covers.", UT("r/khorezm-region/")),
      P("khorezm", "nurullabay", "culture", "Nurullabay Palace", "A later chapter of Khiva’s court architecture, outside Itchan Kala.", UT("r/khorezm-region/")),
      P("khorezm", "itchan-kala-lanes", "outdoors", "Itchan Kala lanes and craft stalls", "Walk between the gates and return for the evening light on the walls.", UNESCO(543)),
    ],
  },
  fergana: {
    intro: "Connect three towns: Kokand for palace architecture, Rishtan for ceramics and Margilan for silk. Fergana city makes a practical base.",
    places: [
      P("fergana", "khudayor-khan-palace", "heritage", "Khudayor Khan Palace, Kokand", "Compare the palace’s decorated approach with the Jami Mosque’s columned architecture.", VISIT("fergana")),
      P("fergana", "kokand-jami", "heritage", "Jami Mosque, Kokand", "Columned architecture near the palace.", VISIT("fergana")),
      P("fergana", "ancient-quva", "heritage", "Ancient Quva", "A separate archaeological stop east of Fergana city.", VISIT("fergana")),
      P("fergana", "rishtan", "culture", "Rishtan pottery workshops", "Book a demonstration and ask to see forming or glazing.", UT("i/fergana/")),
      P("fergana", "yodgorlik", "culture", "Yodgorlik Silk Factory, Margilan", "Ask which weaving stages are running that day.", UT("i/fergana/")),
      P("fergana", "fergana-museum", "culture", "Fergana Regional History Museum", "A city museum for regional history.", UT("i/fergana/")),
      P("fergana", "kumtepa-bazaar", "outdoors", "Kumtepa Bazaar", "Worth adding to Margilan when the market is busy; confirm the market day.", UT("i/fergana/")),
      P("fergana", "central-park", "outdoors", "Fergana Central Park", "With the Al-Fergani monument, for a shorter city walk.", UT("i/fergana/")),
    ],
  },
  andijan: {
    intro: "Babur and the historic city, with a second route around local crafts and the eastern foothills.",
    places: [
      P("andijan", "jome-complex", "heritage", "Jome Architectural Complex", "Look closely at its portal, minaret and decoration; confirm interior access locally.", UT("i/andijan-en/")),
      P("andijan", "babur-park", "culture", "Babur Memorial Park and museum", "Bogishamol, for the Babur story and the hilltop setting.", UT("i/andijan-en/")),
      P("andijan", "yunusali-ata-house", "culture", "Yunusali-Ata Gaziev House", "Traditional domestic architecture.", UT("i/andijan-en/")),
      P("andijan", "shahrixon", "culture", "Shahrixon workshops", "Craft demonstrations by arrangement.", UT("i/andijan-en/")),
      P("andijan", "andijan-bazaar", "outdoors", "Andijan Bazaar", "Fits an Old City visit.", VISIT("andijan")),
      P("andijan", "andijan-reservoir", "outdoors", "Andijan Reservoir", "A separate outing; choose a confirmed public viewpoint first.", VISIT("andijan")),
    ],
  },
  namangan: {
    intro: "Old-city architecture, ancient settlement archaeology, craft workshops and garden culture.",
    places: [
      P("namangan", "akhsikent", "heritage", "Akhsikent", "The archaeological excursion; a guide helps explain the excavation layout.", VISIT("namangan")),
      P("namangan", "mulla-kyrgyz", "heritage", "Mulla Kyrgyz Madrasa", "Decorated brickwork in the city.", VISIT("namangan")),
      P("namangan", "khoja-amin", "heritage", "Khoja Amin Mausoleum", "Historic religious architecture in the city.", VISIT("namangan")),
      P("namangan", "chust-knives", "culture", "Chust knife-making workshops", "Arrange to see a maker at work. Check carrier rules before transporting a knife.", VISIT("namangan")),
      P("namangan", "babur-park", "outdoors", "Babur Culture and Recreation Park", "An urban afternoon.", EXPLORE("regions/namangan/")),
      P("namangan", "flower-gardens", "outdoors", "Namangan’s flower gardens", "Verify festival dates individually.", EXPLORE("regions/namangan/")),
      P("namangan", "chartak", "outdoors", "Chartak", "A separate wellness outing; check resort day access.", EXPLORE("regions/namangan/")),
    ],
  },
  jizzakh: {
    intro: "Three distinct areas: Zaamin’s mountain forests, the Aydar–Arnasay wetlands and the Forish foothills. Don’t try to fit them into one day.",
    places: [
      P("jizzakh", "khoja-nasriddin", "heritage", "Khoja Nasriddin Madrasa", "The restored building houses the literary museum below.", UT("o/zulfiya-and-hamid-olimjon-memorial-museum/")),
      P("jizzakh", "olimjon-zulfiya-museum", "culture", "Hamid Olimjon and Zulfiya Memorial Museum", "A focused introduction to the two Uzbek poets.", VISIT("jizzakh")),
      P("jizzakh", "zaamin", "outdoors", "Zaamin National Natural Park", "Juniper forests and mountain walks. Check route access.", "https://gov.uz/en/eco/news/view/22809"),
      P("jizzakh", "suffa-plateau", "outdoors", "Suffa Plateau", "", "https://gov.uz/en/eco/news/view/22809"),
      P("jizzakh", "aydar-arnasay", "outdoors", "Aydar–Arnasay Lake System", "Wetland scenery and birdwatching.", EXPLORE("regions/jizzakh/")),
      P("jizzakh", "forish", "outdoors", "Forish foothills", "A slower rural trip; arrange onward transport first.", EXPLORE("regions/jizzakh/")),
    ],
  },
  syrdarya: {
    intro: "A short itinerary around Gulistan, the irrigated Mirzachul plain and the river.",
    places: [
      P("syrdarya", "yogochli-sardoba", "heritage", "Yogochli Sardoba, Gumbaz village", "A domed brick cistern from caravan travel across the steppe. Confirm local access.", EXPLORE("regions/sirdaryo/")),
      P("syrdarya", "gulistan-museum", "culture", "Gulistan local history museum", "How the Mirzachul plain was transformed. Verify opening hours directly.", EXPLORE("regions/sirdaryo/")),
      P("syrdarya", "gulistan-square", "outdoors", "Gulistan central square", "Part of a short city walk.", UT("r/syrdarya-region/")),
      P("syrdarya", "gulistan-park", "outdoors", "Gulistan city park", "Pairs with the square and bazaar.", UT("r/syrdarya-region/")),
      P("syrdarya", "gulistan-bazaar", "outdoors", "Gulistan bazaar", "A good lunch stop for regional fish dishes.", UT("r/syrdarya-region/")),
      P("syrdarya", "syr-darya-river", "outdoors", "Syr Darya river", "Choose a specific public access point before going.", UT("r/syrdarya-region/")),
      P("syrdarya", "old-khavos", "heritage", "Old Khavos", "", EXPLORE("regions/sirdaryo/")),
    ],
  },
  navoi: {
    intro: "Silk Road infrastructure around Karmana, sacred and prehistoric sites around Nurata, and desert or village stays farther out.",
    places: [
      P("navoi", "rabati-malik", "heritage", "Rabati Malik Caravanserai", "The surviving monumental portal.", "https://whc.unesco.org/en/tentativelists/5308/"),
      P("navoi", "rabati-malik-sardoba", "heritage", "Rabati Malik Sardoba", "The cistern that supplied the caravanserai.", "https://whc.unesco.org/en/tentativelists/5308/"),
      P("navoi", "sarmishsay", "heritage", "Sarmishsay petroglyphs", "On UNESCO’s Tentative List.", "https://whc.unesco.org/document/190306"),
      P("navoi", "nur-fortress", "heritage", "Nur Fortress", "Local tradition links it with Alexander the Great.", EXPLORE("regions/navoiy/")),
      P("navoi", "chashma", "culture", "Chashma complex, Nurata", "Centred on a sacred spring; respect pilgrimage etiquette.", UT("o/chashma-complex/")),
      P("navoi", "mir-said-bakhrom", "culture", "Mir Said Bakhrom Mausoleum", "Context for a Karmana visit.", EXPLORE("regions/navoiy/")),
      P("navoi", "qasim-sheikh", "culture", "Qasim Sheikh complex", "Context for a Karmana visit.", EXPLORE("regions/navoiy/")),
      P("navoi", "sentob", "outdoors", "Sentob village", "Village hospitality and foothill walks.", EXPLORE("regions/navoiy/")),
      P("navoi", "aydarkul-camps", "outdoors", "Aydarkul-area yurt camps", "A desert overnight near the lake; pin the operator’s access point.", EXPLORE("regions/navoiy/")),
    ],
  },
  kashkadarya: {
    intro: "Shahrisabz is the main heritage stop, Karshi adds a museum route and Kitab is a separate excursion for geology and landscapes.",
    places: [
      P("kashkadarya", "ak-saray", "heritage", "Ak-Saray Palace ruins", "The surviving sides of the monumental portal.", UNESCO(885)),
      P("kashkadarya", "dorut-tilovat", "heritage", "Dorut Tilovat", "The mosque and courtyard, a walk from Ak-Saray.", UNESCO(885)),
      P("kashkadarya", "kok-gumbaz", "heritage", "Kok Gumbaz", "A point within the Dorut Tilovat complex.", UNESCO(885)),
      P("kashkadarya", "dorus-saodat", "heritage", "Dorus Saodat", "", UNESCO(885)),
      P("kashkadarya", "odina-mosque", "culture", "Odina Mosque Museum, Karshi", "A historical mosque adapted for museum use. Verify exhibits and access.", "https://www.president.uz/en/lists/view/4692"),
      P("kashkadarya", "kitab", "outdoors", "Kitab Geological Reserve", "A specialist trip. Check permitted routes and whether a guide is required.", UT("r/kashkadarya-region/")),
    ],
  },
  surkhandarya: {
    intro: "One of Uzbekistan’s strongest archaeology itineraries, especially for Buddhist sites and Islamic monuments. Boysun adds mountains and living traditions.",
    places: [
      P("surkhandarya", "fayaz-tepe", "heritage", "Fayaz Tepe", "Start here for Buddhist archaeology.", UT("o/fayaztepa-buddhist-temple-complex/")),
      P("surkhandarya", "zurmala", "heritage", "Zurmala Stupa", "Part of Termez’s Buddhist history.", UT("o/fayaztepa-buddhist-temple-complex/")),
      P("surkhandarya", "kara-tepe", "heritage", "Kara Tepe", "Confirm access separately before including it in a route.", UT("o/fayaztepa-buddhist-temple-complex/")),
      P("surkhandarya", "sultan-saodat", "heritage", "Sultan Saodat", "Brick mausoleums of the Termez sayyids.", UT("o/sultan-saodat/")),
      P("surkhandarya", "hakim-al-termezi", "heritage", "Hakim al-Termezi", "Part of Termez’s Islamic religious history.", UT("o/fayaztepa-buddhist-temple-complex/")),
      P("surkhandarya", "kirk-kiz", "heritage", "Kirk Kiz Fortress", "", EXPLORE("travel/routes/the-far-south/")),
      P("surkhandarya", "termez-museum", "culture", "Termez Archaeological Museum", "Visit first to understand the ruins and artefacts.", UT("o/fayaztepa-buddhist-temple-complex/")),
      P("surkhandarya", "boysun-traditions", "culture", "Boysun cultural traditions", "Recognised by UNESCO; a local guide can arrange respectful introductions.", EXPLORE("travel/routes/the-far-south/")),
      P("surkhandarya", "boysun-villages", "outdoors", "Boysun mountain villages", "A road excursion; confirm conditions first.", EXPLORE("travel/routes/the-far-south/")),
      P("surkhandarya", "sangardak", "outdoors", "Sangardak Waterfall", "A road excursion with its own access checks.", EXPLORE("travel/routes/the-far-south/")),
    ],
  },
  karakalpakstan: {
    intro: "Three journeys: Nukus for art, the Ellikkala area for ancient fortresses, and Moynaq or Ustyurt for the Aral Sea story.",
    places: [
      P("karakalpakstan", "mizdakhan", "heritage", "Mizdakhan", "A necropolis near Nukus.", EXPLORE("travel/routes/aral-sea/")),
      P("karakalpakstan", "chilpik", "heritage", "Chilpik", "A solitary archaeological monument above the Amu Darya landscape.", EXPLORE("travel/routes/aral-sea/")),
      P("karakalpakstan", "ayaz-kala", "heritage", "Ayaz-Kala", "A desert fortress; pairs with Toprak-Kala.", EXPLORE("travel/routes/aral-sea/")),
      P("karakalpakstan", "toprak-kala", "heritage", "Toprak-Kala", "A distinct fortress stop on the desert archaeology route.", EXPLORE("travel/routes/aral-sea/")),
      P("karakalpakstan", "savitsky-museum", "culture", "Savitsky Museum, Nukus", "Avant-garde paintings plus Karakalpak textiles and jewellery.", EXPLORE("travel/routes/aral-sea/")),
      P("karakalpakstan", "moynaq", "culture", "Moynaq Ship Graveyard", "Vessels at the former port, a starting point for the Aral Sea’s retreat.", EXPLORE("travel/routes/aral-sea/")),
      P("karakalpakstan", "ustyurt", "outdoors", "Ustyurt Plateau", "A remote excursion with its own access point.", EXPLORE("travel/routes/aral-sea/")),
      P("karakalpakstan", "sudochye", "outdoors", "Sudochye", "A remote excursion with its own access point.", EXPLORE("travel/routes/aral-sea/")),
      P("karakalpakstan", "aral-shore", "outdoors", "Present-day Aral Sea shore", "A separate journey from the ship graveyard, needing its own route and transport.", EXPLORE("travel/routes/aral-sea/")),
    ],
  },
};

/**
 * Explore places (lib/explore.ts, with history, what to see and journeys) whose guide entry has a
 * different slug. Others share the slug; an Explore place with no guide entry gets its own card.
 */
export const DETAIL_GUIDE_SLUG: Record<string, string> = {
  "andijan-jami": "jome-complex",
  "rishtan-ceramics": "rishtan",
  boysun: "boysun-traditions",
  "syr-darya-riverbank": "syr-darya-river",
  "nurata-chashma": "chashma",
  "moynaq-ships": "moynaq",
};

export const GUIDE_CATEGORIES: { cat: GuideCategory; title: string }[] = [
  { cat: "heritage", title: "Historical landmarks and archaeology" },
  { cat: "culture", title: "Museums, culture and crafts" },
  { cat: "outdoors", title: "Bazaars, parks, nature and modern" },
];
