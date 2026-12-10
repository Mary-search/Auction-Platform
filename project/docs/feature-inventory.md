# Feature Inventory — Domaine de l'État (Salle des Ventes Virtuelle Domaniale)

This document catalogs every screen, UI element, displayed data point, implied interaction, and design token extracted directly from the 17 reference images in `/design-references/`.

---

## 0. Global Design System & Design Tokens

### Color Palette
- **Primary Dark Navy (Brand / Primary CTA / Sidebar / Footer):** `#0A1628` / `#0B172A` (buttons, dark navbar/admin sidebar, footer background, active radio card border)
- **Primary Dark Navy Hover:** `#15243D`
- **Accent Emerald Green (Brand Highlight / Verified / Winning / Live):** `#10B981` / `#059669` (hero "Virtuelle" text `#10B981`, live pulse dot, winning border & badges `#10B981` / `#D1FAE5` bg / `#065F46` text)
- **Admin Gold / Amber Accent (Admin Logo & Headers):** `#D4AF37` / `#EAB308` (admin portal emblem, warning badges)
- **Outbid / Warning Amber:** `#F59E0B` / `#D97706` (`#FEF3C7` background, `#92400E` text, `#F59E0B` border for "Enchère dépassée !", KYB pending card, "Renchérir" CTA `#D97706`)
- **Urgent / Countdown / Error Red:** `#EF4444` / `#DC2626` (`#FEE2E2` background, `#991B1B` text for `< 1 min` countdown `00:00:45`, notification badge dot, "Infructueux" / "Surpassé" badges, delete buttons)
- **Info / Scheduled Blue:** `#3B82F6` / `#2563EB` (`#DBEAFE` background, `#1E40AF` text for "Programmée")
- **Page Background (Public / User):** `#F8FAFC` (cool off-white / slate-50)
- **Card / Surface Background:** `#FFFFFF`
- **Muted / Input / Table Header Surface:** `#F1F5F9` / `#F8FAFC`
- **Borders:** `#E2E8F0` (cards, inputs, dividers), `#CBD5E1` (stronger inputs)
- **Text Primary:** `#0F172A` (headings, prices)
- **Text Secondary:** `#475569` / `#64748B` (subtitles, metadata, labels)
- **Text Muted:** `#94A3B8` (placeholders, timestamps)

### Typography
- **Primary Sans Font:** `Inter`, system-ui, sans-serif (clean geometric/neo-grotesque sans used across headings, labels, navigation, tables, forms)
- **Monospace / Tabular Figures:** `JetBrains Mono` or `tabular-nums` CSS (`font-mono` / `font-variant-numeric: tabular-nums`) used for Lot IDs (`LOT #V-2024-892`), prices (`450 000 MAD`, `145 000 MAD`), countdown timers (`04:12:35`, `00:00:45`), reference numbers (`#SEANCE-2025/12-RBT`), and numeric inputs.
- **Type Scale:**
  - Hero Display: `48px`–`56px` (`text-5xl`), ExtraBold (`800`), tight leading (`1.1`)
  - Page H1: `28px`–`32px` (`text-2xl` / `text-3xl`), Bold (`700`)
  - Section H2: `20px`–`24px` (`text-xl` / `text-2xl`), Bold (`700`)
  - Card Title: `16px`–`18px` (`text-base` / `text-lg`), SemiBold/Bold (`600`–`700`)
  - Body / Form Labels: `13px`–`14px` (`text-sm`), Regular/Medium (`400`–`500`)
  - Eyebrow / Table Headers / Micro-labels: `11px`–`12px` (`text-xs`), SemiBold (`600`), uppercase, tracking-wider (`0.05em`)

### Spacing, Radius & Elevation
- **Container Max Width:** `1280px` (`max-w-7xl`) centered with `px-4 sm:px-6 lg:px-8`
- **Border Radius:**
  - Cards / Modals: `12px`–`16px` (`rounded-xl` / `rounded-2xl`)
  - Inputs / Buttons: `8px` (`rounded-lg`)
  - Badges / Pills: `9999px` (`rounded-full`) or `6px` (`rounded-md`) for lot code tags
- **Shadows:**
  - Cards: subtle `0 1px 3px rgba(15, 23, 42, 0.06), 0 1px 2px rgba(15, 23, 42, 0.04)` (`shadow-sm`), hover `shadow-md`
  - Modals: `0 25px 50px -12px rgba(15, 23, 42, 0.35)` (`shadow-2xl`) with dark backdrop (`bg-slate-900/60 backdrop-blur-sm`)

---

## 1. Shared Public Chrome (Navbar & Footer)
Present across `accueil.png`, `liste-lots-*.png`, `detail-lot-*.png`, `creation-compte.png`, `inscription-*.png`, `compte.png`, `demande-vente.png`, `paiement.png`.

### Public Header (`<header>`)
- **UI Elements:**
  - Brand Block (left): Dark navy rounded-square icon (building/pillars icon) + bold text `Domaine de l'État` + uppercase subtitle `ROYAUME DU MAROC`
  - Primary Nav Links (center):
    - `Accueil` (underlined when active)
    - `Biens mobiliers ⌄` (dropdown menu of categories: Matériel réformé, Bijoux, Animaux réformés, Épaves maritimes, Épaves terrestres, Véhicules & Matériel Roulant, Mobilier & Bureautique, Informatique)
    - `Demande de vente`
    - `FAQ`
    - `Contact`
  - Right Utility Cluster:
    - Language Switcher pill: `FR` | `AR` (white active pill inside `#F1F5F9` track)
    - Notification Bell icon button with red unread indicator dot (opens notifications dropdown/popover)
    - User Profile icon button (links to `/compte/` when authenticated, or login/account menu)
    - Primary CTA button: `Se connecter` (dark navy pill/rounded-lg button when logged out; when logged in, user badge/dropdown + account access)
