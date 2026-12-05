"""Real-browser regression tests. Run only against an isolated test environment.

No auth/session mocks: success checks use the customer's name/password UI and
read persisted owned orders through the real backend. Screenshots stay outside
the checkout. CI supplies its own isolated test URL and fixture credentials.
"""
import os
import unittest
from pathlib import Path
from playwright.async_api import async_playwright, expect

BASE_URL = os.environ.get("E2E_BASE_URL", "http://localhost:8080").rstrip("/")
NAME = os.environ.get("E2E_CUSTOMER_NAME", "عميل اختبار متجر")
PASSWORD = os.environ.get("E2E_CUSTOMER_PASSWORD", "DemoStoreTest2026!")
OWN_ORDER = os.environ.get("E2E_OWN_ORDER", "910001")
OTHER_ORDER = os.environ.get("E2E_OTHER_ORDER", "910002")
PRODUCT = os.environ.get("E2E_PRODUCT_NAME", "ساندويتش اختبار")
ARTIFACTS = Path(os.environ.get("E2E_ARTIFACTS", "/tmp/browser/store-regressions"))


class StoreChecks:
    async def asyncSetUp(self):
        self.pw = await async_playwright().start()
        self.browser = await getattr(self.pw, self.engine).launch(headless=True)
        options = self.pw.devices[self.device].copy() if self.device else {
            "viewport": self.viewport
        }
        options.pop("default_browser_type", None)
        self.context = await self.browser.new_context(**options)
        # The sandbox's Python Playwright integration routes its draft backend.
        # A regular CI installation simply uses the supplied test site's URL.
        self.page = await self.context.new_page()
        self.errors = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))
        response = await self.page.goto(BASE_URL + "/", wait_until="domcontentloaded")
        self.assertIsNotNone(response)
        self.assertEqual(response.status, 200)
        await expect(self.page.get_by_role("button", name="تسجيل الدخول", exact=True)).to_be_visible()
        await expect(self.page.get_by_role("heading", name=PRODUCT, exact=True)).to_be_visible(timeout=30000)
        await expect(self.page.get_by_role("status", name="أهلًا بك في ميم")).to_have_count(0, timeout=10000)

    async def asyncTearDown(self):
        ARTIFACTS.mkdir(parents=True, exist_ok=True)
        await expect(self.page.get_by_role("status", name="أهلًا بك في ميم")).to_have_count(0, timeout=10000)
        # Finish visual transitions before capturing the verified end state.
        await self.page.wait_for_timeout(800)
        # Signed-in views and UI state, never tokens or network payloads.
        await self.page.screenshot(path=str(ARTIFACTS / f"{self.id()}.png"))
        await self.browser.close()
        await self.pw.stop()
        self.assertEqual(self.errors, [], "Browser runtime errors occurred")

    async def assert_fits(self):
        self.assertTrue(await self.page.evaluate(
            "document.documentElement.scrollWidth <= window.innerWidth + 1"
        ), "The page overflows horizontally")
        dialog = self.page.get_by_role("dialog")
        if await dialog.count():
            box = await dialog.bounding_box()
            self.assertIsNotNone(box)
            size = self.page.viewport_size
            self.assertGreaterEqual(box["x"], -1)
            self.assertGreaterEqual(box["y"], -1)
            self.assertLessEqual(box["x"] + box["width"], size["width"] + 1)
            self.assertLessEqual(box["y"] + box["height"], size["height"] + 1)

    async def login(self, name=NAME):
        await self.page.get_by_role("button", name="تسجيل الدخول", exact=True).click()
        dialog = self.page.get_by_role("dialog")
        await dialog.get_by_label("الاسم الثلاثي").fill(name)
        await dialog.get_by_label("كلمة المرور").fill(PASSWORD)
        await dialog.get_by_role("button", name="تسجيل الدخول", exact=True).click()
        await expect(dialog).not_to_be_visible(timeout=15000)
        await expect(self.page.get_by_role("button", name="بياناتي", exact=True)).to_be_visible()

    async def assert_owned_orders(self):
        dialog = self.page.get_by_role("dialog")
        await expect(dialog.get_by_text(f"طلب رقم {OWN_ORDER}", exact=True)).to_be_visible(timeout=15000)
        await expect(dialog.get_by_text(f"طلب رقم {OTHER_ORDER}", exact=True)).to_have_count(0)
        await self.assert_fits()

    async def test_store_categories_and_instructions(self):
        await self.assert_fits()
        await self.page.get_by_role("button", name="أمثلة الاختبار", exact=True).click()
        await expect(self.page.get_by_role("heading", name=PRODUCT, exact=True)).to_be_visible()
        await self.page.get_by_role("button", name="التعليمات", exact=True).click()
        await expect(self.page.get_by_role("dialog")).to_be_visible()
        await self.assert_fits()

    async def test_signed_out_orders_requires_login(self):
        await self.page.get_by_role("button", name="طلباتي", exact=True).click()
        dialog = self.page.get_by_role("dialog")
        await expect(dialog.get_by_label("الاسم الثلاثي")).to_be_visible()
        await expect(dialog.get_by_text(f"طلب رقم {OWN_ORDER}", exact=True)).to_have_count(0)
        await self.assert_fits()

    async def test_invalid_name_is_rejected_without_auth_request(self):
        requests = []
        self.page.on("request", lambda req: requests.append(req.url) if "/auth/v1/token" in req.url else None)
        await self.page.get_by_role("button", name="تسجيل الدخول", exact=True).click()
        dialog = self.page.get_by_role("dialog")
        await dialog.get_by_label("الاسم الثلاثي").fill("عميل اختبار")
        await dialog.get_by_label("كلمة المرور").fill(PASSWORD)
        await dialog.get_by_role("button", name="تسجيل الدخول", exact=True).click()
        await expect(self.page.get_by_text("يجب أن يكون اسمك ثلاثي الكلمات فقط، مثل: محمد أحمد علي", exact=True)).to_be_visible()
        self.assertEqual(requests, [])
        await expect(dialog).to_be_visible()

    async def test_login_owned_orders_and_refresh(self):
        # Direction marks from phone keyboards must not change the login identity.
        await self.login("\u200f" + NAME)
        await self.page.get_by_role("button", name="طلباتي", exact=True).click()
        await self.assert_owned_orders()
        await self.page.reload(wait_until="domcontentloaded")
        await expect(self.page.get_by_role("status", name="أهلًا بك في ميم")).to_have_count(0, timeout=10000)
        await expect(self.page.get_by_role("button", name="بياناتي", exact=True)).to_be_visible(timeout=15000)
        await self.page.get_by_role("button", name="طلباتي", exact=True).click()
        await self.assert_owned_orders()

    async def test_orders_recovers_after_connection_failure(self):
        await self.login()
        # Simulate only this RPC failure; remove the interception before retrying
        # so the successful result must read back from the real database.
        pattern = "**/rest/v1/rpc/get_my_orders"
        async def fail_rpc(route):
            await route.fulfill(status=503, content_type="application/json", body='{"message":"Temporary test failure"}')
        await self.page.route(pattern, fail_rpc)
        await self.page.get_by_role("button", name="طلباتي", exact=True).click()
        dialog = self.page.get_by_role("dialog")
        await expect(dialog.get_by_role("button", name="إعادة المحاولة", exact=True)).to_be_visible(timeout=15000)
        await self.page.unroute(pattern, fail_rpc)
        await dialog.get_by_role("button", name="إعادة المحاولة", exact=True).click()
        await self.assert_owned_orders()


# Five independent flows for each screen/browser combination (30 checks).
MATRIX = [
    ("Android", "chromium", "Pixel 5", None),
    ("IPhone", "webkit", "iPhone 13", None),
    ("NarrowPhone", "chromium", None, {"width": 320, "height": 740}),
    ("Tablet", "webkit", "iPad (gen 7)", None),
    ("DesktopChrome", "chromium", None, {"width": 1280, "height": 1800}),
    ("DesktopFirefox", "firefox", None, {"width": 1280, "height": 1800}),
]
for label, engine, device, viewport in MATRIX:
    globals()[f"Test{label}"] = type(f"Test{label}", (StoreChecks, unittest.IsolatedAsyncioTestCase), {
        "engine": engine, "device": device, "viewport": viewport, "__module__": __name__,
    })