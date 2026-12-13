"""Headless smoke test for index.html.

Usage:  python3 tests/smoke.py
Needs:  pip install playwright && python -m playwright install chromium
"""
import asyncio
import pathlib
import re
import sys

from playwright.async_api import async_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = (ROOT / "index.html").as_uri()


async def set_date(pg, Y, D, h, m, s):
    for k, v in zip("YDhms", (Y, D, h, m, s)):
        await pg.fill(f"#t{k}", str(v))
    await pg.press("#ts", "Tab")
    await pg.click("h1")
    await pg.wait_for_timeout(100)


async def read_date(pg):
    return [int(await pg.input_value(f"#t{k}")) for k in "YDhms"]


async def main():
    fails = []
    async with async_playwright() as p:
        try:
            b = await p.chromium.launch()
        except Exception:
            # cloud containers ship a pre-installed Chromium at this path
            b = await p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
        ctx = await b.new_context(viewport={"width": 1300, "height": 820}, locale="ko-KR")
        pg = await ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.route("**/fonts.googleapis.com/**", lambda r: r.abort())
        await pg.goto(PAGE)
        await pg.wait_for_timeout(500)

        if await pg.input_value("#sys") != "jnsq1":
            fails.append("default preset is not jnsq1")
        if await read_date(pg) != [1, 1, 3, 0, 0]:
            fails.append(f"UT0 should show Y1 D1 03:00:00, got {await read_date(pg)}")

        for d in [(1, 40, 2, 30, 0), (2, 1, 5, 30, 0), (3, 5, 1, 0, 0)]:
            await set_date(pg, *d)
            got = await read_date(pg)
            if got != list(d):
                fails.append(f"date round trip {d} -> {got}")

        txt = await pg.inner_text("#moonOut")
        mun = re.search(r"Mun[\s\S]*?거리\s*([\d,]+) km", txt)
        if not mun:
            fails.append("Mun distance not found")
        else:
            r = int(mun.group(1).replace(",", ""))
            if not 36200 <= r <= 36570:
                fails.append(f"Mun distance {r} km out of range")

        await pg.screenshot(path=str(ROOT / "tests" / "out.png"))

        # every planet-system preset loads, draws and lists its bodies
        for k in ["jnsq", "stock", "opmmpe", "rss", "jnsq1"]:
            await pg.select_option("#sys", k)
            await pg.wait_for_timeout(150)
            n = await pg.eval_on_selector("#fsel", "e => e.options.length")
            if n < 10:
                fails.append(f"{k}: only {n} bodies")
            await pg.click("#fbar button >> nth=0")  # whole star system
            await pg.wait_for_timeout(150)
            if k == "rss":
                if await pg.input_value("#cal") != "real":
                    fails.append("rss should default to the real-date calendar")
                await pg.click("#fbar button >> nth=1")
                await pg.wait_for_timeout(100)
                txt = await pg.inner_text("#moonOut")
                m = re.search(r"Moon[\s\S]*?거리\s*([\d,]+) km", txt)
                r = int(m.group(1).replace(",", "")) if m else 0
                if not 356000 <= r <= 407000:
                    fails.append(f"RSS Moon distance {r} km out of range")
                await pg.screenshot(path=str(ROOT / "tests" / "out_rss.png"))
            if k == "opmmpe":
                await pg.screenshot(path=str(ROOT / "tests" / "out_opmmpe.png"))

        # language switch
        await pg.click("#langBtn")
        await pg.click("button[data-lang=en]")
        await pg.wait_for_timeout(100)
        if await pg.inner_text("h1") != "KSP Orbit Viewer":
            fails.append("English title missing")
        if await pg.evaluate("document.documentElement.lang") != "en":
            fails.append("html lang not updated")
        txt = await pg.inner_text("#moonOut")
        if "Distance" not in txt:
            fails.append("English readouts missing")
        await pg.screenshot(path=str(ROOT / "tests" / "out_en.png"))
        await pg.click("#langBtn")
        await pg.click("button[data-lang=ko]")
        if errs:
            fails.append("page errors: " + "; ".join(errs))
        await b.close()

    if fails:
        print("FAIL\n- " + "\n- ".join(fails))
        sys.exit(1)
    print("OK")


asyncio.run(main())