- **Implied Interactions:** Dropdown toggle on `Biens mobiliers`, language switch FR/AR, notification popover toggle, login modal/page navigation.

### Public Footer (`<footer>`)
- **UI Elements:**
  - Dark navy (`#0A1628`) full-width container
  - Top row:
    - Left: White outline building icon + `Domaine de l'État`
    - Right: Links `Mentions Légales`, `Conditions Générales`, `Paiement Sécurisé TGR/CMI`, `Plan du site`, `Contact`
  - Subtle horizontal divider (`border-slate-800`)
  - Bottom centered copyright: `© 2026 Direction des Domaines de l'État - Royaume du Maroc. Tous droits réservés.`

---

## 2. Screen-by-Screen Inventory

### Screen 1: Public Home Page
- **Source Image:** `accueil.png`
- **UI Elements & Sections:**
  1. **Hero Section:**
     - Subtle watermark collage background (faded vehicles, equipment, appliances on the right)
     - Green-tinted pill badge: shield-check icon + `PLATEFORME OFFICIELLE DE L'ÉTAT`
     - Display Headline: `La Salle des Ventes` (navy) `Virtuelle` (emerald green `#10B981`) `Domaniale` (navy)
     - Lead paragraph explaining transparent Moroccan state auctions for movable goods, vehicles, and professional equipment
     - 2 CTA buttons: Primary dark navy `Découvrir les lots →` + Secondary outline/white `Comment ça marche ? (?)`
     - 2 KPI stat blocks separated by vertical divider: `+2,500` (`LOTS ACTIFS`) and `100%` (`TRANSPARENCE`)
  2. **Featured Lots Section ("Lots en enchère"):**
     - Section title `Lots en enchère`, subtitle `Découvrez les lots phares actuellement aux enchères.`, right link `Voir tout l'inventaire →`
     - Asymmetric Bento Grid:
       - **1 Large Featured Card (Left, spans 2 cols / full height):**
         - High-res photo with top-right dark translucent countdown pill (`🕒 04:12:35`)
         - Lot code (`LOT-2024-V-089`) + Category pill (`VÉHICULE` in emerald-tinted badge)
         - Title (`Mercedes-Benz Classe S 400d 4MATIC`)
         - Divider + bottom row: `Enchère actuelle` label + large monospace emerald price (`450 000 MAD`)
       - **2 Medium Top-Right Cards:**
         - Photo + Lot code (`LOT-2024-I-012`, `LOT-2024-F-118`) + Truncated title (`Parc Ordinateurs Réformés &...`, `Lot Mobilier de Bureau & Chaises...`) + Current bid (`100k MAD`, `42k MAD`) + Countdown icon & short time (`45m` in amber, `3j` in slate)
       - **1 Wide Bottom-Right Card (spans 2 sub-cols):**
         - Wide photo + Lot code (`LOT-2024-B-205`) + Title (`Lot Photocopieurs & Imprimantes Professionnelles`) + Current bid (`65k MAD`) + Countdown (`2j`)
  3. **Explore by Category Section ("Explorer par catégorie"):**
     - Green pill badge: grid icon + `NOMENCLATURES DOMANIALES`
     - Title `Explorer par catégorie`, subtitle `Accédez directement aux ventes domaniales selon la nature des biens.`, right link `Toutes les catégories →`
     - 5-column equal card grid:
       1. `Matériel réformé` (top-left dark overlay badge `Informatique`, description, footer link `Voir les lots >`)
       2. `Bijoux` (badge `Précieux`)
       3. `Animaux réformés` (badge `Élevage`)
       4. `Épaves maritimes` (badge `Maritime`)
       5. `Épaves terrestres` (badge `Véhicules`)
- **Implied Interactions:** Click "Découvrir les lots" -> `/lots/`; click "Comment ça marche ?" -> smooth scroll / FAQ modal; click any featured lot card -> `/lots/<lot_code>/`; click any category card -> `/lots/?category=<slug>`; live countdown ticking on featured cards.

---

