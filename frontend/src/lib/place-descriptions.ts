/**
 * Card descriptions for the Explore carousel, written by the project owner ("T-Port Explorer —
 * Destination descriptions"). Key = "region/slug" of a place in lib/region-guide.ts (or, for an
 * Explore place with no guide entry, its Explore key). Each gives the card title, a location line
 * and the paragraph shown on the card; `source` is the owner's link for that paragraph, if any.
 *
 * Edits from the supplied text: tracking parameters removed from links; sentences that described
 * the cards themselves (e.g. "works as an arrival card", "the T-Port banner imagines…") were
 * rephrased for travellers or dropped. Nothing else was changed.
 */
export interface PlaceDescription {
  name: string;
  location: string;
  about: string;
  source?: string;
}

const UT = (path: string) => `https://uzbekistan.travel/en/${path}`;
const UNESCO = (n: number) => `https://whc.unesco.org/en/list/${n}`;

export const PLACE_DESCRIPTIONS: Record<string, PlaceDescription> = {
  // Tashkent City
  "tashkent-city/center-islamic-civilization": {
    name: "Center of Islamic Civilization",
    location: "Tashkent Old City",
    about:
      "A cultural and research center near Hazrati Imam, devoted to Uzbekistan’s Islamic intellectual and artistic heritage. Its broad tiled entrance and turquoise dome give the modern building a scale and silhouette inspired by historic Central Asian architecture.",
    source: UT("o/center-islamic-civilization-tashkent/"),
  },
  "tashkent-city/chorsu-bazaar": {
    name: "Chorsu Bazaar",
    location: "Tashkent Old City",
    about:
      "Under Chorsu’s blue dome and around its adjoining stalls, vendors sell spices, dried fruit, bread, and fresh produce. The market is a good place to see daily life in the old city, from the busy food counters to the quieter lanes around the main hall.",
  },
  "tashkent-city/tv-tower": {
    name: "Tashkent TV Tower",
    location: "Tashkent",
    about:
      "The tower rises above the capital on three splayed supports, with an observation level that looks out over the city. Its slender silhouette gives an otherwise low, tree-lined skyline a recognizable landmark.",
  },
  "tashkent-city/hazrati-imam": {
    name: "Hazrati Imam",
    location: "Tashkent Old City",
    about:
      "Madrasas, mosques, and a mausoleum surround the square dedicated to the scholar Abu Bakr Qaffal Shashi. Courtyards and patterned brickwork make it a quieter counterpart to the nearby bustle of Chorsu Bazaar.",
  },
  "tashkent-city/humo-arena": {
    name: "Humo Arena",
    location: "Tashkent",
    about:
      "A modern indoor arena built for ice sports, concerts, and major events. Its broad, low-slung roof makes it a striking part of contemporary Tashkent, while the experience inside depends on what is on the event calendar.",
  },
  "tashkent-city/new-tashkent": {
    name: "New Tashkent",
    location: "East of the capital",
    about:
      "A district under development with plans for parks, bridges, new transit links, and pedestrian and cycling routes.",
    source: "https://www.president.uz/en/lists/view/9529",
  },

  // Tashkent Region
  "tashkent-region/charvak-dam": {
    name: "Charvak Dam and Reservoir",
    location: "Bostanliq",
    about:
      "Mountain valleys open onto a broad reservoir formed by the Charvak Dam. Lookouts above the shore reveal the scale of the lake and the ridges that enclose it, while the settlements around the water offer different ways to experience the landscape.",
  },
  "tashkent-region/amirsoy": {
    name: "Amirsoy",
    location: "Bostanliq",
    about:
      "Gondolas climb from a modern mountain resort into the Western Tian Shan. In winter the slopes are used by skiers and snowboarders. In warmer months the same terrain opens up views of grassy ridges, forest, and distant summits.",
  },
  "tashkent-region/chimgan": {
    name: "Chimgan Mountains",
    location: "Bostanliq",
    about:
      "Rocky summits, green foothills, and mountain villages offer a change of pace from the capital. Ridge views are the main draw, and the scenery shifts from grassy slopes in warm weather to snow-covered peaks in winter.",
  },

  // Samarkand
  "samarkand/registan": {
    name: "Registan Square",
    location: "Historic Samarkand",
    about:
      "Three madrasas enclose this vast square: Ulugh Beg, Sher-Dor, and Tilla-Kari. From the plaza, their monumental portals compete for attention. Inside Tilla-Kari, the gilded mosque interior is a highlight in its own right.",
    source: UNESCO(603),
  },
  "samarkand/shah-i-zinda": {
    name: "Shah-i-Zinda",
    location: "Afrasiab hillside",
    about:
      "A steep stairway leads to a narrow avenue of mausoleums, where turquoise tiles, carved terracotta, and fine inscriptions reward a close look. The complex is also a place of pilgrimage, and its intimate scale feels very different from the open Registan.",
    source: UNESCO(603),
  },
  "samarkand/gur-e-amir": {
    name: "Gur-e-Amir",
    location: "Central Samarkand",
    about:
      "The ribbed blue dome marks the mausoleum of Amir Timur and members of his dynasty. The interior’s gilding, painted decoration, and carved stone make this one of the best places to see Timurid craftsmanship at close range.",
    source: UNESCO(603),
  },
  "samarkand/bibi-khanym-mosque": {
    name: "Bibi-Khanym Mosque",
    location: "Beside Siyob Bazaar",
    about:
      "Timur’s monumental congregational mosque was built on a scale that still comes across in its towering portal and broad courtyard. The giant stone Qur’an stand is easy to spot, and the nearby bazaar makes a natural second stop.",
    source: UNESCO(603),
  },
  "samarkand/bibi-khanym-mausoleum": {
    name: "Bibi-Khanym Mausoleum",
    location: "Opposite Bibi-Khanym Mosque",
    about:
      "Across the pedestrian street from the mosque, this octagonal mausoleum gives a more intimate view of the Timurid precinct. Its brick exterior and burial chamber complement the scale and decoration of the ensemble opposite.",
  },
  "samarkand/ulugh-beg-observatory": {
    name: "Ulugh Beg’s Observatory and Memorial Museum",
    location: "Kuhak Hill",
    about:
      "The surviving section of the observatory’s giant astronomical instrument descends into the hillside. The adjoining museum explains how Ulugh Beg and his scholars observed the sky and compiled the star tables that made the observatory famous.",
    source: UNESCO(603),
  },
  "samarkand/afrasiyab-museum": {
    name: "Afrasiab Museum and Archaeological Site",
    location: "Northern Samarkand",
    about:
      "The museum stands beside the remains of the city that preceded medieval Samarkand. Its Sogdian palace murals and archaeological finds offer a view of trade, diplomacy, and court life long before Timur’s capital took shape.",
  },
  "samarkand/rukhobod": {
    name: "Rukhobod Mausoleum",
    location: "Near Gur-e-Amir",
    about:
      "This compact brick mausoleum honors the scholar and mystic Burhoniddin Sogharji. Its spare exterior and quiet setting offer a natural pause on a walk through Samarkand’s Timurid monuments.",
  },
  "samarkand/siyob-bazaar": {
    name: "Siyob Bazaar",
    location: "Historic Samarkand",
    about:
      "Stalls near Bibi-Khanym Mosque sell rounds of Samarkand bread, dried fruits, nuts, spices, and sweets. Look for the stamped patterns on the bread and the different ways vendors arrange their produce under the market’s covered aisles.",
  },
  "samarkand/eternal-city": {
    name: "The Eternal City",
    location: "Silk Road Samarkand",
    about:
      "An open-air cultural complex with reconstructed streets, workshops, and courtyards drawing on architecture from across Uzbekistan. The appeal is in browsing the artisan spaces and watching the lanes and domes light up at dusk.",
  },

  // Bukhara
  "bukhara/poi-kalon": {
    name: "Poi Kalon",
    location: "Historic Bukhara",
    about:
      "The Kalon Minaret, Kalon Mosque, and Mir-i Arab Madrasa frame one of Bukhara’s most memorable spaces. Look up at the minaret’s bands of patterned brick, then cross the square to see how the blue domes change the skyline from the opposite side.",
  },
  "bukhara/ark": {
    name: "Ark of Bukhara",
    location: "Historic Bukhara",
    about:
      "The former seat of Bukhara’s rulers stands on a raised platform behind massive earthen walls. The entrance ramp gives a sense of the citadel’s scale, and exhibition spaces inside introduce the political and court life that once centered here.",
  },
  "bukhara/lyabi-hauz": {
    name: "Lyabi-Hauz",
    location: "Historic Bukhara",
    about:
      "A central pool anchors an ensemble of madrasas and a former Sufi lodge. Shaded seating and reflected façades make the square a good place to linger after walking through the old city’s shopping lanes.",
  },

  // Khorezm
  "khorezm/itchan-kala": {
    name: "Itchan Kala",
    location: "Khiva",
    about:
      "Khiva’s walled inner city gathers mosques, madrasas, palaces, and minarets into a walkable network of lanes. Once a stopping point before the desert crossing toward Persia, it still makes the old caravan city’s layout easy to read.",
    source: UNESCO(543),
  },
  "khorezm/kalta-minor": {
    name: "Kalta Minor",
    location: "Itchan Kala, Khiva",
    about:
      "The unfinished minaret beside Muhammad Amin Khan’s madrasa is recognizable by its unusually broad base and bands of turquoise tile. Its low, rounded profile makes it stand out even among Khiva’s many towers.",
  },
  "khorezm/juma-mosque": {
    name: "Juma Mosque",
    location: "Itchan Kala, Khiva",
    about:
      "A shaded prayer hall is supported by rows of carved wooden columns. The dim interior draws attention to the differences in carving, wood tone, and age from one column to the next.",
  },
  "khorezm/tash-hauli": {
    name: "Tosh Hovli Palace",
    location: "Itchan Kala, Khiva",
    about:
      "The palace’s courtyards, carved columns, and blue-and-white tilework reveal the decorative tastes of Khiva’s ruling court. The reception rooms and more private courtyards offer contrasting views of palace life.",
  },

  // Fergana
  "fergana/khudayor-khan-palace": {
    name: "Khudoyar Khan Palace",
    location: "Kokand",
    about:
      "The richly tiled façade and broad entrance of this palace recall the court of the Kokand Khanate. Its courtyards and surviving rooms reveal how patterns, color, and architectural scale were used to make an impression on arriving guests.",
  },
  "fergana/rishtan": {
    name: "Rishtan Ceramics",
    location: "Rishtan",
    about:
      "Family workshops carry on the local pottery tradition through throwing, painting, glazing, and firing. The blue and turquoise bowls are the most recognizable products, but seeing the work in progress explains why individual pieces vary so much.",
  },
  "fergana/yodgorlik": {
    name: "Margilan Silk Workshops",
    location: "Margilan",
    about:
      "Margilan’s workshops introduce the stages of silk production and the labor behind patterned atlas and adras fabrics. On a loom, the finished motifs emerge from threads dyed before weaving, making the technique easier to understand than it is from a shop display.",
  },

  // Andijan
  "andijan/jome-complex": {
    name: "Jami Complex",
    location: "Andijan",
    about:
      "This ensemble brings together a madrasa, minaret, and religious architecture in Andijan’s historic quarter. Its arched entrances and brick detail offer a closer look at the architectural traditions of the eastern Fergana Valley.",
  },
  "andijan/babur-park": {
    name: "Babur Memorial Park",
    location: "Bogishamol Hill, Andijan",
    about:
      "The landscaped park commemorates Babur, the poet and future founder of the Mughal Empire who was born in Andijan. Paths and gardens give the memorial a quieter setting above the city.",
    source: UT("r/andijan-region/"),
  },
  "andijan/andijan-bazaar": {
    name: "Andijan Central Bazaar",
    location: "Andijan",
    about:
      "The central market is a practical glimpse into life in the eastern Fergana Valley. Stalls of seasonal produce, breads, clothing, and household goods change the character of each aisle.",
  },

  // Namangan
  "namangan/mulla-kyrgyz": {
    name: "Mulla Kyrgyz Madrasa",
    location: "Namangan",
    about:
      "This early twentieth-century madrasa near the bazaar is an example of the city’s brick architecture. Its central arch and courtyard are hemmed in by an active urban neighborhood, making it easy to combine architecture and market life on one walk.",
  },
  "namangan/chartak": {
    name: "Chartak",
    location: "Namangan Region",
    about:
      "A foothill town known for mineral water and sanatoriums. The surrounding Chartaksoy Valley brings together orchards, quiet lanes, and rising hills, giving a trip to Chartak a slower rhythm than a visit to the regional capital.",
  },
  "namangan/akhsikent": {
    name: "Aksikent Ruins",
    location: "Namangan Region",
    about:
      "Earthen remains above the Syr Darya mark the site of an old Fergana Valley city. The scale of the earthworks and the position above the river help explain why the location mattered for settlement and trade.",
  },
  "namangan/babur-park": {
    name: "Babur Park",
    location: "Namangan",
    about:
      "A city park with shaded paths and planted gardens. It makes a relaxed stop between visits to the bazaar and historic buildings, especially if you want to spend time outdoors in the city itself.",
  },

  // Kashkadarya
  "kashkadarya/ak-saray": {
    name: "Ak-Saray Palace Ruins",
    location: "Shahrisabz",
    about:
      "Two towering portal piers are the most dramatic remains of Timur’s palace. Fragments of tilework hint at the decoration of the original entrance, while the open space between the piers gives a sense of how large the missing arch once was.",
  },
  "kashkadarya/dorut-tilovat": {
    name: "Dorut Tilovat",
    location: "Shahrisabz",
    about:
      "The Kok Gumbaz Mosque and nearby mausoleums form a Timurid religious ensemble around a shared courtyard. The blue dome and more intimate spaces give visitors a very different view of Shahrisabz from the monumental Ak-Saray ruins.",
  },
  "kashkadarya/dorus-saodat": {
    name: "Dorus Saodat",
    location: "Shahrisabz",
    about:
      "This dynastic funerary complex preserves mausoleum architecture associated with Timur’s family. Its surviving brick structures reveal the scale of the original precinct and give another perspective on the city’s Timurid history.",
  },

  // Surkhandarya
  "surkhandarya/sultan-saodat": {
    name: "Sultan Saodat",
    location: "Near Termez",
    about:
      "Successive generations built mausoleums for the Sayyids of Termez along this complex. Walking through the ensemble reveals changes in brickwork, ornament, and proportions from one building phase to the next.",
  },
  "surkhandarya/boysun-traditions": {
    name: "Boysun",
    location: "Surkhandarya",
    about:
      "Mountain villages and open valleys provide the setting for living traditions of song, ceremony, and craft. Boysun is best understood through the communities that sustain those traditions alongside the striking landscape.",
  },
  "surkhandarya/fayaz-tepe": {
    name: "Fayaz Tepe",
    location: "Old Termez",
    about:
      "The remains of a Buddhist monastery and stupa recall an era when Termez connected trading and religious networks across Central Asia. Low walls trace the rooms and courtyards, making the former complex’s layout visible on the ground.",
  },
  "surkhandarya/kirk-kiz": {
    name: "Kirk Kiz Fortress",
    location: "Near Termez",
    about:
      "Thick earthen walls, arched openings, and weathered rooms define this striking ruin. The building’s original function is debated, and its surviving plan makes that uncertainty part of the interest of visiting.",
  },

  // Jizzakh
  "jizzakh/jizzakh-station": {
    name: "Jizzakh Railway Station",
    location: "Jizzakh City",
    about:
      "The station links Jizzakh to Uzbekistan’s passenger rail network and is a starting point for trips beyond the city, a natural place to arrive before continuing toward Zaamin or other destinations in the region.",
  },
  "jizzakh/zaamin": {
    name: "Zaamin National Park",
    location: "Turkestan Range",
    about:
      "Juniper woods spread over steep slopes and open into rocky viewpoints. The appeal is in the changing landscape along the way, from shaded forest to clear panoramas across the valleys and higher ridges.",
  },
  "jizzakh/suffa-plateau": {
    name: "Suffa Plateau",
    location: "Zaamin",
    about:
      "An open upland above the forested slopes, with broad views of the Turkestan Range. The gradual shift from woods to exposed grassland makes it a natural companion to a visit to the national park.",
  },
  "jizzakh/aydar-arnasay": {
    name: "Aydar Lake",
    location: "Aydar–Arnasay lake system",
    about:
      "A broad expanse of water stretches into the steppe, with reed-fringed shorelines and long, open horizons. The lake system spans more than one region, and Jizzakh is one way to explore its eastern side.",
  },

  // Syrdarya
  "syrdarya/yogochli-sardoba": {
    name: "Yogochli Sardoba",
    location: "Mirzachul steppe",
    about:
      "A low brick dome shelters a cistern that collected water in a landscape where travelers could go long distances between reliable supplies. Its plain exterior belies how valuable this small piece of infrastructure was on the caravan route.",
  },
  "syrdarya/syr-darya-river": {
    name: "Syr Darya Riverbank",
    location: "Syrdarya Region",
    about:
      "The river bends through a flat landscape of fields, reeds, and open sky. Its quieter banks offer a view of the waterway that shapes the region’s scenery and agricultural life.",
    source: UT("r/syrdarya-region/"),
  },
  "syrdarya/gulistan-bazaar": {
    name: "Gulistan Central Bazaar",
    location: "Gulistan",
    about:
      "The regional capital’s market brings together produce, bread, and everyday goods from the surrounding plain, a direct link between the farmland outside town and the food sold in it.",
  },
  "syrdarya/old-khavos": {
    name: "Old Khavos",
    location: "Syrdarya Region",
    about:
      "This historic settlement site offers a glimpse of the older communities along the approaches to the Fergana Valley. The location is most meaningful as part of a regional itinerary that traces how people moved across the Mirzachul plain.",
    source: "https://exploreuzbekistan.uz/en/regions/sirdaryo/",
  },

  // Navoi
  "navoi/rabati-malik": {
    name: "Rabat-i Malik",
    location: "Near Navoi",
    about:
      "A tall, patterned brick portal stands where travelers once entered a caravanserai on the route between Bukhara and Samarkand. The surviving gate gives a sense of the scale of the complex and the care invested in its decoration.",
    source: UT("o/rabat-i-malik-caravanserai/"),
  },
  "navoi/rabati-malik-sardoba": {
    name: "Malik Sardoba",
    location: "Near Rabat-i Malik",
    about:
      "The domed cistern across from the caravanserai sheltered a water supply for travelers and animals. Seeing the two structures together explains how a stop in an arid stretch of the trade route could function.",
    source: UT("o/sardoba-in-uzbekistan/"),
  },
  "navoi/chashma": {
    name: "Nurata Chashma",
    location: "Nurata",
    about:
      "A spring anchors a precinct of religious buildings beneath a hill topped by fortress ruins. The short climb above the complex gives a broader view of the town and the dry foothills around it.",
  },

  // Karakalpakstan
  "karakalpakstan/savitsky-museum": {
    name: "Savitsky Museum",
    location: "Nukus",
    about:
      "The museum’s holdings bring together Karakalpak textiles and applied arts with a substantial collection of twentieth-century avant-garde paintings. The two collections tell different stories, and seeing them together is part of what makes the museum distinctive.",
  },
  "karakalpakstan/moynaq": {
    name: "Moynaq Ship Graveyard",
    location: "Former Aral Sea port",
    about:
      "Retired fishing boats sit on dry ground where a working harbor once stood. Their distance from today’s shoreline makes the retreat of the Aral Sea tangible and gives visitors a direct way into the town’s history.",
  },
  "karakalpakstan/ayaz-kala": {
    name: "Ayaz Kala",
    location: "Ellikqala District",
    about:
      "Weathered earthen fortifications stand on elevated ground above the desert. From below, the walls blend into the ridges. From above, the open views make the forts’ commanding positions clear.",
  },
};
