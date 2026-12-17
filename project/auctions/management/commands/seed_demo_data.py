from datetime import date, timedelta
from decimal import Decimal
from io import BytesIO
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from PIL import Image, ImageDraw, ImageFont

from accounts.models import CompanyProfile, IndividualProfile, User
from auctions.models import (
    Asset,
    AuctionLot,
    AuctionSession,
    Category,
    LocationDepot,
    LotImage,
    LotSpecification,
)
from bids.models import Bid, Notification, WatchlistItem
from payments.models import DepositHold, PlatformSettings


def generate_studio_image(title: str, subtitle: str, bg_top=(15, 29, 52), bg_bottom=(30, 52, 84), accent=(16, 185, 129), size=(960, 600)) -> ContentFile:
    """Generate a clean studio-style PNG card image with Pillow."""
    w, h = size
    img = Image.new("RGB", (w, h), bg_top)
    draw = ImageDraw.Draw(img)

    # Vertical gradient
    for y in range(h):
        ratio = y / h
        r = int(bg_top[0] * (1 - ratio) + bg_bottom[0] * ratio)
        g = int(bg_top[1] * (1 - ratio) + bg_bottom[1] * ratio)
        b = int(bg_top[2] * (1 - ratio) + bg_bottom[2] * ratio)
        draw.line([(0, y), (w, y)], fill=(r, g, b))

    # Subtle architectural grid / spotlight rings
    draw.ellipse([w * 0.15, h * 0.1, w * 0.85, h * 0.9], outline=(255, 255, 255, 30), width=2)
    draw.rectangle([48, 48, w - 48, h - 48], outline=(255, 255, 255), width=1)

    # Accent bar
    draw.rectangle([72, h - 180, 148, h - 172], fill=accent)

    # Load default font safely
    try:
        font_lg = ImageFont.truetype("arialbd.ttf", 40)
        font_sm = ImageFont.truetype("arial.ttf", 22)
        font_tag = ImageFont.truetype("arialbd.ttf", 16)
    except Exception:
        font_lg = ImageFont.load_default()
        font_sm = ImageFont.load_default()
        font_tag = ImageFont.load_default()

    draw.text((72, 76), "DIRECTION DES DOMAINES DE L'ÉTAT • ROYAUME DU MAROC", fill=(203, 213, 225), font=font_tag)
    draw.text((72, h - 155), title[:38], fill=(255, 255, 255), font=font_lg)
    draw.text((72, h - 100), subtitle[:62], fill=(148, 163, 184), font=font_sm)

    buf = BytesIO()
    img.save(buf, format="PNG")
    return ContentFile(buf.getvalue())


