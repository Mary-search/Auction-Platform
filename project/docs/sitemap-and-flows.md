# Sitemap, URL Routes & User Flows

## 1. Sitemap & URL Routing Architecture

### A. Public & Core Routes (`core` / `auctions`)
| Route | Name | View / Purpose | Source Design |
|---|---|---|---|
| `/` | `home` | Public landing page: hero, featured lots bento grid, category explorer | `accueil.png` |
| `/lots/` | `lot_list` | Live auction catalog with session banner, sidebar filters, search, sort, inline bidding (auth) | `liste-lots-deconnecté.png`, `liste-lots-connecté.png` |
| `/lots/<str:lot_code>/` | `lot_detail` | Lot gallery, technical specs, expertise PDF, live bidding box & bid history (auth) | `detail-lot-deconnecté.png`, `detail-lot-connecté.png` |
| `/lots/<str:lot_code>/expertise.pdf` | `lot_expertise_pdf` | Download/stream official expertise report PDF | `detail-lot-*.png` |
| `/demande-vente/` | `sale_request_create` | Submit request to put state/judicial/customs assets up for auction | `demande-vente.png` |
| `/faq/` | `faq` | Frequently Asked Questions & "Comment ça marche ?" guide | Navbar + Hero CTA |
| `/contact/` | `contact` | Contact form & official delegation addresses | Navbar + Footer |
| `/mentions-legales/` | `legal_notice` | Legal notices | Footer |
| `/conditions-generales/` | `terms` | General Terms & Auction Conditions (CGV/CGU) | Footer |
| `/paiement-securise/` | `payment_info` | TGR/CMI security & deposit rules explanation | Footer |
| `/plan-du-site/` | `sitemap` | HTML sitemap of all public sections | Footer |
| `/lang/<str:code>/` | `set_language` | Switch UI language (`fr` / `ar` with RTL support for Arabic) | Navbar FR/AR toggle |

### B. Authentication & Account Onboarding (`accounts`)
| Route | Name | View / Purpose | Source Design |
|---|---|---|---|
| `/comptes/connexion/` | `login` | Email/password login page (with redirect `next` back to lot) | Navbar `Se connecter` |
| `/comptes/deconnexion/` | `logout` | POST logout | Dashboard `Déconnexion` |
| `/comptes/mot-de-passe-oublie/` | `password_reset` | Django password reset flow (request, done, confirm, complete) | Login page |
| `/comptes/inscription/` | `register_choice` | Choose `Particulier` vs `Entreprise marocaine` | `creation-compte.png` |
| `/comptes/inscription/particulier/` | `register_individual` | Individual signup with simulated Mon e-ID / CNIE sync & password strength | `inscription-particulier.png` |
| `/comptes/inscription/entreprise/` | `register_company` | Company signup (RC, ICE, IF, CNSS, HQ address, legal rep e-ID) | `inscription-entreprise.png` |
| `/comptes/e-id/simuler/` | `eid_simulate` | HTMX endpoint simulating Mon e-ID / DGSN identity fetch | `inscription-*.png` |

### C. Bidder Dashboard & Checkout (`dashboard` & `payments`)
| Route | Name | View / Purpose | Source Design |
|---|---|---|---|
| `/compte/` | `account_dashboard` | KPIs, active bids (`Enchères en cours`), KYB status, recent activity | `compte.png` |
| `/compte/informations/` | `account_profile` | Edit profile, KYC/KYB verification details, password change | `compte.png` sidebar |
| `/compte/paiements/` | `account_payments` | History of deposits (`Cautions`), settlements, and downloadable receipts | `compte.png` sidebar |
| `/compte/lots-remportes/` | `account_won_lots` | List of won lots with "Régler maintenant" / receipt links | `compte.png` sidebar |
| `/compte/offres/` | `account_bids` | Full history of all placed bids (Winning, Outbid, Lost) | `compte.png` sidebar |
| `/compte/documents/` | `account_documents` | Uploaded IDs, company docs, PV d'adjudication, bons de sortie | `compte.png` sidebar |
| `/compte/favoris/` | `account_watchlist` | Saved watchlist lots (`Favoris`) with quick remove & live prices | `compte.png` sidebar |
| `/compte/aide/` | `account_help` | Bidder support & assistance | `compte.png` sidebar |
| `/compte/lots-remportes/<str:lot_code>/reglement/` | `lot_checkout` | Step 1 (CMI Card / Agency Cash Wafacash) & Step 2 (Receipt & QR code) | `paiement.png` |
| `/compte/paiements/<int:order_id>/recu/` | `payment_receipt` | Official payment receipt / agency QR slip | `paiement.png` Step 2 |