### Screen 2: Auction Lot Catalog — Logged Out
- **Source Image:** `liste-lots-deconnecté.png`
- **UI Elements & Sections:**
  1. **Session Hero Banner (Dark Navy `#0A1628`):**
     - Top meta row: Green pill `● Salle Ouverte / En Direct`, Dark pill `6 Lots en cours`, Location icon + `Parc DDE, Rabat & Casablanca`
     - Title: `Vente aux Enchères Publique - Mobilier, Informatique & Véhicules`
     - Subtitle: `Session officielle #2024-MAR-08`
     - Right side: Dark bordered box with clock icon, `CLÔTURE GLOBALE DANS`, large white monospace timer `02:45:18`
     - Bottom bar inside/below banner right: Search input (`🔍 Rechercher marque, lot...`) + Sort dropdown (`Trier: Offre croissante ⌄`)
  2. **Left Filter Sidebar (`FILTRES DE RECHERCHE` + `Réinitialiser` link):**
     - `CATÉGORIE DE BIEN`: Checkboxes with item count badges (`Véhicules & Matériel Roulant [2]`, `Mobilier & Bureautique [2]`, `Matériel Informatique & Télécoms [1]`)
     - `STATUT DE LA VENTE`: Radio buttons (`Toutes les ventes`, `En cours (En direct)` with green dot when selected, `À venir (Prochainement)`, `Clôturée`)
     - `LOCALISATION`: Region `<select>` (`Rabat-Salé-Kénitra`) + interactive location filter pills (`Parc DDE Rabat (4) ×` dark active pill, `Parc DDE Casa (2)`, `Tanger`)
     - `DATE DE VENTE`: Segmented preset buttons (`Aujourd'hui`, `Cette semaine` active dark, `Ce mois-ci`) + `Du` and `Au` date inputs (`01/03/2024` – `15/03/2024`) with calendar icons
     - `PLAGE DE PRIX (MAD)`: Range summary (`60k - 250k`), interactive range slider, `Min` (`60000 MAD`) & `Max` (`250000 MAD`) inputs
     - Primary button: `✓ Appliquer les filtres`
  3. **Main Catalog Area:**
     - Header bar: `CATALOGUE DES LOTS EN ADJUDICATION DIRECTE (Affichage de 6 lots)` + live status indicator `● Flux des offres synchronisé en temps réel`
     - 3-column grid of Lot Cards (6 shown), each containing:
       - Top bar: Monospace lot tag (`LOT #V-2024-892`), sub-category badge (`Moto Administrative`, `Pick-up 4x4`, `Berline`, etc.), Wishlist heart icon button (`♡`)
       - Photo container: Optional top-left dark translucent pill (`Mise à prix: 160 000 MAD`), bottom-right dark translucent location/ref pill (`DDE Rabat • Réf. 892-A`)
       - Title (bold) + Subtitle/entity (`Escorte Officielle & Sécurité Routière`, `Service des Eaux et Forêts • 4WD Boîte Manuel`, etc.)
       - 3-column specs box (`#F8FAFC` rounded): e.g. `Année / Kilométrage / État` (`2021`, `32 400 km`, `● Très Bon` green or `● Bon État` amber) or `Nombre / Composition / État` or `Quantité / Équipement / État`
       - Bid info row: `DERNIÈRE OFFRE` + large monospace price (`145 000 MAD`), right side `12 offres` + `Pas min. +1 000 MAD`
       - Full-width dark CTA button: `[→] Se connecter pour enchérir`
       - Bottom link: `Détails & Historique >`
- **Implied Interactions:** Live search, sort order change, facet filtering (HTMX partial grid refresh), reset filters, toggle wishlist (prompts login if unauthenticated), navigate to login or lot detail.

---

### Screen 3: Auction Lot Catalog — Logged In (Live Bidding Cards)
- **Source Image:** `liste-lots-connecté.png`
- **Differences & Additions over `liste-lots-deconnecté.png`:**
  - **Card States:**
    1. **Leading State (Card 1 - BMW R 1250 GS):** Emerald green border (`border-emerald-500`), top-left green badge on photo `✓ ✔ Vous menez`.
    2. **Neutral Live State (Cards 2, 4, 5, 6):** Standard border, `Mise à prix: ... MAD` badge on photo.
    3. **Outbid State (Card 3 - Volkswagen Passat):** Amber/yellow border (`border-amber-400`) & subtle warm tint, top-left amber badge on photo `⚠ Enchère dépassée !`, amber `Renchérir 🔨` button instead of dark navy.
  - **Inline Bidding Controls on Every Card:**
    - Replaces `Se connecter pour enchérir` with:
      - Caution calculation row: `Caution (10%)` + `OBLIGATOIRE` micro-badge + right-aligned calculated deposit (`14 600 MAD`, `18 400 MAD`, `11 100 MAD`, etc.)
      - Inline bid form: Numeric input pre-filled with `current_bid + min_increment` (e.g. `146000`) + button `Miser 🔨` (dark navy) or `Renchérir 🔨` (amber when outbid)
- **Implied Interactions:** Typing a bid amount dynamically updates the displayed 10% `Caution` amount (Alpine.js); clicking `Miser` / `Renchérir` submits bid via WebSocket/HTMX and updates card status, bid count, and other connected users in real time; clicking `♡` toggles watchlist favorite.

---

### Screen 4: Lot Detail & Live Bidding — Logged Out
- **Source Image:** `detail-lot-deconnecté.png`
- **UI Elements & Sections:**
  - Top action/breadcrumb bar: `← Retour aux lots / LOT #V-2024-892`
  - Page Title: `Détail du Lot & Enchères en Direct` + right status pill `● Enchère en direct`
  - **2-Column Layout (~65% left / ~35% right):**
    - **Left Column:**
      1. **Media Gallery Card:** Main image with prev (`<`) and next (`>`) circular overlay buttons, bottom-right image counter badge (`1 / 3`), bottom row of clickable thumbnail images (active thumbnail has dark navy border).
      2. **Spécifications Techniques Card:** Section title `Spécifications Techniques`, 3-column × 2-row spec grid (`Marque / Modèle: Peugeot 508`, `Année: 2019`, `Kilométrage: 85,430 km`, `Motorisation: Diesel - 2.0 HDi`, `État Général: 🔧 Bon État` amber pill, `Localisation: Parc DDE, Rabat`), divider, download link `⬇ Télécharger le rapport d'expertise complet (PDF)`.
    - **Right Column (Sticky Bidding Panel):**
      1. **Main Bidding Gate Card:**
         - Top row: `STATUT DU LOT` + green pill `● Consultation Ouverte`
         - `MISE À PRIX INITIALE`: `120 000 MAD`
         - Key-value list: `Début de l'enchère` (`15 Novembre 2026 à 10:00`), `Clôture des offres` (`22 Novembre 2026 à 18:00`), `Caution requise` (`10% (De chaque nouvel offre)`)
         - Amber alert box: `⚠ Vous devez être connecté et inscrit à la vente pour pouvoir porter une enchère ou déposer votre caution.`
         - Primary CTA: `Participer à la vente →`
         - 2 Secondary side-by-side outline buttons: `Se connecter` | `Créer un compte`
      2. **Legal Deposit Info Card:** Shield-check icon + `Garantie & Caution Légale` + `Dépôt d'une caution préalable proportionnelle à l'offre est requis`.
