import asyncio
import os
import re
import aiohttp
import aiofiles
from playwright.async_api import async_playwright

# Configuration
GALLERY_URL = "https://xxxxx.alboompro.com/proof/pt-BR/s/pedido-x"
EMAIL = "email@example.com"
PASSWORD = "passwordtest"
OUTPUT_DIR = "downloads_async"

# Ensure output directory exists
if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)


async def get_cookies_and_ua_via_playwright(url, email, password):
    print("Launching browser for login.")
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        page = await context.new_page()

        print(f"Navigating to {url}.")
        await page.goto(url)
        await page.wait_for_load_state("networkidle")

        # Tenta detectar se precisa logar (campo de e-mail)
        email_input = await page.query_selector('input[type="email"]')
        if email_input:
            print("Login required. Filling credentials.")
            await page.fill('input[type="email"]', email)
            await page.fill('input[type="password"]', password)

            submit_btn = await page.query_selector('button[type="submit"]')
            if submit_btn:
                await submit_btn.click()
            else:
                await page.keyboard.press('Enter')

            print("Waiting for navigation after login.")
            await page.wait_for_load_state("networkidle")
            # Tenta algo da galeria, mas se não achar a gente segue mesmo assim
            try:
                await page.wait_for_timeout(3000)
            except Exception:
                pass

            await asyncio.sleep(2)  # buffer extra pra cookies
        else:
            print("Already logged in or no login form found.")

        cookies = await context.cookies()
        user_agent = await page.evaluate("navigator.userAgent")
        await browser.close()

        cookie_dict = {c["name"]: c["value"] for c in cookies}
        return cookie_dict, user_agent


def parse_gallery_html(content: str):
    """
    Lê o HTML da página (já carregada com login) e extrai:
    - collection_id
    - lista de photo_ids
    usando regex que entende os \" escapados do React/Next.
    """
    # Sempre salvar o último HTML pra debug
    with open("debug_scan_last.html", "w", encoding="utf-8") as f:
        f.write(content)

    # 1) Collection ID
    collection_id = None

    # Padrão 1: \"collectionId\":1111111
    m = re.search(r'\\"collectionId\\":\s*(\d+)', content)
    if not m:
        # Padrão 2: \"collection\":{\"id\":1111111
        m = re.search(r'\\"collection\\":\{\\"id\\":(\d+)', content)

    if m:
        collection_id = m.group(1)
        print(f"Collection ID: {collection_id}")
    else:
        print("Could not find Collection ID in page content.")
        with open("debug_failed_scan.html", "w", encoding="utf-8") as f:
            f.write(content)

    # 2) Photo IDs
    photos = []
    seen_ids = set()

    # Estratégia 1: lista \"value\":[1027076,...]
    value_match = re.search(r'\\"value\\":\[(\d+(?:,\d+)*)\]', content)
    if value_match:
        ids_str = value_match.group(1)
        for pid_str in ids_str.split(","):
            pid_str = pid_str.strip()
            if pid_str and pid_str not in seen_ids:
                seen_ids.add(pid_str)
                photos.append(pid_str)
        print(f"Found {len(photos)} photo IDs via 'value' list.")
    else:
        print("Could not find 'value' list, falling back to id/url regex.")
        # Estratégia 2: objetos da forma {\"id\":123,...,\"url\":\"slug\"}
        for m in re.finditer(
            r'\\"id\\":(\d+),\\"url\\":\\"([^"\\]+)\\"', content
        ):
            pid = m.group(1)
            if pid not in seen_ids:
                seen_ids.add(pid)
                photos.append(pid)
        print(f"Found {len(photos)} unique photos via id/url.")

        if not photos:
            with open("debug_no_photos.html", "w", encoding="utf-8") as f:
                f.write(content)

    return photos, collection_id


async def scan_gallery(session, base_url):
    print("Scanning gallery HTML for photos...")
    async with session.get(base_url) as response:
        content = await response.text()

    return parse_gallery_html(content)


async def download_image(session, base_url, collection_id, photo_id, index):
    filename = f"image_{index}.jpg"
    filepath = os.path.join(OUTPUT_DIR, filename)

    if os.path.exists(filepath):
        print(f"Skipping {filename} (exists)")
        return

    # https://xxxxx.alboompro.com/proof/api/public/download
    api_url = base_url.split("/s/")[0] + "/api/public/download"

    params = {
        "id": collection_id,
        "photo_id": photo_id,
        "filename": filename,
    }

    try:
        async with session.get(api_url, params=params) as response:
            if response.status == 200:
                async with aiofiles.open(filepath, "wb") as f:
                    await f.write(await response.read())
                print(f"Downloaded {filename}")
            else:
                print(f"Failed {filename}: {response.status}")
    except Exception as e:
        print(f"Error {filename}: {e}")


async def main():
    print(f"Target: {GALLERY_URL}")

    # 1. Login e cookies
    cookies, user_agent = await get_cookies_and_ua_via_playwright(
        GALLERY_URL, EMAIL, PASSWORD
    )

    if not cookies:
        print("Failed to get cookies. Exiting.")
        return

    headers = {
        "User-Agent": user_agent,
    }

    async with aiohttp.ClientSession(cookies=cookies, headers=headers) as session:
        # Dá pra testar tanto a URL base quanto /review
        review_url = GALLERY_URL.rstrip("/") + "/review"
        print(f"Navigating to review URL: {review_url}")
        # Primeiro pega o HTML da review para salvar
        async with session.get(review_url) as resp:
            review_html = await resp.text()
        with open("debug_review_page.html", "w", encoding="utf-8") as f:
            f.write(review_html)

        # Agora parseia o HTML da review (melhor fonte dos dados)
        photos, collection_id = parse_gallery_html(review_html)

        if not collection_id:
            print("Using fallback Collection ID: 1111111")
            collection_id = "1111111"

        if not photos:
            print(
                "No photos found. Check 'debug_review_page.html', "
                "'debug_scan_last.html' or 'debug_no_photos.html' to inspect the HTML."
            )
            return

        print(f"Starting download of {len(photos)} photos...")

        tasks = []
        for i, photo_id in enumerate(photos):
            tasks.append(
                download_image(session, GALLERY_URL, collection_id, photo_id, i + 1)
            )

        BATCH_SIZE = 10
        for i in range(0, len(tasks), BATCH_SIZE):
            batch = tasks[i : i + BATCH_SIZE]
            await asyncio.gather(*batch)

    print("All downloads complete.")


if __name__ == "__main__":
    asyncio.run(main())
