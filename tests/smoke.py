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
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 1300, "height": 820})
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
        if errs:
            fails.append("page errors: " + "; ".join(errs))
        await b.close()

    if fails:
        print("FAIL\n- " + "\n- ".join(fails))
        sys.exit(1)
    print("OK")


asyncio.run(main())
