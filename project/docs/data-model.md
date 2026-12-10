# Data Model Specification (PostgreSQL-Compatible Django Models)

All models use standard Django ORM types (`BigAutoField` / `AutoField`, `DecimalField(max_digits=14, decimal_places=2)` for MAD currency, `DateTimeField(timezone=True)`, `JSONField`) so they work identically on SQLite (dev) and PostgreSQL (prod).

---

## 1. App: `accounts`

### `User` (extends `AbstractUser`)
- `email`: `EmailField(unique=True)` — primary login identifier alongside `username`
- `account_type`: `CharField` (`PARTICULIER` | `ENTREPRISE` | `ADMIN`)
- `phone_number`: `CharField(max_length=30)` — SMS / OTP phone
- `avatar`: `ImageField(upload_to='avatars/', blank=True, null=True)`
- `kyc_status`: `CharField` (`PENDING` | `VERIFIED` | `REJECTED`)
- `eid_verified`: `BooleanField(default=False)` — Mon e-ID / DGSN sync status
- `preferred_language`: `CharField(max_length=2, default='fr')` (`fr` | `ar`)
- `is_staff_admin`: `BooleanField(default=False)` — Sovereign Admin Portal access

### `IndividualProfile` (1-to-1 with `User`)
- `user`: `OneToOneField(User, related_name='individual_profile')`
- `document_type`: `CharField` (`CNIE 2.0 (Biométrique)` | `Carte de Séjour`)
- `cnie_number`: `CharField(max_length=30)`
- `first_name_fr`, `last_name_fr`: `CharField(max_length=100)`
- `first_name_ar`, `last_name_ar`: `CharField(max_length=100, blank=True)`
- `birth_date`: `DateField(null=True, blank=True)`
- `gender`: `CharField` (`M` | `F`)
- `nationality`: `CharField(max_length=80, default='Marocaine')`
- `country`: `CharField(max_length=80, default='Maroc')`
- `cnie_expiry_date`: `DateField(null=True, blank=True)`
- `address_fr`, `address_ar`: `TextField(blank=True)`

### `CompanyProfile` (1-to-1 with `User`)
- `user`: `OneToOneField(User, related_name='company_profile')`
- `legal_form`: `CharField(max_length=50)` (SARL, SA, SAS, SNC, etc.)
- `ice_number`: `CharField(max_length=15)` (15-digit ICE)
- `company_name`: `CharField(max_length=200)` (Raison Sociale)
- `rc_number`: `CharField(max_length=50)`
- `rc_city`: `CharField(max_length=80)` (Tribunal de Commerce)
- `if_number`: `CharField(max_length=30)` (Identifiant Fiscal)
- `cnss_number`: `CharField(max_length=30, blank=True)`
- `sector`: `CharField(max_length=120)`
- `address_line1`, `address_line2`: `CharField(max_length=255)`
- `city`: `CharField(max_length=80)`
- `postal_code`: `CharField(max_length=20)`
- `landline_phone`: `CharField(max_length=30)`
- `official_email`: `EmailField()`
- `rep_full_name`: `CharField(max_length=150)` (Legal representative)
- `rep_cnie`: `CharField(max_length=30)`
- `rep_role`: `CharField(max_length=80)` (Qualité / Mandat Social)
- `rep_mobile_otp`: `CharField(max_length=30)`

### `UserDocument`
- `user`: `ForeignKey(User, related_name='documents')`
- `title`: `CharField(max_length=150)`
- `doc_type`: `CharField` (`CNIE`, `RC`, `STATUTS`, `PV_ADJUDICATION`, `BON_SORTIE`, `OTHER`)
- `file`: `FileField(upload_to='user_docs/')`
- `status`: `CharField` (`PENDING` | `VALIDATED` | `REJECTED`)
- `uploaded_at`: `DateTimeField(auto_now_add=True)`

---

## 2. App: `auctions`

### `Category`
- `name`: `CharField(max_length=120)` (e.g., `Véhicules & Matériel Roulant`, `Mobilier & Bureautique`, `Matériel Informatique & Télécoms`, `Bijoux`, `Animaux réformés`, `Épaves maritimes`, `Épaves terrestres`)
- `name_ar`: `CharField(max_length=120, blank=True)`
- `slug`: `SlugField(unique=True)`
- `badge_label`: `CharField(max_length=50)` (e.g. `Informatique`, `Précieux`, `Élevage`, `Maritime`, `Véhicules`)
- `description`: `TextField(blank=True)`
- `image`: `ImageField(upload_to='categories/', blank=True, null=True)`
- `display_order`: `PositiveIntegerField(default=0)`