- **Implied Interactions:** Gallery prev/next & thumbnail switching, PDF expertise download, login/register navigation.

---

### Screen 5: Lot Detail & Live Bidding — Logged In
- **Source Image:** `detail-lot-connecté.png`
- **Differences & Additions over `detail-lot-deconnecté.png`:**
  - **Right Column Active Bidding Card:**
    - Top row: `TEMPS RESTANT` + urgent red/pink countdown pill `🕒 00:00:45` (when < 5 mins, or standard style when longer)
    - Center hero price block: `OFFRE ACTUELLE`, large `145 000 MAD`, status pill `✓ Vous êtes le meilleur enchérisseur` (or outbid / neutral pill)
    - Divider + centered `INCRÉMENT MINIMUM: 1 000 MAD`
    - `Montant de l'offre` input (prefix `MAD`, value `146 000`, right helper `Pas: +1 000 MAD`)
    - `Caution proportionnelle` label + amber `10% Obligatoire` badge + computed read-only box `14 600 MAD (Garantie séquestrée)`
    - Full-width primary button: `Confirmer et Miser 🔨`
  - **Bid History Card (`Historique des Mises` + `12 Mises`):**
    - List of recent bids:
      - Highlighted row for current winning bid: `VOUS` dark badge (or `Autre` gray badge), `145 000 MAD`, timestamp `10:45:12`, green `GAGNANT` pill (or gray `DÉPASSÉ` pill)
      - Previous bids listed below in reverse chronological order (`144 000 MAD` `10:44:05` `DÉPASSÉ`, `142 000 MAD` `10:43:20` `DÉPASSÉ`).
- **Implied Interactions:** Live WebSocket countdown & bid feed updates, real-time proportional deposit calculation, bid validation (minimum increment, balance/status checks), anti-sniping or instant feedback toast/alert.

---

### Screen 6: Account Type Selection
- **Source Image:** `creation-compte.png`
- **UI Elements:**
  - Breadcrumb: `Accueil / Créer un compte`
  - Title: `Créer un compte`, subtitle: `Les champs obligatoires contiennent *` (red asterisk)
  - Centered card (`Vous êtes :`):
    - Radio Option 1 (selected with thick `#0A1628` border): `Particulier` — `Citoyen marocain ou résident souhaitant participer aux enchères pour son compte propre`
    - Radio Option 2: `Entreprise marocaine` — `Société de droit marocain immatriculée au registre du commerce (RC)`
    - Footer row: `Retour à l'accueil` link (left) + `Valider` dark navy button (right)
- **Implied Interactions:** Selecting option 1 routes to Individual Registration (`/comptes/inscription/particulier/`); selecting option 2 routes to Company Registration (`/comptes/inscription/entreprise/`).

---

### Screen 7: Individual Account Registration (Particulier)
- **Source Image:** `inscription-particulier.png`
- **UI Elements & Sections:**
  - Breadcrumb `Accueil / Inscription Particulier`, Title `Création de Compte Particulier`, subtitle `Direction des Domaines de l'État - Espace réservé aux Personnes Physiques (Citoyens marocains et résidents étrangers)`, right badge `🛡 Portail Officiel Sécurisé`.
  - Stepper bar: `1 ÉTAPE 1 Identification & Mon e-ID` | `2 ÉTAPE 2 Identifiants de Connexion`.
  - **Left Column (Form):**
    1. **Card 1 — Identification Numérique Nationale (Mon e-ID / CNIE):**
       - Green status badge: `● Authentifié par la DGSN / Mon e-ID`
       - Inner box: `TIERS DE CONFIANCE NATIONAL (DGSN)` + button `✓ S'authentifier avec Mon e-ID (CNIE 2.0)`
       - Synced e-ID Data Preview Box (green border & `Synchronisé` badge) showing bilingual (FR/AR) fields: Type de document (`CNIE 2.0 (Biométrique)`), N° carte nationale (`AB •••• 89`), Prénom FR (`Mehdi`) & AR (`المهدي`), Nom FR (`BENJELLOUN`) & AR (`بن جلون`), Date de naissance (`14/08/1988`), Genre/Sexe toggle (`Homme (M)` | `Femme (F)`), Nationalité (`Marocaine`), Pays (`Maroc`), Date d'expiration (`28/05/2032`), Statut vérification (`● Conforme DGSN`), Adresse postale FR & AR.
    2. **Card 2 — Identifiants de Connexion & Sécurité:**
       - `Email de connexion *`, `Téléphone mobile (vérification SMS / OTP pour les enchères) *` with helper note, `Mot de passe *` + `Confirmation du mot de passe *`, live Password Strength Meter (`Force du mot de passe : Robuste` `100%` green progress bar + rule hint).
    3. **Card 3 — Consent & Submit:**
       - 2 checkboxes: Honor declaration + CGU/CNDP privacy acceptance
       - Buttons: `Enregistrer le brouillon` (secondary outline) + `Créer mon Compte →` (primary dark navy)
  - **Right Column (Sticky Info Sidebar):**
    - `ⓘ MODALITÉS D'ACCÈS PARTICULIER` with 2 feature blocks (`1. Validation Immédiate via Mon e-ID`, `2. Participation aux Enchères Grand Public`)
    - `📄 PRÉREQUIS & ÉLÉMENTS REQUIS` bullet list (CNIE biométrique / Carte de Séjour, Compte bancaire / moyen de paiement au Maroc, Numéro mobile actif pour OTP).