### D. Live Bidding, Watchlist & Notifications Endpoints (`bids` + WebSockets)
| Route / Channel | Name | Purpose | Source Design |
|---|---|---|---|
| `WS /ws/lots/<str:lot_code>/` | `LotConsumer` | Real-time bid broadcast, countdown sync, outbid alerts on lot detail | `detail-lot-connecté.png` |
| `WS /ws/catalogue/` | `CatalogConsumer` | Real-time price, bid count & leading/outbid updates across lot cards | `liste-lots-connecté.png` |
| `POST /encheres/miser/<str:lot_code>/` | `place_bid` | HTMX/JSON bid submission with atomic transaction & validation | `liste-lots-connecté.png`, `detail-lot-connecté.png` |
| `POST /encheres/favori/<str:lot_code>/` | `toggle_watchlist` | HTMX toggle heart icon on cards and detail page | `liste-lots-*.png` |
| `GET /notifications/` | `notifications_list` | HTMX popover/dropdown list of unread/recent notifications | Navbar bell icon |
| `POST /notifications/tout-lire/` | `notifications_mark_read` | Mark notifications as read | Navbar bell icon |

### E. Sovereign Admin Portal (`backoffice` — Staff / Admin only, separate from Django `/admin/`)
| Route | Name | View / Purpose | Source Design |
|---|---|---|---|
| `/portail-admin/biens/` | `admin_assets_list` | Inventory & Seized Assets list, KPIs, search, status filter, bulk delete | `admin-liste-biens.png` |
| `/portail-admin/biens/nouveau/` | `admin_asset_create` | HTMX modal form to create a new asset | `admin-popup-bien.png` |
| `/portail-admin/biens/<int:pk>/modifier/` | `admin_asset_edit` | HTMX modal form to edit an asset | `admin-popup-bien.png` |
| `/portail-admin/lots/` | `admin_lots_list` | Lots registry, KPIs (Total, Fructueux, Infructueux, En cours), filters | `admin-liste-lots.png` |
| `/portail-admin/lots/nouveau/` | `admin_lot_create` | HTMX modal to bundle eligible assets into a lot with financial rules & specs | `admin-popup-lot.png` |
| `/portail-admin/lots/<int:pk>/modifier/` | `admin_lot_edit` | HTMX modal to edit lot & specs | `admin-popup-lot.png` |
| `/portail-admin/seances/` | `admin_sessions_list` | Auction sessions list, KPIs, live status & results | `admin-liste-enchere.png` |
| `/portail-admin/seances/nouvelle/` | `admin_session_create` | HTMX modal to schedule session & assign/order available lots | `admin-popup-enchere.png` |
| `/portail-admin/seances/<int:pk>/modifier/` | `admin_session_edit` | HTMX modal to edit session & reorder lots | `admin-popup-enchere.png` |
| `/portail-admin/restitutions/` | `admin_restitutions` | Manage assets marked for restitution / exit slips (`Bons de sortie`) & sale requests | Admin sidebar |
| `/portail-admin/rapports/` | `admin_reports` | Auction performance reports, audit logs, CSV/PDF PV exports | Admin sidebar |
| `/portail-admin/parametres/` | `admin_settings` | Platform settings (default caution %, adjudication fee %, anti-sniping rules) | Admin sidebar |

---

## 2. Core User Flows