### `LocationDepot`
- `name`: `CharField(max_length=120)` (e.g. `Parc DDE Rabat`, `Parc DDE Casa`, `Dépôt Central Rabat (Hangar B)`, `Port Tanger-Med`)
- `region`: `CharField(max_length=100)` (e.g. `Rabat-Salé-Kénitra`, `Casablanca-Settat`, `Tanger-Tétouan-Al Hoceïma`)
- `city`: `CharField(max_length=80)`
- `address`: `TextField(blank=True)`

### `Asset` (Bien / Actif Saisi — `admin-liste-biens.png`, `admin-popup-bien.png`)
- `inventory_code`: `CharField(max_length=50, unique=True)` (e.g. `INV-2025-084`, `45812-A-26`)
- `designation`: `CharField(max_length=255)`
- `category`: `ForeignKey(Category, related_name='assets')`
- `quantity_unit`: `CharField(max_length=80, default='1 unité')`
- `legal_origin`: `CharField` (`SAISIE_JUDICIAIRE` | `REFORME_ADMIN` | `SAISIE_DOUANIERE` | `SUCCESSION_DESHERENCE` | `BIEN_ABANDONNE` | `CONFISCATION`)
- `pv_number`: `CharField(max_length=80, blank=True)` (`N° PV de Saisie`)
- `entry_date`: `DateField(null=True, blank=True)` (`Date d'entrée en dépôt domanial`)
- `depot`: `ForeignKey(LocationDepot, on_delete=models.SET_NULL, null=True)`
- `storage_location_detail`: `CharField(max_length=120, blank=True)` (e.g. `Allée 04, Box C-12`)
- `condition`: `CharField` (`NEUF` | `BON_ETAT` | `USAGE_NORMAL` | `ENDOMMAGE` | `INAPTE`)
- `brand`: `CharField(max_length=100, blank=True)`
- `serial_or_model_ref`: `CharField(max_length=120, blank=True)`
- `dimensions_specs`: `CharField(max_length=255, blank=True)`
- `description`: `TextField(blank=True)`
- `estimated_value`: `DecimalField(max_digits=14, decimal_places=2, default=0)`
- `disposition_status`: `CharField` (`ELIGIBLE_VENTE` | `EN_LOT` | `RESTITUTION` | `REFORME` | `SERVICE_PUBLIC` | `ADJUGE_ATTENTE_ENLEVEMENT` | `ADJUGE_ENLEVE` | `BROUILLON`)
- `primary_image`: `ImageField(upload_to='assets/', blank=True, null=True)`
- `created_by`: `ForeignKey(User, null=True, on_delete=models.SET_NULL)`
- `created_at`: `DateTimeField(auto_now_add=True)`

### `AssetAttachment`
- `asset`: `ForeignKey(Asset, related_name='attachments', on_delete=models.CASCADE)`
- `file`: `FileField(upload_to='asset_attachments/')`
- `is_image`: `BooleanField(default=True)`
- `uploaded_at`: `DateTimeField(auto_now_add=True)`

### `AuctionSession` (Séance d'Adjudication — `admin-liste-enchere.png`, `admin-popup-enchere.png`)
- `session_code`: `CharField(max_length=60, unique=True)` (e.g. `#SEANCE-2025/12-RBT`, `#2024-MAR-08`)
- `tgr_reference`: `CharField(max_length=80, blank=True)` (e.g. `CMI-RBT-774/25`)
- `title`: `CharField(max_length=255)`
- `location_summary`: `CharField(max_length=150)` (e.g. `Parc DDE, Rabat & Casablanca`)
- `opens_at`: `DateTimeField()`
- `closes_at`: `DateTimeField()`
- `status`: `CharField` (`DRAFT` | `SCHEDULED` | `LIVE` | `CLOSED` | `AWARDED` | `UNSOLD`)
- `mode`: `CharField` (`ONLINE` | `HYBRID` | `IN_PERSON`) (`Enchère en ligne`, `Salle & Digital`)
- `created_at`: `DateTimeField(auto_now_add=True)`

