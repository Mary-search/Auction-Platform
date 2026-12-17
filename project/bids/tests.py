from datetime import timedelta
from decimal import Decimal

from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from accounts.models import User
from auctions.models import AuctionLot, Category
from bids.models import AutoBidConfig, Bid, Notification
from bids.services import configure_auto_bid, disable_auto_bid, place_bid, sync_auction_states
from payments.models import DepositHold, Order, PlatformSettings


class BiddingEngineTests(TestCase):
    def setUp(self):
        PlatformSettings.get_solo()
        self.cat = Category.objects.create(name="Véhicules", slug="vehicules")
        self.seller = User.objects.create_user(
            username="seller", email="seller@etat.ma", password="Password123!"
        )
        self.bidder1 = User.objects.create_user(
            username="bidder1", email="b1@example.ma", password="Password123!",
            first_name="Karim", last_name="Tazi",
        )
        self.bidder2 = User.objects.create_user(
            username="bidder2", email="b2@example.ma", password="Password123!",
            first_name="Salma", last_name="Bennani",
        )
        now = timezone.now()
        self.lot = AuctionLot.objects.create(
            lot_code="LOT-TEST-01",
            seller=self.seller,
            title="Lot Test",
            category=self.cat,
            starting_price=Decimal("10000"),
            reserve_price=Decimal("12000"),
            current_price=Decimal("0"),
            min_increment=Decimal("1000"),
            deposit_percent=Decimal("10"),
            starts_at=now - timedelta(hours=1),
            ends_at=now + timedelta(hours=2),
            status=AuctionLot.Status.LIVE,
        )

    def test_seller_cannot_bid_on_own_lot(self):
        bid, _, err = place_bid("LOT-TEST-01", self.seller, Decimal("10000"))
        self.assertIsNone(bid)
        self.assertIn("créé", err)

    def test_minimum_increment_and_outbid_notification(self):
        # First bid at starting_price succeeds
        b1, lot, err = place_bid("LOT-TEST-01", self.bidder1, Decimal("10000"))
        self.assertIsNone(err)
        self.assertEqual(lot.current_price, Decimal("10000"))
        self.assertEqual(lot.winner, self.bidder1)

        # Bid below min_increment fails
        b_low, _, err_low = place_bid("LOT-TEST-01", self.bidder2, Decimal("10500"))
        self.assertIsNone(b_low)
        self.assertIn("11 000", err_low)

        # Valid higher bid succeeds & notifies bidder1
        b2, lot, err2 = place_bid("LOT-TEST-01", self.bidder2, Decimal("12000"))
        self.assertIsNone(err2)
        self.assertEqual(lot.winner, self.bidder2)
        self.assertEqual(lot.bid_count, 2)
        self.assertTrue(
            Notification.objects.filter(
                user=self.bidder1, notif_type=Notification.NotifType.OUTBID, lot=lot
            ).exists()
        )
        b1.refresh_from_db()
        self.assertFalse(b1.is_winning)
        self.assertTrue(b2.is_winning)

    def test_anti_sniping_extends_end_time(self):
        now = timezone.now()
        self.lot.ends_at = now + timedelta(seconds=20)
        self.lot.save()

        _, lot, err = place_bid("LOT-TEST-01", self.bidder1, Decimal("10000"))
        self.assertIsNone(err)
        self.assertGreater(lot.ends_at, now + timedelta(seconds=45))
        self.assertEqual(lot.status, AuctionLot.Status.ENDING_SOON)

    def test_cannot_bid_on_upcoming_or_expired_lot(self):
        now = timezone.now()
        self.lot.status = AuctionLot.Status.UPCOMING
        self.lot.starts_at = now + timedelta(hours=1)
        self.lot.save()
        bid, _, err = place_bid("LOT-TEST-01", self.bidder1, Decimal("10000"))
        self.assertIsNone(bid)
        self.assertIn("pas encore débuté", err)

        self.lot.status = AuctionLot.Status.LIVE
        self.lot.starts_at = now - timedelta(hours=2)
        self.lot.ends_at = now - timedelta(seconds=5)
        self.lot.save()
        bid2, _, err2 = place_bid("LOT-TEST-01", self.bidder1, Decimal("10000"))
        self.assertIsNone(bid2)
        self.assertIn("terminée", err2)

    def test_close_auctions_sold_winner_and_deposit_release(self):
        place_bid("LOT-TEST-01", self.bidder1, Decimal("10000"))
        place_bid("LOT-TEST-01", self.bidder2, Decimal("13000"))

        self.lot.ends_at = timezone.now() - timedelta(seconds=10)
        self.lot.save()

        call_command("close_auctions")
        self.lot.refresh_from_db()

        self.assertEqual(self.lot.status, AuctionLot.Status.SOLD)
        self.assertEqual(self.lot.winner, self.bidder2)
        order = Order.objects.get(lot=self.lot)
        self.assertEqual(order.buyer, self.bidder2)
        self.assertEqual(order.winning_amount, Decimal("13000"))
        self.assertEqual(order.adjudication_fee, Decimal("1300"))
        self.assertEqual(order.deposit_credited, Decimal("1300"))
        self.assertEqual(order.net_total, Decimal("13000"))

        dep1 = DepositHold.objects.get(user=self.bidder1, lot=self.lot)
        dep2 = DepositHold.objects.get(user=self.bidder2, lot=self.lot)
        self.assertEqual(dep1.status, DepositHold.Status.RELEASED)
        self.assertEqual(dep2.status, DepositHold.Status.LOCKED)

    def test_close_auctions_unsold_when_below_reserve(self):
        place_bid("LOT-TEST-01", self.bidder1, Decimal("11000"))  # below 12000 reserve
        self.lot.ends_at = timezone.now() - timedelta(seconds=10)
        self.lot.save()

        stats = sync_auction_states()
        self.lot.refresh_from_db()

        self.assertEqual(stats["unsold"], 1)
        self.assertEqual(self.lot.status, AuctionLot.Status.UNSOLD)
        self.assertIsNone(self.lot.winner)
        self.assertIn("réserve", self.lot.unsold_reason)
        dep1 = DepositHold.objects.get(user=self.bidder1, lot=self.lot)
        self.assertEqual(dep1.status, DepositHold.Status.RELEASED)