- **Implied Interactions:** Simulated Mon e-ID verification/sync action (auto-populates citizen fields or allows manual fallback/edit in dev), live password strength calculation, draft saving, form validation, account creation.

---

### Screen 8: Company Account Registration (Entreprise)
- **Source Image:** `inscription-entreprise.png`
- **UI Elements & Sections:**
  - Breadcrumb `Accueil / Inscription Entreprise`, Title `Création de Compte Entreprise & Adhésion`, subtitle, right badge `🛡 Portail Officiel Sécurisé`.
  - Stepper bar: `1 ÉTAPE 1 Informations & Adresse` | `2 ÉTAPE 2 Identifiants de Connexion` | `3 ÉTAPE 3 Représentant Légal & e-ID`.
  - **Left Column (4 Cards):**
    1. **Card 1 — Informations de l'Entreprise:**
       - `Forme Juridique *` (select: SARL, SA, SAS, SNC, Auto-entrepreneur, etc.), `Identifiant Commun de l'Entreprise (ICE) *` (15 digits), `Raison Sociale / Dénomination Complète *`, `N° Registre de Commerce (RC) *`, `Tribunal de Commerce / Ville RC *` (select), `Identifiant Fiscal (IF) *`, `Numéro d'affiliation CNSS`, `Secteur d'activité principal *` (select).
    2. **Card 2 — Coordonnées & Siège Social:**
       - `Adresse du siège social (Ligne 1) *`, `Complément d'adresse (Ligne 2)`, `Ville *`, `Code Postal *`, `Téléphone standard fixe *`, `Email officiel de l'entreprise *`.
    3. **Card 3 — Identifiants de Connexion & Sécurité:**
       - `Email Administrateur (Identifiant de connexion) *`, `Mot de passe *`, `Confirmation du mot de passe *`, Password Strength bar.
    4. **Card 4 — Identification du Représentant Légal:**
       - `● Vérifié par la DGSN / Mon e-ID` badge, `S'authentifier avec Mon e-ID (CNIE 2.0)` button, `Nom & Prénom du Représentant Légal`, `N° CNIE (Carte Nationale)`, `Qualité / Mandat Social *` (select: Gérant / Dirigeant Légal, PDG, Mandataire), `Téléphone Mobile Sécurisé (OTP) *`.
    5. **Card 5 — Consent & Submit:**
       - 2 checkboxes + `Enregistrer le brouillon` + `Créer le Compte Entreprise & Accéder aux Enchères →`.
  - **Right Column (Sticky Info Sidebar):**
    - `ⓘ MODALITÉS & ACCÈS PROFESSIONNEL` (`1. Validation Manuelle Préalable`, `2. Accès Intégral & Lots Professionnels`)
    - `ASSISTANCE DÉDIÉE AUX ENTREPRISES`: Phone `+212 (0) 5 37 21 50 00`, Email `adjudication.entreprises@finances.gov.ma`, Link `Consulter le guide de l'adjudicateur professionnel (PDF) →`.

---

### Screen 9: User Account Dashboard
- **Source Image:** `compte.png`
- **UI Elements & Sections:**
  - **Left Sidebar (`w-64`):**
    - User mini-card: Avatar, `Mon compte`, orange dot `● Vérification KYB en cours`
    - Nav menu:
      - `Tableau de bord` (active dark navy pill)
      - `Mes informations`
      - `Mes paiements`
      - `Mes lots remportés`
      - `Mes Offres`
      - `Mes documents`
      - `Favoris`
    - Bottom pinned links: `Aide`, `Déconnexion` (red text)
  - **Main Content Area:**
    - **Top 3 KPI Cards:**
      1. `Mes Enchères`: `12 Totales`, green pill `3 en cours`
      2. `Cautions Validées`: `45K MAD` (emerald text), pill `TGR / CMI`
      3. `Dossier KYB` (amber border): `Vérification identité requise`, amber pill `En cours`
    - **Bottom 2-Column Area:**
      - **Left (`Enchères en cours` + `Voir tout` link):**
        - Horizontal active bid cards: Thumbnail with Lot code overlay (`Lot #RBA-1024`, `Lot #INF-504`), title, description, status pill (`Vous menez` green / `Surpassé` red-pink), `VOTRE OFFRE` / `OFFRE ACTUELLE` amount (`1,250,000 MAD` / `18,500 MAD`), countdown badge (`02h 45m 12s` amber / `1J 05h 20m` plain), CTA button (`Surenchérir` solid dark navy or outline).
      - **Right (`ACTIVITÉ RÉCENTE`):**
        - Timeline feed items with icon circles:
          - Green check: `Caution validée` — `Transfert TGR de 10,000 MAD confirmé.` (`Il y a 2 heures`)
          - Red trend-down: `Enchère surpassée` — `Quelqu'un a surenchéri sur le Lot #VEH-882.` (`Hier, 14:30`)
          - Dark user: `Inscription validée` — `Bienvenue sur le portail des Domaines de l'État.` (`Il y a 3 jours`)
- **Implied Interactions:** Every sidebar tab (`Mes informations`, `Mes paiements`, `Mes lots remportés`, `Mes Offres`, `Mes documents`, `Favoris`, `Aide`, `Déconnexion`) switches to/renders its corresponding view; `Surenchérir` opens quick bid modal or navigates to lot detail.

---