### `AuctionLot` (Lot d'Adjudication — `liste-lots-*.png`, `detail-lot-*.png`, `admin-liste-lots.png`)
- `lot_code`: `CharField(max_length=50, unique=True)` (e.g. `LOT #V-2024-892`, `#LOT-2025-143`)
- `session`: `ForeignKey(AuctionSession, related_name='lots', null=True, blank=True, on_delete=models.SET_NULL)`
- `session_order`: `PositiveIntegerField(default=1)` (`#01`, `#02`...)
- `assets`: `ManyToManyField(Asset, related_name='lots', blank=True)`
- `seller`: `ForeignKey(User, related_name='created_lots', null=True, blank=True, on_delete=models.SET_NULL)` (for ownership validation — no bidding on own item)
- `title`: `CharField(max_length=255)`
- `subtitle`: `CharField(max_length=255, blank=True)`
- `category`: `ForeignKey(Category, related_name='lots')`
- `subcategory_badge`: `CharField(max_length=80, blank=True)` (e.g. `Moto Administrative`, `Pick-up 4x4`, `Berline`)
- `depot`: `ForeignKey(LocationDepot, null=True, blank=True, on_delete=models.SET_NULL)`
- `reference_code`: `CharField(max_length=60, blank=True)` (e.g. `Réf. 892-A`)
- `condition_label`: `CharField(max_length=60, default='Très Bon')` (`Très Bon`, `Bon État`, `Opérationnel`)
- `condition_tone`: `CharField(max_length=20, default='green')` (`green`, `amber`, `slate`)
- `starting_price`: `DecimalField(max_digits=14, decimal_places=2)` (`Mise à prix`)
- `reserve_price`: `DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)` (`Prix de réserve domanial`)
- `buy_now_price`: `DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)` (optional buy-now price)
- `current_price`: `DecimalField(max_digits=14, decimal_places=2, default=0)`
- `min_increment`: `DecimalField(max_digits=12, decimal_places=2, default=1000)` (`Pas d'enchère minimal`)
- `deposit_percent`: `DecimalField(max_digits=5, decimal_places=2, default=10)` (`Caution %`, e.g. 10, 12, 15, 20)
- `bid_count`: `PositiveIntegerField(default=0)`
- `starts_at`: `DateTimeField()`
- `ends_at`: `DateTimeField()`
- `status`: `CharField` (`DRAFT` | `UPCOMING` | `LIVE` | `ENDING_SOON` | `SOLD` | `PAID` | `UNSOLD` | `CANCELLED`)
- `unsold_reason`: `CharField(max_length=255, blank=True)` (e.g. `Offres inférieures au prix de réserve domanial`, `Absence de soumissionnaire`)
- `winner`: `ForeignKey(User, related_name='won_lots', null=True, blank=True, on_delete=models.SET_NULL)`
- `description`: `TextField(blank=True)`
- `delivery_conditions`: `TextField(blank=True)`
- `expertise_pdf`: `FileField(upload_to='expertise_pdfs/', blank=True, null=True)`
- `is_featured`: `BooleanField(default=False)`
- `featured_priority`: `PositiveIntegerField(default=0)`
- `summary_specs`: `JSONField(default=list, blank=True)` — 3-item card preview specs (`[{"label": "Année", "value": "2021"}, ...]`)
- `created_at`: `DateTimeField(auto_now_add=True)`

### `LotImage`
- `lot`: `ForeignKey(AuctionLot, related_name='images', on_delete=models.CASCADE)`
- `image`: `ImageField(upload_to='lots/')`
- `display_order`: `PositiveIntegerField(default=0)`
- `is_primary`: `BooleanField(default=False)`

### `LotSpecification` (Dynamic Key-Value Specs — `admin-popup-lot.png`, `detail-lot-*.png`)
- `lot`: `ForeignKey(AuctionLot, related_name='specifications', on_delete=models.CASCADE)`
- `label`: `CharField(max_length=120)` (e.g. `Marque / Modèle`, `Kilométrage`, `Composition du lot`)
- `value`: `CharField(max_length=255)`
- `display_order`: `PositiveIntegerField(default=0)`