class AutoBidEngineTests(TestCase):
    def setUp(self):
        PlatformSettings.get_solo()
        self.cat = Category.objects.create(name="Véhicules", slug="vehicules-ab")
        self.seller = User.objects.create_user(
            username="seller_ab", email="seller_ab@etat.ma", password="Password123!"
        )
        self.b1 = User.objects.create_user(
            username="ab1", email="ab1@example.ma", password="Password123!",
            first_name="Karim", last_name="Tazi",
        )
        self.b2 = User.objects.create_user(
            username="ab2", email="ab2@example.ma", password="Password123!",
            first_name="Salma", last_name="Bennani",
        )
        self.b3 = User.objects.create_user(
            username="ab3", email="ab3@example.ma", password="Password123!",
            first_name="Omar", last_name="Mansouri",
        )
        now = timezone.now()
        self.lot = AuctionLot.objects.create(
            lot_code="LOT-AB-01",
            seller=self.seller,
            title="Lot Auto-Bid Test",
            category=self.cat,
            starting_price=Decimal("10000"),
            reserve_price=Decimal("10000"),
            current_price=Decimal("0"),
            min_increment=Decimal("1000"),
            deposit_percent=Decimal("10"),
            starts_at=now - timedelta(hours=1),
            ends_at=now + timedelta(hours=2),
            status=AuctionLot.Status.LIVE,
        )

    def test_single_autobid_responds_by_min_increment_and_respects_max(self):
        # b1 sets Auto-Bid max 15,000 -> places initial bid at 10,000
        agent, lot, err = configure_auto_bid("LOT-AB-01", self.b1, Decimal("15000"))
        self.assertIsNone(err)
        self.assertTrue(agent.is_active)
        self.assertEqual(lot.current_price, Decimal("10000"))
        self.assertEqual(lot.winner, self.b1)

        # b2 places manual bid 12,000 -> b1 auto-bids 13,000 (+1,000)
        _, lot, err = place_bid("LOT-AB-01", self.b2, Decimal("12000"))
        self.assertIsNone(err)
        self.assertEqual(lot.current_price, Decimal("13000"))
        self.assertEqual(lot.winner, self.b1)
        latest_bid = lot.bids.order_by("-amount", "-created_at").first()
        self.assertTrue(latest_bid.is_auto)

        # b2 places manual bid 16,000 (exceeds b1's 15,000 max) -> b1 must NOT exceed 15,000
        _, lot, err = place_bid("LOT-AB-01", self.b2, Decimal("16000"))
        self.assertIsNone(err)
        self.assertEqual(lot.current_price, Decimal("16000"))
        self.assertEqual(lot.winner, self.b2)
        agent.refresh_from_db()
        self.assertFalse(agent.is_active)
        self.assertTrue(agent.exceeded_notified)
        self.assertFalse(
            Bid.objects.filter(lot=lot, bidder=self.b1, amount__gt=Decimal("15000")).exists()
        )

    def test_two_simultaneous_autobidders_duel_by_min_increment(self):
        # b1 max 15,000; b2 max 20,000 -> steps 10k (b1), 11k (b2), 12k (b1), 13k (b2), 14k (b1), 15k (b2)
        configure_auto_bid("LOT-AB-01", self.b1, Decimal("15000"))
        agent2, lot, err = configure_auto_bid("LOT-AB-01", self.b2, Decimal("20000"))
        self.assertIsNone(err)
        self.assertEqual(lot.winner, self.b2)
        self.assertEqual(lot.current_price, Decimal("15000"))
        self.assertEqual(lot.bid_count, 6)
        self.assertTrue(agent2.is_active)
        agent1 = AutoBidConfig.objects.get(lot=lot, user=self.b1)
        self.assertFalse(agent1.is_active)
        self.assertFalse(
            Bid.objects.filter(lot=lot, bidder=self.b1, amount__gt=Decimal("15000")).exists()
        )

    def test_three_simultaneous_autobidders_and_large_gap(self):
        configure_auto_bid("LOT-AB-01", self.b1, Decimal("14000"))
        configure_auto_bid("LOT-AB-01", self.b2, Decimal("50000"))
        _, lot, err = configure_auto_bid("LOT-AB-01", self.b3, Decimal("90000"))
        self.assertIsNone(err)
        self.assertEqual(lot.winner, self.b3)
        self.assertEqual(lot.current_price, Decimal("51000"))
        self.assertLessEqual(lot.current_price, Decimal("90000"))

    def test_equal_max_tie_goes_to_earlier_agent(self):
        configure_auto_bid("LOT-AB-01", self.b1, Decimal("15000"))
        agent2, lot, err = configure_auto_bid("LOT-AB-01", self.b2, Decimal("15000"))
        self.assertIsNone(err)
        self.assertEqual(lot.winner, self.b1)
        self.assertEqual(lot.current_price, Decimal("15000"))
        self.assertFalse(agent2.is_active)

    def test_http_endpoints_and_disable_and_auction_end_cleanup(self):
        self.client.force_login(self.b1)
        resp = self.client.post(
            "/encheres/auto-bid/LOT-AB-01/", {"max_amount": "18000"}, follow=True
        )
        self.assertEqual(resp.status_code, 200)
        html = resp.content.decode()
        self.assertIn("Plafond actif", html)
        self.assertIn("18 000 MAD", html)
        self.assertIn("Auto", html)

        # Disable via HTTP
        resp2 = self.client.post(
            "/encheres/auto-bid/LOT-AB-01/desactiver/", follow=True
        )
        self.assertEqual(resp2.status_code, 200)
        self.assertFalse(AutoBidConfig.objects.get(lot=self.lot, user=self.b1).is_active)

        # Re-enable and expire auction -> auto-bid deactivated cleanly on close
        configure_auto_bid("LOT-AB-01", self.b1, Decimal("18000"))
        self.lot.ends_at = timezone.now() - timedelta(seconds=5)
        self.lot.save()
        sync_auction_states()
        self.assertFalse(AutoBidConfig.objects.get(lot=self.lot, user=self.b1).is_active)

