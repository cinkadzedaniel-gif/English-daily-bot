import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import database
from routers.premium import pre_checkout, successful_payment


class PremiumStarsTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db_patch = patch.object(database, "DB_PATH", Path(self.temp.name) / "premium.db")
        self.db_patch.start()
        database.init_db()

    def tearDown(self):
        self.db_patch.stop()
        self.temp.cleanup()

    def test_stars_payment_is_validated_and_grants_access_once(self):
        database.accept_premium_terms(51, "terms-v1")
        payload = "premium30:51:opaque"
        database.prepare_star_invoice(payload, 51, 25)
        self.assertTrue(database.star_invoice_is_valid(payload, 51, 25))
        self.assertFalse(database.star_invoice_is_valid(payload, 52, 25))
        self.assertFalse(database.star_invoice_is_valid(payload, 51, 24))
        self.assertTrue(database.record_star_payment(payload, 51, 25, "charge-1", 30))
        self.assertIsNotNone(database.premium_expiry(51))
        self.assertFalse(database.record_star_payment(payload, 51, 25, "charge-1", 30))
        with database.connect() as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM premium_star_payments WHERE user_id=51 AND status='paid'").fetchone()[0], 1)

    async def test_successful_payment_only_grants_for_verified_star_charge(self):
        database.prepare_star_invoice("premium30:61:opaque", 61, 25)
        payment = SimpleNamespace(currency="XTR", total_amount=25, invoice_payload="premium30:61:opaque", telegram_payment_charge_id="charge-61")
        message = SimpleNamespace(successful_payment=payment, from_user=SimpleNamespace(id=61), answer=AsyncMock())
        with patch("routers.premium.PRICE_STARS", 25):
            await successful_payment(message)
        self.assertIsNotNone(database.premium_expiry(61))
        self.assertIn("Оплату підтверджено", message.answer.await_args.args[0])

    async def test_precheckout_requires_terms_and_matching_stars_invoice(self):
        database.accept_premium_terms(62, "2026-12-v1")
        database.prepare_star_invoice("premium30:62:opaque", 62, 25)
        query = SimpleNamespace(
            currency="XTR", total_amount=25, invoice_payload="premium30:62:opaque",
            from_user=SimpleNamespace(id=62), answer=AsyncMock(),
        )
        with patch("routers.premium.PRICE_STARS", 25):
            await pre_checkout(query)
        query.answer.assert_awaited_once_with(ok=True, error_message=None)

    def test_duplicate_payment_does_not_grant_another_entitlement(self):
        database.prepare_star_invoice("premium30:71:opaque", 71, 25)
        first = database.record_star_payment("premium30:71:opaque", 71, 25, "charge-71")
        second = database.record_star_payment("premium30:71:opaque", 71, 25, "charge-71")
        self.assertTrue(first)
        self.assertFalse(second)

    def test_free_promo_is_once_per_user_and_limited_to_ten_accounts(self):
        status, expiry = database.redeem_free_premium("eegift30daniel7k4m", 81, max_uses=2)
        self.assertEqual(status, "granted")
        self.assertIsNotNone(expiry)
        repeated, _ = database.redeem_free_premium("EEGIFT30DANIEL7K4M", 81, max_uses=2)
        self.assertEqual(repeated, "already_used")
        self.assertEqual(database.redeem_free_premium("eegift30daniel7k4m", 82, max_uses=2)[0], "granted")
        self.assertEqual(database.redeem_free_premium("eegift30daniel7k4m", 83, max_uses=2)[0], "exhausted")
        self.assertIsNotNone(database.premium_expiry(81))


if __name__ == "__main__":
    unittest.main()