class Command(BaseCommand):
    help = "Seed realistic Domaine de l'État demo users, categories, assets, sessions, lots, and bids."

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write("Seeding Domaine de l'État demo data...")
        PlatformSettings.get_solo()

        # 1. Users
        admin_user, _ = User.objects.get_or_create(
            email="admin@finances.gov.ma",
            defaults={
                "username": "m.benjelloun",
                "first_name": "M.",
                "last_name": "Benjelloun",
                "account_type": User.AccountType.ADMIN,
                "kyc_status": User.KYCStatus.VERIFIED,
                "eid_verified": True,
                "is_staff": True,
                "is_superuser": True,
                "is_staff_admin": True,
                "phone_number": "+212 5 37 21 50 00",
            },
        )
        admin_user.set_password("Admin2026!")
        admin_user.save()

        mehdi, _ = User.objects.get_or_create(
            email="mehdi.benjelloun@email.ma",
            defaults={
                "username": "mehdi.benjelloun",
                "first_name": "Mehdi",
                "last_name": "BENJELLOUN",
                "account_type": User.AccountType.PARTICULIER,
                "kyc_status": User.KYCStatus.PENDING,
                "eid_verified": True,
                "phone_number": "+212 6 12 34 56 78",
            },
        )
        mehdi.set_password("Bidder2026!")
        mehdi.save()
        IndividualProfile.objects.update_or_create(
            user=mehdi,
            defaults={
                "cnie_number": "AB 123489",
                "first_name_fr": "Mehdi",
                "last_name_fr": "BENJELLOUN",
                "first_name_ar": "المهدي",
                "last_name_ar": "بن جلون",
                "birth_date": date(1988, 8, 14),
                "gender": "M",
                "cnie_expiry_date": date(2032, 5, 28),
                "address_fr": "14, Avenue Mohammed VI, Souissi, Rabat",
                "address_ar": "14، شارع محمد السادس، السويسي، الرباط",
            },
        )

        youssef, _ = User.objects.get_or_create(
            email="youssef.amrani@email.ma",
            defaults={
                "username": "youssef.amrani",
                "first_name": "Youssef",
                "last_name": "El Amrani",
                "account_type": User.AccountType.PARTICULIER,
                "kyc_status": User.KYCStatus.VERIFIED,
                "eid_verified": True,
                "phone_number": "+212 6 61 00 11 22",
            },
        )
        youssef.set_password("Bidder2026!")
        youssef.save()
        IndividualProfile.objects.update_or_create(
            user=youssef,
            defaults={
                "cnie_number": "AB-49201",
                "first_name_fr": "Youssef",
                "last_name_fr": "El Amrani",
                "gender": "M",
                "address_fr": "Rabat Agdal",
            },
        )

        company_user, _ = User.objects.get_or_create(
            email="admin@nblogistique.ma",
            defaults={
                "username": "nblogistique",
                "first_name": "Ahmad",
                "last_name": "BESALEM",
                "account_type": User.AccountType.ENTREPRISE,
                "kyc_status": User.KYCStatus.VERIFIED,
                "eid_verified": True,
                "phone_number": "+212 5 37 00 00 00",
            },
        )
        company_user.set_password("Company2026!")
        company_user.save()
        CompanyProfile.objects.update_or_create(
            user=company_user,
            defaults={
                "legal_form": "SARL",
                "ice_number": "002849102000045",
                "company_name": "NB LOGISTIQUE & TRAVAUX SARL",
                "rc_number": "148920",
                "rc_city": "Rabat",
                "if_number": "45892341",
                "cnss_number": "7892341",
                "sector": "Bâtiment, Travaux Publics & Génie Civil (BTP)",
                "address_line1": "Boulevard Annakhil, Immeuble Horizon 3",
                "city": "Rabat",
                "postal_code": "10100",
                "landline_phone": "+212 5 37 00 00 00",
                "official_email": "contact@nblogistique.ma",
                "rep_full_name": "BESALEM Ahmad",
                "rep_cnie": "AB 998889",
                "rep_role": "Gérant / Dirigeant Légal",
                "rep_mobile_otp": "+212 6 00 00 00 00",
            },
        )

        # Extra named historical bidders for realistic 'Historique des Mises'
        extra_bidders = []
        for email, uname, fname, lname, cnie, addr in [
            ("karim.tazi@email.ma", "karim.tazi", "Karim", "Tazi", "BE 741258", "Maarif, Casablanca"),
            ("salma.bennani@email.ma", "salma.bennani", "Salma", "Bennani", "CD 963852", "Guéliz, Marrakech"),
            ("omar.mansouri@email.ma", "omar.mansouri", "Omar", "Mansouri", "KB 456123", "Iberia, Tanger"),
        ]:
            u, _ = User.objects.get_or_create(
                email=email,
                defaults={
                    "username": uname,
                    "first_name": fname,
                    "last_name": lname,
                    "account_type": User.AccountType.PARTICULIER,
                    "kyc_status": User.KYCStatus.VERIFIED,
                    "eid_verified": True,
                    "phone_number": "+212 6 60 00 00 00",
                },
            )
            u.set_password("Bidder2026!")
            u.save()
            IndividualProfile.objects.update_or_create(
                user=u,
                defaults={
                    "cnie_number": cnie,
                    "first_name_fr": fname,
                    "last_name_fr": lname,
                    "gender": "F" if fname == "Salma" else "M",
                    "address_fr": addr,
                },
            )
            extra_bidders.append(u)
        karim, salma, omar = extra_bidders

        testuser2, _ = User.objects.get_or_create(
            email="test2@test2.com",
            defaults={
                "username": "testuser2",
                "first_name": "Test",
                "last_name": "User 2",
                "account_type": User.AccountType.PARTICULIER,
                "kyc_status": User.KYCStatus.VERIFIED,
                "eid_verified": True,
                "phone_number": "+212 6 00 00 02 22",
            },
        )
        testuser2.username = "testuser2"
        testuser2.set_password("use@0111")
        testuser2.save()
        IndividualProfile.objects.update_or_create(
            user=testuser2,
            defaults={
                "cnie_number": "TU 202602",
                "first_name_fr": "Test",
                "last_name_fr": "User 2",
                "gender": "M",
                "address_fr": "Rabat, Maroc",
            },
        )

        # 2. Categories
        cat_specs = [
            ("vehicules-materiel-roulant", "Véhicules & Matériel Roulant", "Véhicules", "Voitures administratives, 4x4, motos d'escorte et utilitaires.", 1, False, (20, 35, 60)),
            ("mobilier-bureautique", "Mobilier & Bureautique", "Mobilier", "Bureaux de direction, chaises ergonomiques et photocopieurs.", 2, False, (45, 35, 25)),
            ("materiel-informatique", "Matériel Informatique & Télécoms", "Informatique", "Unités centrales, écrans et parcs informatiques audités.", 3, False, (18, 42, 65)),
            ("materiel-reforme", "Matériel réformé", "Informatique", "Outillage administratif, parcs informatiques et équipements réformés.", 4, True, (24, 38, 56)),
            ("bijoux", "Bijoux", "Précieux", "Orfèvrerie, montres de collection et métaux précieux d'État.", 5, True, (55, 42, 22)),
            ("animaux-reformes", "Animaux réformés", "Élevage", "Cheptels, montures équestres et bétail domanial certifié.", 6, True, (32, 54, 36)),
            ("epaves-maritimes", "Épaves maritimes", "Maritime", "Bâtiments flottants réformés, navires saisis et épaves maritimes.", 7, True, (16, 48, 68)),
            ("epaves-terrestres", "Épaves terrestres", "Véhicules", "Véhicules réformés, matériels roulants saisis et parcs automobiles.", 8, True, (36, 41, 48)),
        ]
        categories = {}
        for slug, name, badge, desc, order, show_home, color in cat_specs:
            cat, _ = Category.objects.update_or_create(
                slug=slug,
                defaults={
                    "name": name,
                    "badge_label": badge,
                    "description": desc,
                    "display_order": order,
                    "show_on_home": show_home,
                },
            )
            if not cat.image:
                cat.image.save(
                    f"cat_{slug}.png",
                    generate_studio_image(name, desc, bg_top=color, bg_bottom=(10, 22, 40)),
                    save=True,
                )
            categories[slug] = cat

        # 3. Depots
        depot_rabat, _ = LocationDepot.objects.get_or_create(
            name="Parc DDE Rabat",
            defaults={"region": "Rabat-Salé-Kénitra", "city": "Rabat", "address": "Zone Industrielle, Hay Riad, Rabat"},
        )
        depot_casa, _ = LocationDepot.objects.get_or_create(
            name="Parc DDE Casa",
            defaults={"region": "Casablanca-Settat", "city": "Casablanca", "address": "Route de Médiouna, Casablanca"},
        )
        depot_hangar, _ = LocationDepot.objects.get_or_create(
            name="Dépôt Central Rabat (Hangar B)",
            defaults={"region": "Rabat-Salé-Kénitra", "city": "Rabat", "address": "Allée 04, Hangar B, Rabat"},
        )
        depot_tanger, _ = LocationDepot.objects.get_or_create(
            name="Port Tanger-Med",
            defaults={"region": "Tanger-Tétouan-Al Hoceïma", "city": "Tanger", "address": "Parc Extérieur ADII, Tanger-Med"},
        )

        # 4. Assets (Biens saisis / réformés)
        assets_data = [
            ("45812-A-26", "Véhicule Berline Peugeot 508 HDI 2.0", "vehicules-materiel-roulant", "SAISIE_JUDICIAIRE", "ELIGIBLE_VENTE", 85000, depot_hangar, "Kilométrage: 94 210 km", "Peugeot", "VF38EAHXH8192381"),
            ("INV-2024-MOB-491", "Table de conférence en acajou & 8 fauteuils", "mobilier-bureautique", "REFORME_ADMIN", "ELIGIBLE_VENTE", 12000, depot_hangar, "Mobilier d'État (Ministère Éco)", "Acajou Royal", "MOB-491"),
            ("INV-2024-MOB-492", "Lot de 8 Chaises ergonomiques Steelcase", "mobilier-bureautique", "REFORME_ADMIN", "ELIGIBLE_VENTE", 9600, depot_rabat, "Parfait état avec vérins neufs", "Steelcase", "MOB-492"),
            ("INV-2024-MOB-510", "Table de réunion modulaire chêne clair", "mobilier-bureautique", "SUCCESSION_DESHERENCE", "ELIGIBLE_VENTE", 7500, depot_rabat, "Finition chêne clair, piètement métal", "BuroPro", "MOB-510"),
            ("SCELLÉ-JUD-8810", "Berline Audi A6 3.0 TDI Quattro", "vehicules-materiel-roulant", "SAISIE_DOUANIERE", "ADJUGE_ATTENTE_ENLEVEMENT", 142000, depot_casa, "Adjugé séance n°2025/11", "Audi", "WAUZZZ4G8810"),
            ("497-POL-24", "Motocyclette d'Intervention BMW RT 1200", "vehicules-materiel-roulant", "REFORME_ADMIN", "ADJUGE_ENLEVE", 95000, depot_rabat, "Réf: ADJ-2025-089 • PV Sortie signé", "BMW Motorrad", "497-POL-24"),
            ("SCELLÉ-JUD-7712", "Ordinateur portable MacBook Pro 16\"", "materiel-informatique", "SAISIE_JUDICIAIRE", "ELIGIBLE_VENTE", 18500, depot_rabat, "Puce M2 Pro, 32Go RAM", "Apple", "C02M2PRO7712"),
            ("INV-2024-UTIL-03", "Véhicule Utilitaire Renault Master", "vehicules-materiel-roulant", "SAISIE_DOUANIERE", "ELIGIBLE_VENTE", 55000, depot_tanger, "Fourgon Utilitaire ADII", "Renault", "VF1MA0003"),
        ]
        created_assets = {}
        for code, desig, cat_slug, origin, status, val, dep, detail, brand, serial in assets_data:
            asset, _ = Asset.objects.update_or_create(
                inventory_code=code,
                defaults={
                    "designation": desig,
                    "category": categories[cat_slug],
                    "legal_origin": origin,
                    "disposition_status": status,
                    "estimated_value": Decimal(val),
                    "depot": dep,
                    "dimensions_specs": detail,
                    "brand": brand,
                    "serial_or_model_ref": serial,
                    "entry_date": date(2025, 5, 18),
                    "created_by": admin_user,
                },
            )
            if not asset.primary_image:
                asset.primary_image.save(
                    f"asset_{code.lower()}.png",
                    generate_studio_image(desig, f"Réf: {code} • {dep.name}"),
                    save=True,
                )
            created_assets[code] = asset

        # 5. Auction Sessions
        now = timezone.now()
        session_main, _ = AuctionSession.objects.update_or_create(
            session_code="#2024-MAR-08",
            defaults={
                "tgr_reference": "CMI-RBT-774/25",
                "title": "Vente aux Enchères Publique - Mobilier, Informatique & Véhicules",
                "location_summary": "Parc DDE, Rabat & Casablanca",
                "opens_at": now - timedelta(hours=4),
                "closes_at": now + timedelta(hours=2, minutes=45, seconds=18),
                "status": AuctionSession.Status.LIVE,
                "mode": AuctionSession.Mode.ONLINE,
            },
        )
        AuctionSession.objects.update_or_create(
            session_code="#SEANCE-2025/12-RBT",
            defaults={
                "tgr_reference": "CMI-RBT-812/25",
                "title": "Vente Domaniale Rabat - Flotte Administrative & Matériel",
                "location_summary": "Dépôt Central Rabat - Hangar B & En Ligne",
                "opens_at": now - timedelta(hours=2),
                "closes_at": now + timedelta(days=2),
                "status": AuctionSession.Status.LIVE,
                "mode": AuctionSession.Mode.HYBRID,
            },
        )
        AuctionSession.objects.update_or_create(
            session_code="#SEANCE-2025/13-CAS",
            defaults={
                "tgr_reference": "CMI-CAS-291/25",
                "title": "Vente Spéciale Casablanca - Véhicules Haut de Gamme & Douanes",
                "location_summary": "Plateforme Nationale Domaines de l'État",
                "opens_at": now + timedelta(days=3),
                "closes_at": now + timedelta(days=6),
                "status": AuctionSession.Status.SCHEDULED,
                "mode": AuctionSession.Mode.ONLINE,
            },
        )
        session_past, _ = AuctionSession.objects.update_or_create(
            session_code="#SEANCE-2025/11-TNG",
            defaults={
                "tgr_reference": "CMI-TNG-104/25",
                "title": "Vente Dépôt Tanger Med - Lots Douaniers & Conteneurs",
                "location_summary": "Port Tanger-Med Hangar Inspecteurs",
                "opens_at": now - timedelta(days=10),
                "closes_at": now - timedelta(days=5),
                "status": AuctionSession.Status.AWARDED,
                "mode": AuctionSession.Mode.ONLINE,
            },
        )

        # 6. Auction Lots (matching all screenshots)
        lots_seed = [
            {
                "lot_code": "LOT-2024-V-089",
                "title": "Mercedes-Benz Classe S 400d 4MATIC",
                "subtitle": "Parc Prestige Ministère • Boîte Auto 9G-Tronic",
                "category": "vehicules-materiel-roulant",
                "sub_badge": "VÉHICULE",
                "depot": depot_rabat,
                "ref": "Réf. 089-V",
                "starting": 380000,
                "current": 450000,
                "reserve": 420000,
                "increment": 5000,
                "bid_count": 14,
                "ends_delta": timedelta(hours=4, minutes=12, seconds=35),
                "status": AuctionLot.Status.LIVE,
                "featured": True,
                "featured_priority": 1,
                "specs": [("Année", "2022", "slate"), ("Kilométrage", "41 200 km", "slate"), ("État", "● Très Bon", "green")],
                "detail_specs": [("Marque / Modèle", "Mercedes-Benz S 400d"), ("Année", "2022"), ("Kilométrage", "41,200 km"), ("Motorisation", "Diesel - 3.0L 4MATIC"), ("État Général", "Très Bon"), ("Localisation", "Parc DDE, Rabat")],
                "color": (12, 24, 44),
            },
            {
                "lot_code": "LOT-2024-I-012",
                "title": "Parc Ordinateurs Réformés & Écrans 24\"",
                "subtitle": "Direction des Finances • 40 Postes Complets",
                "category": "materiel-informatique",
                "sub_badge": "Informatique",
                "depot": depot_rabat,
                "ref": "Réf. 012-I",
                "starting": 80000,
                "current": 100000,
                "reserve": 90000,
                "increment": 2000,
                "bid_count": 9,
                "ends_delta": timedelta(minutes=45),
                "status": AuctionLot.Status.ENDING_SOON,
                "featured": True,
                "featured_priority": 2,
                "specs": [("Quantité", "40 Postes", "slate"), ("Équipement", "UC + Écrans 24\"", "slate"), ("État", "Opérationnel", "green")],
                "detail_specs": [("Composition", "40 Unités Centrales + Écrans"), ("Marque", "Dell OptiPlex"), ("État Général", "Opérationnel"), ("Localisation", "Parc DDE, Rabat")],
                "color": (20, 46, 62),
            },
            {
                "lot_code": "LOT-2024-F-118",
                "title": "Lot Mobilier de Bureau & Chaises Direction",
                "subtitle": "Annexe Administrative • 25 Ensembles",
                "category": "mobilier-bureautique",
                "sub_badge": "Mobilier",
                "depot": depot_rabat,
                "ref": "Réf. 118-F",
                "starting": 35000,
                "current": 42000,
                "reserve": 38000,
                "increment": 1000,
                "bid_count": 6,
                "ends_delta": timedelta(days=3),
                "status": AuctionLot.Status.LIVE,
                "featured": True,
                "featured_priority": 3,
                "specs": [("Nombre", "25 Ensembles", "slate"), ("Composition", "Bureaux + Sièges", "slate"), ("État", "● Très Bon", "green")],
                "detail_specs": [("Composition", "25 Bureaux + Chaises"), ("Matériau", "Bois massif & Métal"), ("État Général", "Très Bon"), ("Localisation", "Parc DDE, Rabat")],
                "color": (52, 38, 28),
            },
            {
                "lot_code": "LOT-2024-B-205",
                "title": "Lot Photocopieurs & Imprimantes Professionnelles",
                "subtitle": "Parc Bureautique Central • Multifonctions A3/A4",
                "category": "materiel-informatique",
                "sub_badge": "Bureautique",
                "depot": depot_casa,
                "ref": "Réf. 205-B",
                "starting": 50000,
                "current": 65000,
                "reserve": 55000,
                "increment": 1000,
                "bid_count": 8,
                "ends_delta": timedelta(days=2),
                "status": AuctionLot.Status.LIVE,
                "featured": True,
                "featured_priority": 4,
                "specs": [("Quantité", "18 Appareils", "slate"), ("Marques", "Canon & Ricoh", "slate"), ("État", "Opérationnel", "green")],
                "detail_specs": [("Quantité", "18 Photocopieurs A3"), ("Marque", "Canon / Ricoh"), ("État Général", "Opérationnel"), ("Localisation", "Parc DDE, Casablanca")],
                "color": (30, 41, 59),
            },
            {
                "lot_code": "LOT #V-2024-892",
                "title": "BMW R 1250 GS Moto d'Escorte",
                "subtitle": "Escorte Officielle & Sécurité Routière",
                "category": "vehicules-materiel-roulant",
                "sub_badge": "Moto Administrative",
                "depot": depot_rabat,
                "ref": "Réf. 892-A",
                "starting": 120000,
                "current": 145000,
                "reserve": 135000,
                "increment": 1000,
                "bid_count": 12,
                "ends_delta": timedelta(hours=2, minutes=15),
                "status": AuctionLot.Status.LIVE,
                "featured": False,
                "featured_priority": 0,
                "winner": mehdi,
                "specs": [("Année", "2021", "slate"), ("Kilométrage", "32 400 km", "slate"), ("État", "● Très Bon", "green")],
                "detail_specs": [("Marque / Modèle", "BMW R 1250 GS"), ("Année", "2021"), ("Kilométrage", "32,400 km"), ("Motorisation", "Boxer 1254 cc"), ("État Général", "Très Bon"), ("Localisation", "Parc DDE, Rabat")],
                "color": (17, 24, 39),
            },
            {
                "lot_code": "LOT #V-2024-893",
                "title": "Toyota Hilux Double Cabine 2.4 D-4D",
                "subtitle": "Service des Eaux et Forêts • 4WD Boîte Manuel",
                "category": "vehicules-materiel-roulant",
                "sub_badge": "Pick-up 4x4",
                "depot": depot_casa,
                "ref": "Réf. 893-T",
                "starting": 160000,
                "current": 182000,
                "reserve": 170000,
                "increment": 2000,
                "bid_count": 18,
                "ends_delta": timedelta(hours=3, minutes=20),
                "status": AuctionLot.Status.LIVE,
                "featured": False,
                "featured_priority": 0,
                "winner": youssef,
                "specs": [("Année", "2020", "slate"), ("Kilométrage", "114 200 km", "slate"), ("État", "● Très Bon", "green")],
                "detail_specs": [("Marque / Modèle", "Toyota Hilux 2.4 D-4D"), ("Année", "2020"), ("Kilométrage", "114,200 km"), ("Transmission", "4WD Boîte Manuel"), ("État Général", "Très Bon"), ("Localisation", "Parc DDE, Casablanca")],
                "color": (56, 48, 36),
            },
            {
                "lot_code": "LOT #V-2024-894",
                "title": "Volkswagen Passat 2.0 TDI Business",
                "subtitle": "Direction Générale des Impôts • DSG7 Auto",
                "category": "vehicules-materiel-roulant",
                "sub_badge": "Berline",
                "depot": depot_rabat,
                "ref": "Réf. 894-V",
                "starting": 95000,
                "current": 110000,
                "reserve": 100000,
                "increment": 1000,
                "bid_count": 18,
                "ends_delta": timedelta(hours=1, minutes=50),
                "status": AuctionLot.Status.LIVE,
                "featured": False,
                "featured_priority": 0,
                "winner": youssef,
                "specs": [("Année", "2018", "slate"), ("Kilométrage", "128 900 km", "slate"), ("État", "● Bon État", "amber")],
                "detail_specs": [("Marque / Modèle", "Volkswagen Passat 2.0 TDI"), ("Année", "2018"), ("Kilométrage", "128,900 km"), ("Motorisation", "Diesel - DSG7 Auto"), ("État Général", "Bon État"), ("Localisation", "Parc DDE, Rabat")],
                "color": (25, 32, 44),
            },
            {
                "lot_code": "LOT #M-2024-412",
                "title": "Lot de Mobilier Administratif & Bureaux Ergonomiques",
                "subtitle": "Direction Régionale des Impôts • 45 postes complets",
                "category": "mobilier-bureautique",
                "sub_badge": "Mobilier & Bureaux",
                "depot": depot_rabat,
                "ref": "Réf. 412-MOB",
                "starting": 45000,
                "current": 58500,
                "reserve": 50000,
                "increment": 500,
                "bid_count": 11,
                "ends_delta": timedelta(hours=5),
                "status": AuctionLot.Status.LIVE,
                "featured": False,
                "featured_priority": 0,
                "winner": company_user,
                "specs": [("Nombre", "45 Postes", "slate"), ("Composition", "Bureaux + Fauteuils", "slate"), ("État", "● Très Bon", "green")],
                "detail_specs": [("Nombre", "45 Postes complets"), ("Composition", "Bureaux + Caissons + Fauteuils"), ("État Général", "Très Bon"), ("Localisation", "Parc DDE, Rabat")],
                "color": (60, 44, 30),
            },
            {
                "lot_code": "LOT #I-2024-730",
                "title": "Parc Informatique : 60 Unités Centrales & Écrans",
                "subtitle": "Ministère de l'Équipement • Postes Dell & HP Core i7",
                "category": "materiel-informatique",
                "sub_badge": "Matériel Informatique",
                "depot": depot_casa,
                "ref": "Réf. 730-INF",
                "starting": 70000,
                "current": 89000,
                "reserve": 80000,
                "increment": 1000,
                "bid_count": 19,
                "ends_delta": timedelta(hours=6),
                "status": AuctionLot.Status.LIVE,
                "featured": False,
                "featured_priority": 0,
                "winner": company_user,
                "specs": [("Quantité", "60 Lots", "slate"), ("Équipement", "UC + Écrans 24\"", "slate"), ("État", "Opérationnel", "green")],
                "detail_specs": [("Quantité", "60 Unités Centrales + Écrans"), ("Processeur", "Intel Core i7"), ("État Général", "Opérationnel"), ("Localisation", "Parc DDE, Casablanca")],
                "color": (22, 39, 58),
            },
            {
                "lot_code": "LOT #M-2024-518",
                "title": "Lot de 120 Fauteuils Ergonomiques & Sièges de Bureau",
                "subtitle": "Direction Générale des Impôts • Dossiers Mesh & Accoudoirs Réglables",
                "category": "mobilier-bureautique",
                "sub_badge": "Mobilier & Sièges",
                "depot": depot_rabat,
                "ref": "Réf. 518-MOB",
                "starting": 36000,
                "current": 48500,
                "reserve": 42000,
                "increment": 500,
                "bid_count": 16,
                "ends_delta": timedelta(hours=7),
                "status": AuctionLot.Status.LIVE,
                "featured": False,
                "featured_priority": 0,
                "winner": youssef,
                "specs": [("Quantité", "120 Sièges", "slate"), ("Type", "Mesh Ergonomique", "slate"), ("État", "● Très Bon", "green")],
                "detail_specs": [("Quantité", "120 Sièges ergonomiques"), ("Type", "Dossier Mesh"), ("État Général", "Très Bon"), ("Localisation", "Parc DDE, Rabat")],
                "color": (38, 43, 52),
            },
            {
                "lot_code": "LOT #V-2024-895",
                "title": "Peugeot 508 Berline 2.0 HDi",
                "subtitle": "Parc DDE Rabat • Véhicule de Fonction Administratif",
                "category": "vehicules-materiel-roulant",
                "sub_badge": "Berline",
                "depot": depot_rabat,
                "ref": "Réf. 895-P",
                "starting": 120000,
                "current": 145000,
                "reserve": 135000,
                "increment": 1000,
                "bid_count": 12,
                "ends_delta": timedelta(minutes=35),
                "status": AuctionLot.Status.LIVE,
                "featured": False,
                "featured_priority": 0,
                "winner": mehdi,
                "specs": [("Année", "2019", "slate"), ("Kilométrage", "85 430 km", "slate"), ("État", "● Bon État", "amber")],
                "detail_specs": [("Marque / Modèle", "Peugeot 508"), ("Année", "2019"), ("Kilométrage", "85,430 km"), ("Motorisation", "Diesel - 2.0 HDi"), ("État Général", "Bon État"), ("Localisation", "Parc DDE, Rabat")],
                "color": (14, 42, 74),
            },
            {
                "lot_code": "#M-2024-104",
                "title": "Moto BMW R 1250 GS Adventure",
                "subtitle": "Parc DDE, Rabat - Hay Riad • Adjudication validée",
                "category": "vehicules-materiel-roulant",
                "sub_badge": "Moto",
                "depot": depot_rabat,
                "ref": "Réf. 104-M",
                "starting": 120000,
                "current": 145000,
                "reserve": 130000,
                "increment": 1000,
                "bid_count": 15,
                "ends_delta": timedelta(hours=-12),
                "status": AuctionLot.Status.SOLD,
                "featured": False,
                "featured_priority": 0,
                "winner": mehdi,
                "specs": [("Année", "2021", "slate"), ("Kilométrage", "24 150 km", "slate"), ("État", "✓ Très Bon État", "green")],
                "detail_specs": [("Marque / Modèle", "BMW R 1250 GS"), ("Année", "2021"), ("Kilométrage", "24,150 km"), ("État Général", "Très Bon État"), ("Localisation d'enlèvement", "Parc DDE, Rabat - Hay Riad")],
                "color": (20, 26, 36),
            },
            {
                "lot_code": "#LOT-2025-072",
                "title": "Flotte 3 Berlines Peugeot 508 HDI Administratives",
                "subtitle": "Flotte administrative réformée • 3 articles",
                "category": "vehicules-materiel-roulant",
                "sub_badge": "Flotte Véhicules",
                "depot": depot_rabat,
                "ref": "Réf. 072-F",
                "starting": 240000,
                "current": 215000,
                "reserve": 240000,
                "increment": 5000,
                "bid_count": 3,
                "ends_delta": timedelta(days=-5),
                "status": AuctionLot.Status.UNSOLD,
                "unsold_reason": "Offres inférieures au prix de réserve domanial",
                "featured": False,
                "featured_priority": 0,
                "specs": [("Articles", "3 unités", "slate"), ("Caution", "20%", "slate"), ("État", "Bon état", "green")],
                "detail_specs": [("Composition", "3 Berlines Peugeot 508 HDI"), ("Statut", "Infructueux"), ("Localisation", "Parc DDE, Rabat")],
                "color": (30, 35, 45),
            },
        ]

        lot_objs = {}
        for idx, item in enumerate(lots_seed, start=1):
            ends_at = now + item["ends_delta"]
            starts_at = now - timedelta(days=2)
            sess = session_past if item["status"] in (AuctionLot.Status.SOLD, AuctionLot.Status.UNSOLD) else session_main
            lot, _ = AuctionLot.objects.update_or_create(
                lot_code=item["lot_code"],
                defaults={
                    "session": sess,
                    "session_order": idx,
                    "seller": admin_user,
                    "title": item["title"],
                    "subtitle": item["subtitle"],
                    "category": categories[item["category"]],
                    "subcategory_badge": item["sub_badge"],
                    "depot": item["depot"],
                    "reference_code": item["ref"],
                    "starting_price": Decimal(item["starting"]),
                    "reserve_price": Decimal(item["reserve"]),
                    "current_price": Decimal(item["current"]),
                    "min_increment": Decimal(item["increment"]),
                    "deposit_percent": Decimal("10"),
                    "bid_count": item["bid_count"],
                    "starts_at": starts_at,
                    "ends_at": ends_at,
                    "status": item["status"],
                    "ends_delta": item["ends_delta"],
                    "unsold_reason": item.get("unsold_reason", ""),
                    "winner": item.get("winner"),
                    "is_featured": item["featured"],
                    "featured_priority": item["featured_priority"],
                    "summary_specs": [{"label": l, "value": v, "tone": t} for l, v, t in item["specs"]],
                    "description": f"{item['title']} — {item['subtitle']}. Vente publique officielle sous l'égide de la Direction des Domaines de l'État.",
                    "delivery_conditions": "Enlèvement obligatoire sous 10 jours ouvrés à compter de la validation du PV d'adjudication. Frais d'enregistrement et adjudication de 10% en sus.",
                },
            )
            if not lot.images.exists():
                for img_i in range(1, 4 if item["lot_code"] == "LOT #V-2024-895" else 2):
                    img = LotImage(lot=lot, display_order=img_i, is_primary=(img_i == 1))
                    img.image.save(
                        f"lot_{idx}_{img_i}.png",
                        generate_studio_image(item["title"], f"{item['lot_code']} • Vue {img_i}", bg_top=item["color"]),
                        save=True,
                    )
            if not lot.specifications.exists():
                for s_i, (lbl, val) in enumerate(item["detail_specs"], start=1):
                    LotSpecification.objects.create(lot=lot, label=lbl, value=val, display_order=s_i)
            lot_objs[item["lot_code"]] = lot

        # 7. Sample Bids & Historical Bidders across ALL lots
        old_pool = [karim, salma, omar, youssef, company_user]
        for l_idx, (l_code, lot) in enumerate(lot_objs.items()):
            if lot.bids.exists():
                continue

            inc = lot.min_increment or Decimal("1000")
            final_price = lot.current_price if lot.current_price > 0 else lot.starting_price
            top_bidder = lot.winner or old_pool[l_idx % len(old_pool)]
            if not lot.winner and lot.status in (AuctionLot.Status.LIVE, AuctionLot.Status.ENDING_SOON):
                lot.winner = top_bidder
                lot.save(update_fields=["winner"])

            # Build 3 prior losing bids + 1 current winning bid
            if l_code == "LOT #V-2024-895":
                steps = [(karim, final_price - inc * 3), (mehdi, final_price - inc * 2), (youssef, final_price - inc), (mehdi, final_price)]
            elif l_code == "LOT #V-2024-892":
                steps = [(salma, final_price - inc * 2), (youssef, final_price - inc), (mehdi, final_price)]
            elif l_code == "LOT #V-2024-894":
                steps = [(karim, final_price - inc * 2), (mehdi, final_price - inc), (youssef, final_price)]
            elif l_code == "#M-2024-104":
                steps = [(omar, final_price - inc * 2), (youssef, final_price - inc), (mehdi, final_price)]
            else:
                b1 = old_pool[(l_idx + 1) % len(old_pool)]
                b2 = old_pool[(l_idx + 2) % len(old_pool)]
                b3 = old_pool[(l_idx + 3) % len(old_pool)]
                if b2 == top_bidder:
                    b2 = salma if top_bidder != salma else karim
                steps = [
                    (b1, max(lot.starting_price, final_price - inc * 3)),
                    (b2, max(lot.starting_price + inc, final_price - inc * 2)),
                    (b3 if b3 != top_bidder else omar, max(lot.starting_price + inc * 2, final_price - inc)),
                    (top_bidder, final_price),
                ]

            for s_idx, (bidder_u, amt) in enumerate(steps):
                is_win = (s_idx == len(steps) - 1) and (lot.status != AuctionLot.Status.UNSOLD)
                Bid.objects.create(
                    lot=lot,
                    bidder=bidder_u,
                    amount=amt,
                    deposit_required=lot.compute_deposit(amt),
                    is_winning=is_win,
                )

        # Ensure Mehdi's demo DepositHolds, Watchlist & Notifications exist
        lot_won = lot_objs["#M-2024-104"]
        lot_bmw = lot_objs["LOT #V-2024-892"]
        lot_peugeot = lot_objs["LOT #V-2024-895"]
        lot_passat = lot_objs["LOT #V-2024-894"]

        DepositHold.objects.get_or_create(
            reference="TGR-2025-104-MEH",
            defaults={
                "user": mehdi,
                "lot": lot_won,
                "amount": Decimal("15000"),
                "method": DepositHold.Method.TGR,
                "status": DepositHold.Status.LOCKED,
            },
        )
        DepositHold.objects.get_or_create(
            reference="TGR-2025-892-MEH",
            defaults={
                "user": mehdi,
                "lot": lot_bmw,
                "amount": Decimal("15000"),
                "method": DepositHold.Method.TGR,
                "status": DepositHold.Status.LOCKED,
            },
        )
        DepositHold.objects.get_or_create(
            reference="CMI-2025-895-MEH",
            defaults={
                "user": mehdi,
                "lot": lot_peugeot,
                "amount": Decimal("15000"),
                "method": DepositHold.Method.CMI,
                "status": DepositHold.Status.LOCKED,
            },
        )

        WatchlistItem.objects.get_or_create(user=mehdi, lot=lot_bmw)
        WatchlistItem.objects.get_or_create(user=mehdi, lot=lot_objs["LOT-2024-V-089"])

        if not Notification.objects.filter(user=mehdi).exists():
            Notification.objects.create(
                user=mehdi,
                notif_type=Notification.NotifType.CAUTION_VALIDATED,
                title="Caution validée",
                message="Transfert TGR de 15,000 MAD confirmé.",
                lot=lot_bmw,
            )
            Notification.objects.create(
                user=mehdi,
                notif_type=Notification.NotifType.OUTBID,
                title="Enchère surpassée",
                message="Quelqu'un a surenchéri sur le Lot LOT #V-2024-894 (Volkswagen Passat).",
                lot=lot_passat,
            )
            Notification.objects.create(
                user=mehdi,
                notif_type=Notification.NotifType.ACCOUNT_VERIFIED,
                title="Inscription validée",
                message="Bienvenue sur le portail des Domaines de l'État.",
            )

        self.stdout.write(self.style.SUCCESS("Seed data created successfully!"))