### Flow 1: Browse -> Authenticate -> Register -> Bid -> Win -> Pay
1. **Discovery (`/` -> `/lots/`):** Visitor lands on `accueil.png`, clicks `Découvrir les lots →` or a category card, arrives at `liste-lots-deconnecté.png`. Filters by category, status, location, date, price range, or searches by keyword.
2. **Lot Inspection (`/lots/<lot_code>/`):** Clicks `Détails & Historique >`, views image gallery, technical specs, expertise PDF, and starting price (`detail-lot-deconnecté.png`). Sees warning that authentication & registration are required to bid.
3. **Onboarding (`/comptes/inscription/`):** Clicks `Créer un compte` -> selects `Particulier` or `Entreprise marocaine` (`creation-compte.png`) -> completes 2-step or 3-step form with simulated Mon e-ID verification (`inscription-particulier.png` / `inscription-entreprise.png`) -> account created & logged in (Individuals verified immediately via e-ID; Companies optionally pending manual KYB or auto-approved in demo mode with clear status banner).
4. **Live Bidding (`liste-lots-connecté.png` & `detail-lot-connecté.png`):**
   - User enters bid amount `>= current_price + min_increment` (or uses pre-filled minimum).
   - UI dynamically displays required proportional `Caution (10% / X%)`.
   - User clicks `Miser` / `Confirmer et Miser`.
   - Backend validates in an atomic DB transaction (`select_for_update`), verifies user isn't seller/admin-owner, verifies lot is live & before `ends_at`, computes deposit hold, records `Bid`, updates `Lot.current_price` and `Lot.winner`, creates an `Outbid` `Notification` for the previous leading bidder, and broadcasts via Django Channels WebSocket.
   - Previous leader's card/detail page switches immediately to amber `⚠ Enchère dépassée !` (`Renchérir`) and receives a notification.
5. **Auction Closing & Winner Selection:**
   - When `ends_at` is reached (via periodic task / management command / inline check on view/WS), if `highest_bid >= reserve_price` (or no reserve set and `bid_count > 0`), status transitions to `FRUCTUEUX` (Sold), `winner` is locked, winning notification is sent, and lot appears in `Mes lots remportés`. Otherwise transitions to `INFRUCTUEUX` (Unsold).
6. **Checkout & Settlement (`/compte/lots-remportes/<lot_code>/reglement/`):**
   - Winner opens `Mes lots remportés` -> clicks `Régler`.
   - Reviews `DÉCOMPTE FINANCIER OFFICIEL`: Bid amount + 10% Adjudication fee - Caution already deposited = `Total Net à Régler`.
   - Chooses `Carte Bancaire (CMI)` (enters card info) or `Paiement en Agence / Espèces (Wafacash/Cash Plus)` (generates 48h reference & QR code slip).
   - Submits -> Step 2 `Validation & Reçu officiel`, lot status becomes `Fructueux (Payé)`, official PDF/HTML receipt & removal slip (`Bon de sortie`) generated.

### Flow 2: Sale Request (`Demande de Mise en Vente`)
1. Public/institutional user clicks `Demande de vente` in navbar -> fills 4-section form (`Administration destinataire`, `Source/Origine`, `Demandeur`, `Description des biens`, `Pièces justificatives` upload) -> saves draft or submits (`demande-vente.png`).
2. Submission enters Admin Portal (`Restitutions & Sorties` / `Demandes de vente`) for review and asset creation.

### Flow 3: Admin Asset -> Lot -> Session Lifecycle
1. **Register Asset (`/portail-admin/biens/`):** Admin clicks `+ Ajouter un nouveau bien` (`admin-popup-bien.png`), fills 4 sections (Identification, Condition, Estimated Value & Target Disposition = `Vente aux Enchères`, Photos). Asset appears in inventory with status `Éligible Vente aux Enchères`.
2. **Constitute Lot (`/portail-admin/lots/`):** Admin clicks `+ Créer un nouveau lot` (`admin-popup-lot.png`), enters title/category, selects 1+ eligible assets from inline table (auto-calculates cumulative estimated value), sets `Mise à prix`, `Caution %`, `Pas d'enchère minimal`, delivery conditions, and dynamic key-value specs.
3. **Schedule Session (`/portail-admin/seances/`):** Admin clicks `+ Programmer une nouvelle séance` (`admin-popup-enchere.png`), configures session title, TGR ref, opening/closing datetimes, mode (`Enchère en ligne`), assigns & orders ready lots (`#01`, `#02`...), and publishes session (`En Direct` or `Programmée`). Lots immediately go live on `/lots/` when within opening/closing window.