### `SaleRequest` (`Demande de Mise en Vente` — `demande-vente.png`)
- `user`: `ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)`
- `target_administration`: `CharField(max_length=150)`
- `legal_source`: `CharField(max_length=80)`
- `dossier_reference`: `CharField(max_length=100)`
- `decision_date`: `DateField(null=True, blank=True)`
- `requester_name`: `CharField(max_length=200)`
- `requester_cin_ice`: `CharField(max_length=50)`
- `requester_phone`: `CharField(max_length=30)`
- `requester_email`: `EmailField()`
- `categories`: `JSONField(default=list)`
- `storage_location`: `CharField(max_length=255)`
- `description`: `TextField()`
- `status`: `CharField` (`DRAFT` | `SUBMITTED` | `UNDER_REVIEW` | `APPROVED` | `REJECTED`)
- `created_at`: `DateTimeField(auto_now_add=True)`

### `SaleRequestDocument`
- `sale_request`: `ForeignKey(SaleRequest, related_name='documents', on_delete=models.CASCADE)`
- `file`: `FileField(upload_to='sale_requests/')`
- `uploaded_at`: `DateTimeField(auto_now_add=True)`

---

## 3. App: `bids`

### `Bid`
- `lot`: `ForeignKey(AuctionLot, related_name='bids', on_delete=models.CASCADE)`
- `bidder`: `ForeignKey(User, related_name='bids', on_delete=models.CASCADE)`
- `amount`: `DecimalField(max_digits=14, decimal_places=2)`
- `deposit_required`: `DecimalField(max_digits=14, decimal_places=2)` (`amount * lot.deposit_percent / 100`)
- `is_winning`: `BooleanField(default=False)`
- `created_at`: `DateTimeField(auto_now_add=True)`
- **Ordering:** `['-amount', '-created_at']`

### `WatchlistItem` (`Favoris`)
- `user`: `ForeignKey(User, related_name='watchlist', on_delete=models.CASCADE)`
- `lot`: `ForeignKey(AuctionLot, related_name='watchlisted_by', on_delete=models.CASCADE)`
- `created_at`: `DateTimeField(auto_now_add=True)`
- **Unique Constraint:** `(user, lot)`

### `Notification`
- `user`: `ForeignKey(User, related_name='notifications', on_delete=models.CASCADE)`
- `notif_type`: `CharField` (`OUTBID` | `CAUTION_VALIDATED` | `LOT_WON` | `LOT_LOST` | `ACCOUNT_VERIFIED` | `SYSTEM`)
- `title`: `CharField(max_length=150)`
- `message`: `TextField()`
- `lot`: `ForeignKey(AuctionLot, null=True, blank=True, on_delete=models.SET_NULL)`
- `is_read`: `BooleanField(default=False)`
- `created_at`: `DateTimeField(auto_now_add=True)`

---

## 4. App: `payments` (Orders, Deposits & Settlements)

### `DepositHold` (`Cautions Validées`)
- `user`: `ForeignKey(User, related_name='deposits', on_delete=models.CASCADE)`
- `lot`: `ForeignKey(AuctionLot, related_name='deposits', on_delete=models.CASCADE)`
- `amount`: `DecimalField(max_digits=14, decimal_places=2)`
- `method`: `CharField` (`TGR` | `CMI` | `CHEQUE_CERTIFIE`)
- `status`: `CharField` (`LOCKED` | `RELEASED` | `APPLIED_TO_ORDER`)
- `reference`: `CharField(max_length=80, unique=True)`
- `created_at`: `DateTimeField(auto_now_add=True)`

### `Order` (Adjudication Settlement — `paiement.png`)
- `order_number`: `CharField(max_length=50, unique=True)`
- `lot`: `OneToOneField(AuctionLot, related_name='order', on_delete=models.PROTECT)`
- `buyer`: `ForeignKey(User, related_name='orders', on_delete=models.PROTECT)`
- `winning_amount`: `DecimalField(max_digits=14, decimal_places=2)` (`Montant d'adjudication`)
- `adjudication_fee`: `DecimalField(max_digits=14, decimal_places=2)` (`Frais d'adjudication 10%`)
- `deposit_credited`: `DecimalField(max_digits=14, decimal_places=2)` (`Caution déjà consignée`)
- `net_total`: `DecimalField(max_digits=14, decimal_places=2)` (`Total Net à Régler`)
- `payment_method`: `CharField` (`CMI_CARD` | `AGENCY_CASH`)
- `payment_status`: `CharField` (`PENDING` | `AWAITING_AGENCY_CASH` | `PAID` | `CANCELLED`)
- `agency_reference_code`: `CharField(max_length=60, blank=True)` (for Wafacash/Cash Plus 48h slip)
- `paid_at`: `DateTimeField(null=True, blank=True)`
- `created_at`: `DateTimeField(auto_now_add=True)`