### Screen 10: Sale Request Submission (Demande de vente)
- **Source Image:** `demande-vente.png`
- **UI Elements & Sections:**
  - Breadcrumb `Accueil / Demande de vente`, Title `Demande de Mise en Vente aux Enchères`, subtitle, `🛡 Portail Officiel Sécurisé` badge.
  - Stepper bar: `1 ÉTAPE 1 Administration & Origine` | `2 ÉTAPE 2 Description des Biens` | `3 ÉTAPE 3 Pièces Justificatives`.
  - **Left Column (4 Cards):**
    1. `1. Administration Destinataire & Origine des Biens`: `Administration destinataire *` (select: Délégation des Domaines de l'État - Rabat, Casablanca, etc.), `Source / Origine des produits *` (6 check/radio boxes: Confiscation judiciaire, Succession vacante, Bien abandonné / Épave, Réforme administrative, Saisie douanière, Autre origine légale), `Référence du dossier / Jugement / PV *`, `Date de la décision / constatation *`.
    2. `2. Informations sur le Demandeur / Entité`: `Nom complet / Raison sociale *`, `CIN / ICE *`, `Téléphone *`, `Email *`.
    3. `3. Description des Produits / Lots à Vendre`: `Catégorie des biens *` (6 checkboxes: Véhicules & Matériel Roulant, Immobilier & Foncier, Mobilier & Bureautique, Matériel Informatique, Matériel réformé, Autres), `Lieu de stockage / Localisation actuelle *`, `Description détaillée des biens *` (textarea).
    4. `4. Documents & Pièces Justificatives`: Drag-and-drop file upload dropzone (`PDF, JPG, PNG max 10 Mo par fichier`) + `PIÈCES ATTENDUES DANS LE DOSSIER` checklist (`Fiches descriptives ou techniques des biens [Obligatoire]`, `Inventaire détaillé des biens [Obligatoire]`, `Photos des produits [Recommandé]`).
    5. Consent checkboxes + `Enregistrer le brouillon` + `Soumettre la demande de vente →`.
  - **Right Column:** `ⓘ MODALITÉS DE SOUMISSION` (`1. Examen du Dossier`, `2. Expertise & Évaluation`) + `ASSISTANCE DÉDIÉE` contact & PDF guide link.

---

### Screen 11: Checkout & Payment (Paiement)
- **Source Image:** `paiement.png`
- **UI Elements & Sections:**
  - Back breadcrumb: `← Retour à mes enchères remportées / RÈGLEMENT LOT #M-2024-104`
  - Title: `Règlement & Sécurisation de l'Adjudication`
  - Stepper bar: `1 Choix du mode de règlement` | `2 Validation & Reçu officiel`
  - **Left Column (Payment Card):**
    - Header: `💳 Paiement par carte bancaire`
    - Radio Option 1 (selected): `Carte Bancaire (Marocaine & Internationale - CMI)` with badges `CMI`, `VISA`, `MASTERCARD`, SSL description, `Numéro de carte` (lock icon), `Nom du titulaire`, `Date d'expiration` (`MM / AA`), `Code CVV` (`•••`).
    - Radio Option 2: `Paiement en Agence / Espèces (Wafacash, Cash Plus ...)` — generates reference code + QR code slip to pay within 48h across 6,000+ partner agencies.
    - Checkbox accepting CGV + accuracy certification.
    - Full-width CTA: `🔒 Confirmer et Procéder au Règlement Sécurisé`
    - Trust note: green check `Paiement 100% sécurisé et conforme aux normes du Ministère de l'Économie et des Finances.`
  - **Right Column (Won Lot Summary Card):**
    - Top header: `RÉCAPITULATIF DU LOT REMPORTÉ` + green pill `#M-2024-104`
    - Lot image with bottom-left overlay title (`Moto BMW R 1250 GS Adventure`)
    - Specs: `Marque / Modèle`, `Année`, `Kilométrage`, `État Général` (green pill `✓ Très Bon État`), `Localisation d'enlèvement`
    - `DÉCOMPTE FINANCIER OFFICIEL`:
      - `Montant d'adjudication (Offre retenue)`: `145 000 MAD`
      - `Frais d'adjudication (10%)`: `+ 14 500 MAD`
      - `Caution déjà consignée ⓘ`: `- 15 000 MAD` (green text)
      - Divider
      - `Total Net à Régler`: `144 500 MAD` + `TVA et taxes comprises`
- **Implied Interactions:** Switching between CMI Card & Cash Agency payment toggles form fields; submitting processes payment and advances to Step 2 (`Validation & Reçu officiel` with downloadable official adjudication receipt / QR code slip).

---

### Screen 12: Admin — Inventory & Assets List
- **Source Image:** `admin-liste-biens.png`
- **UI Elements & Sections:**
  - **Admin Left Sidebar (`#0A1628`, `w-64`):**
    - Brand: Gold square badge + `ROYAUME DU MAROC` / `Domaines de l'État` / `PORTAIL D'ADMINISTRATION`
    - Nav items: `Inventaire & Biens` (active), `Constitution des Lots`, `Ventes aux Enchères`, `Restitutions & Sorties`, `Rapports & Audit`, `Paramètres`
    - Footer status: green dot `SYSTÈME SOUVERAIN` + `v4.8.2`
  - **Admin Top Header:** Breadcrumb (`📁 Direction Générale > Registre d'Actifs Publics`), Notification bell (green dot), User pill (`M. Benjelloun` + avatar).
  - **Page Header:** Eyebrow `ADMINISTRATION GÉNÉRALE / INSTITUTION PUBLIQUE / PARC & DISPOSITION DOMANIALE`, Title `Gestion du Parc & Disposition des Biens Saisis`, Subtitle, Action buttons: `+ Ajouter un nouveau bien` (dark navy) + `🗑 Supprimer la sélection` (soft red outline/fill).
  - **4 KPI Cards:**
    1. `ACTIFS DÉPOSÉS`: `384 articles`
    2. `PRÊTS POUR ALLOTISSEMENT` (green border): `48 éligibles`
    3. `À RESTITUER (MAINLEVÉE)`: `14 dossiers`
    4. `RÉFORMÉS / NON ADMISSIBLES`: `22 articles`
  - **Filter Bar:** Search icon input, Status pill tabs (`Tous (384)`, `Eligible Vente aux enchères (48)`, `Restitution (14)`, `Réformé (22)`, `Adjugé (2)`), Dropdowns (`Toutes Catégories`, `Toutes Origines Juridiques`).
  - **Data Table:** Columns: Checkbox + `#`, `DÉSIGNATION & IDENTIFIANT SAISIE` (thumb, title, ref code, specs), `CATÉGORIE / ORIGINE`, `STATUT & DISPOSITION RÉGLEMENTAIRE` (inline status selector dropdown for eligible items, or status pill + adjudicataire/bon de sortie details), `PRIX ESTIMÉ` (`MAD`), `ACTION` (trash/delete icon, click row to inspect/edit).
  - **Admin Footer:** `Direction des Domaines de l'État • Ministère de l'Économie et des Finances` | `Sécurité Transactionnelle SSL / HSM | Audits Réglementaires | Assistance Administrative`.

---

### Screen 13: Admin — Add/Edit Asset Modal
- **Source Image:** `admin-popup-bien.png`
- **UI Elements:**
  - Overlay modal over dimmed background.
  - Dark navy modal header: Gold icon + `Enregistrement & Fiche d'Inventaire d'un Nouveau Bien` + green ref badge `INV-2025-084` + close (`×`) button.
  - Step progress bar: `1 Identification & Origine` | `2 Caractéristiques & État` | `3 Estimation & Affectation` | `4 Pièces Jointes & Photos` (`Étape 1 sur 4`).
  - **Section 1 (Identification Générale & Origine Juridique):** `Désignation complète *`, `Catégorie d'actif réglementaire *`, `Quantité & Unité d'inventaire *`, `Origine Juridique / Provenance *`, `N° PV de Saisie`, `Date d'entrée en dépôt domanial *`, `Lieu de stockage` (depot select + exact bay/box input).
  - **Section 2 (Caractéristiques Générales & État Physique):** 5 radio pills for condition (`Neuf / Scellé intact`, `Bon état fonctionnel`, `État d'usage normal`, `Endommagé / Réparable`, `Inapte / Hors d'usage`), `Marque / Fabricant / Éditeur`, `N° de Série / Réf. Modèle / N° Inventaire`, `Dimensions / Poids / Spécifications techniques`, `Description détaillée & Remarques techniques`.
  - **Section 3 (Estimation Domaniale & Orientation Réglementaire):** `Valeur estimative domaniale (MAD) *`, `Destination / Statut d'affectation cible *` (4 radio cards: `Vente aux Enchères`, `Restitution à l'ayant droit`, `Réforme / Déclassement`, `Service Public de l'État`).
  - **Section 4 (Photographies & Justificatifs Numérisés):** Drag-and-drop file uploader (`PDF, PNG, JPG`, max 25 Mo).
  - **Modal Footer:** `Annuler` | `Enregistrer Brouillon` | `✓ Valider & Enregistrer l'Actif`.

---

### Screen 14: Admin — Lots Management List
- **Source Image:** `admin-liste-lots.png`
- **UI Elements & Sections:**
  - Same Admin sidebar (`Gestion des Lots` active) & top bar.
  - Page Title: `Registre & Suivi des Lots d'Adjudication` + CTA `+ + Créer un nouveau lot`.
  - **4 KPI Cards:** `TOTAL DES LOTS` (`142 lots constitués`), `LOTS FRUCTUEUX` (`96 adjugés`, green border), `LOTS INFRUCTUEUX` (`28 sans adjudication`, soft red border), `EN COURS / SÉANCE OUVERTE` (`18 en délibération`, soft amber border).
  - **Filter Bar:** Search input, Status pills (`Tous les lots (142)`, `Fructueux / Adjugés (96)`, `Infructueux (28)`, `En cours / Sans résultat (18)`), Dropdowns (`Toutes Séances d'Enchères`, `Toutes Catégories`, `Tranche de mise à prix`).
  - **Data Table:** Columns: Checkbox, `N° LOT & DÉSIGNATION` (thumb, title, `#LOT-2025-084 • Séance n°2025/11`), `COMPOSITION DU LOT`, `MISE À PRIX`, `CAUTION EXIGÉE` (amount + %/method), `STATUT DE L'ADJUDICATION & RÉSULTAT` (`✓ Fructueux`, `✕ Infructueux`, `✓ Fructueux (Payé)`, `🕒 Mis à l'enchère`), `ADJUDICATAIRE / MOTIF D'ÉCHEC` (winner + ICE/CIN or failure reason like "Offres inférieures au prix de réserve domanial", "Absence de soumissionnaire"), `ACTIONS` (eye view, download PV, delete).

---

### Screen 15: Admin — Create/Edit Lot Modal
- **Source Image:** `admin-popup-lot.png`
- **UI Elements:**
  - Dark navy modal header: `Création d'un Nouveau Lot d'Adjudication` + green badge `● #LOT-2025-143 (Nouveau)` + close (`×`).
  - 3-Step indicator: `1 Identification & Séance` | `2 Sélection des Biens (3 actifs)` | `3 Conditions Financières`.
  - **Section 1 (Identification du Lot & Séance d'Enchère):** `Titre / Désignation commerciale du lot *`, `Séance d'adjudication cible rattachée`, `Catégorie domaniale principale *`, `Statut du lot *`.
  - **Section 2 (Sélection & Affectation des Biens Éligibles):**
    - Green count badge `✓ 48 biens éligibles vente aux enchères`
    - Search input + inline filter pills (`Tous (48)`, `Flotte (18)`, `Mobilier (14)`, `Informatique (10)`, `Utilitaires (6)`)
    - Selectable table of eligible assets showing checkbox, thumb, name/ref, category/origin, condition badge, estimated value, `Inclus` (green) / `Ajouter` (outline) toggle button
    - Dark navy summary bar at bottom of table: `● 3 biens sélectionnés affectés au lot (Réf. ...)` | `Valeur estimative cumulée : 106 600 MAD`
  - **Section 3 (Conditions Financières, Cautions & Modalités):**
    - `Mise à prix de départ (MAD) *` + checkbox `Ajuster proche de la valeur estimée (106 600 MAD)`
    - `Caution bancaire / Consignation TGR *` (`20 %`)
    - `Pas d'enchère minimal *` (`2 000 MAD` select)
    - `Description détaillée & Conditions particulières de délivrance` (textarea)
    - **Dynamic Specifications Builder (`Caractéristiques & Spécifications du lot` + `5 spécifications actives` + `+ Ajouter une caractéristique`):** Repeatable rows with `Nom de la caractéristique`, `Valeur / Spécification`, and delete (`🗑`) button.
  - **Modal Footer:** `Annuler` | `Enregistrer Brouillon` | `✓ Valider & Créer le Lot (#LOT-2025-143)`.

---

### Screen 16: Admin — Auction Sessions List
- **Source Image:** `admin-liste-enchere.png`
- **UI Elements & Sections:**
  - Same Admin sidebar (`Ventes aux Enchères` active) & top bar.
  - Page Title: `Registre & Suivi des Séances d'Adjudication` + CTA `+ Programmer une nouvelle séance`.
  - **4 KPI Cards:** `TOTAL SÉANCES PROGRAMMÉES` (`36 séances au calendrier`), `EN COURS / EN DIRECT LIVE` (`02 séances ouvertes`, green border), `CLÔTURÉES & ADJUGÉES` (`24 séances homologuées`), `INFRUCTUEUSES / EN ATTENTE VISA` (`06 dossiers particuliers`, amber border).
  - **Filter Bar:** Search input (`Rechercher par n° séance, réf TGR, lieu, date...`) + Status pills (`Toutes les séances (36)`, `● En direct (2)`, `À venir (6)`, `Clôturées (24)`, `Infructueuses (4)`).
  - **Data Table:** Columns: Checkbox, `RÉF SÉANCE & INTITULÉ` (title, `#SEANCE-2025/12-RBT • Réf TGR: CMI-RBT-774/25`), `MODALITÉ, DATE & LIEU`, `LOTS & MISE À PRIX`, `CAUTIONS GLOBALES`, `STATUT DE LA SÉANCE` (`● En Direct`, `📅 Programmée`, `✓ Adjugée`, `✕ Adjugée` / `Séance clôturée sans vente`), `ADJUDICATION & RÉSULTATS` (total realized + % above reserve/starting, or countdown badge `🕒 Ouverture dans 3 jours`, or `Reliquat`), `ACTIONS` (live monitor/view, PV document, reschedule, download).

---

### Screen 17: Admin — Create/Schedule Auction Session Modal
- **Source Image:** `admin-popup-enchere.png`
- **UI Elements:**
  - Dark navy modal header: Gavel badge + `● Enregistrement Officiel`, `#SEANCE-2025/12-RBT` amber tag, `✓ Homologation Domaniale & TGR` green tag, title `Création & Programmation d'une Séance d'Enchères Publiques`, close (`×`).
  - **Section 1 (Paramètres & Modalités de la Séance — `Étape Obligatoire`):**
    - `INTITULÉ OFFICIEL DE LA SÉANCE D'ADJUDICATION *`, `N° DE SÉANCE / RÉFÉRENCE TGR` (with regenerate/refresh icon button), `DATE & HEURE D'OUVERTURE *`, `DATE & HEURE DE CLÔTURE *`, `STATUT DE LA SÉANCE *` (select), `MODE D'ENCHÈRE *` (select: Enchère en ligne, Salle & Digital, etc.).
  - **Section 2 (Lots Affectés à Cette Séance — `3 lots validés`):**
    - Header note: `Ordre de passage modifiable • Totalisé: 285 000 MAD`
    - Ordered table: `ORDRE` (`#01`, `#02`, `#03`), `LOT & DÉSIGNATION COMMERCIALE`, `COMPOSITION & BIENS`, `CATÉGORIE DOMANIALE`, `MISE À PRIX`, `CAUTION (%)`, `PAS D'ENCHÈRE`, `ACTIONS` (reorder up/down, remove from session).
  - **Section 3 (Catalogue des Lots Disponibles pour Adjudication — `9 lots prêts en réserve`):**
    - Search input + Category filter pills (`Tous (9)`, `Flotte Véhicules (4)`, `Informatique (2)`, `Matériel Spécialisé (3)`)
    - Helper banner + bulk button `Affecter à la Séance`
    - Selectable table of unassigned ready lots with checkbox, code/category badge, title, legal origin/dossier, depot location, starting price, deposit %, and direct `+ Affecter` button.
  - **Modal Footer:** `Annuler` | `Enregistrer Brouillon` | `✓ Valider & Publier la Séance d'Enchères (#SEANCE-2025/12)`.
