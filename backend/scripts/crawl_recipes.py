"""Collect raw recipes into backend/data/recipes/ (user decision 2026-12-19): TheMealDB (free test key, education use)
and Bách hoá Xanh "Vào bếp" articles (robots.txt allows them; each recipe keeps its source link). Nothing touches the DB.

    uv run python -m scripts.crawl_recipes mealdb
    uv run python -m scripts.crawl_recipes bhx --limit 300
"""

import argparse
import json
import re
import string
import time
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

OUT = Path(__file__).resolve().parent.parent / "data" / "recipes"
UA = {"User-Agent": "Mozilla/5.0 (compatible; sfg-thesis-research/0.1)"}
DELAY = 2.0  # seconds between requests to one site
BHX_SITEMAP = "https://www.bachhoaxanh.com/sitemapnew/sitemap-news/details-{cat}-{page}"
BHX_CATS = (2086, 2085)  # "Công thức nấu ăn", "Món ngon mỗi ngày"
RECIPE_SLUG = re.compile(
    r"/kinh-nghiem-hay/(cach-|huong-dan-(lam|nau)|cong-thuc-|lam-mon|nau-mon)"
)
VOID = {
    "img",
    "br",
    "meta",
    "link",
    "input",
    "source",
    "hr",
    "wbr",
    "area",
    "col",
    "embed",
    "path",
}


def get(url: str) -> str:
    with urllib.request.urlopen(
        urllib.request.Request(url, headers=UA), timeout=60
    ) as r:
        return str(r.read().decode("utf-8", "replace"))


def save(name: str, rows: list[dict[str, Any]]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(
        json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8"
    )


# --- TheMealDB -------------------------------------------------------------------------------------------------------


def mealdb_row(m: dict[str, Any]) -> dict[str, Any]:
    ingredients = []
    for i in range(1, 21):
        name = (m.get(f"strIngredient{i}") or "").strip()
        if name:
            ingredients.append(
                {"raw": name, "measure": (m.get(f"strMeasure{i}") or "").strip()}
            )
    text = (m.get("strInstructions") or "").replace("\r", "")
    steps = [
        re.sub(r"^(step\s*\d+[:.)]?|\d+[.)])\s*", "", s.strip(), flags=re.IGNORECASE)
        for s in text.split("\n")
    ]
    return {
        "source": "themealdb",
        "source_id": m["idMeal"],
        "source_url": f"https://www.themealdb.com/meal/{m['idMeal']}",
        "name": m["strMeal"].strip(),
        "category": m.get("strCategory"),
        "area": m.get("strArea"),
        "image_url": m.get("strMealThumb"),
        "servings": None,
        "prep_minutes": None,
        "cook_minutes": None,
        "ingredients": ingredients,
        "steps": [s for s in steps if len(s) > 3],
    }


def crawl_mealdb() -> None:
    rows: dict[str, dict[str, Any]] = {}
    for c in string.ascii_lowercase:
        data = json.loads(
            get(f"https://www.themealdb.com/api/json/v1/1/search.php?f={c}")
        )
        for m in data.get("meals") or []:
            rows[m["idMeal"]] = mealdb_row(m)
        time.sleep(0.5)
    save("mealdb.json", sorted(rows.values(), key=lambda r: int(r["source_id"])))
    print(f"themealdb: {len(rows)} meals")


# --- Bách hoá Xanh ---------------------------------------------------------------------------------------------------


class Blocks(HTMLParser):
    """The article as a flat list of (kind, text, has_img): h1, h3, h4, ingredient li and paragraph divs."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.blocks: list[tuple[str, str, bool]] = []
        self.stack: list[str] = []
        self.cap: tuple[str, int] | None = None  # (kind, stack depth of its root)
        self.text: list[str] = []
        self.img = False
        self.in_ingredients = 0  # stack depth of ul.ingredients, 0 = outside
        self.lists = 0  # ingredient lists seen: an article may add variants, only the first recipe is kept

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        cls = dict(attrs).get("class") or ""
        if tag == "img" and self.cap:
            self.img = True
        if tag in VOID:
            return
        self.stack.append(tag)
        depth = len(self.stack)
        if self.cap:
            return
        if tag == "ul" and "ingredients" in cls.split():
            self.in_ingredients = depth
            self.lists += 1
        kind = None
        if tag in ("h1", "h3", "h4"):
            kind = tag
        elif (
            tag == "li"
            and self.lists == 1
            and self.in_ingredients
            and depth == self.in_ingredients + 1
        ):
            kind = "ing"
        elif tag == "div" and "paragraph" in cls.split():
            kind = "p"
        if kind:
            self.cap, self.text, self.img = (kind, depth), [], False

    def handle_endtag(self, tag: str) -> None:
        if tag in VOID or tag not in self.stack:
            return
        while self.stack:  # pop to the matching tag; React output is well formed, this only guards stray tags
            depth = len(self.stack)
            top = self.stack.pop()
            if self.cap and self.cap[1] == depth:
                self.blocks.append(
                    (
                        self.cap[0],
                        re.sub(r"\s+", " ", "".join(self.text)).strip(),
                        self.img,
                    )
                )
                self.cap = None
            if depth == self.in_ingredients:
                self.in_ingredients = 0
            if top == tag:
                break

    def handle_data(self, data: str) -> None:
        if self.cap:
            self.text.append(data)


SKIP_P = re.compile(
    r"^(Mẹo hay|Tham khảo|Xem thêm|Có thể bạn|Mua |Chọn mua|Lưu ý:? *Bạn có thể mua)",
    re.IGNORECASE,
)


def minutes(label: str, html: str) -> int | None:
    m = re.search(rf"<b>{label}</b><br/?>\s*(\d+)\s*(phút|giờ)", html)
    return None if not m else int(m.group(1)) * (60 if m.group(2) == "giờ" else 1)


STEP = re.compile(r"^Bước\s*\d+\s*[:.\-–]?\s*")


def steps_of(b: list[tuple[str, str, bool]]) -> list[str]:
    """The first recipe's steps: blocks headed "Bước N" (an h3, h4 or bold paragraph) with the paragraphs under them;
    without such heads, each paragraph under the first "Cách làm / Cách nấu" heading. Stops at the next section."""
    heads = any(STEP.match(t) for k, t, _ in b if k in ("h3", "h4", "p"))
    steps: list[list[str]] = []
    on = False
    for k, t, img in b:
        if heads and k in ("h3", "h4", "p") and STEP.match(t):
            steps.append([STEP.sub("", t)])
            on = True
        elif (
            not heads
            and k == "h3"
            and re.match(r"^\d*\s*Cách (làm|nấu|chế biến)", t)
            and not steps
        ):
            on = True
        elif on and k in ("h3", "h4"):
            break
        elif on and k == "p" and not img and t and not SKIP_P.match(t):
            if heads:
                steps[-1].append(t)
            else:
                steps.append([t])
    out = []
    for (
        title,
        *body,
    ) in steps:  # "Sơ chế: Rửa sạch..."; a head with no body is kept only when it says enough alone
        text = f"{title}: {' '.join(body)}" if body else title
        if body or len(title) > 40:
            out.append(text)
    return out


def dish_name(heading: str, title: str) -> str:
    """ "1 Nguyên liệu làm món bầu xào trứng" -> "bầu xào trứng"; a heading that names no dish ("Nguyên liệu cần
    chuẩn bị") falls back to the title cut at its first comma: "Cách làm sườn xào chua ngọt ngon, ..." -> its dish."""
    name = re.sub(
        r"^\d*\s*Nguyên liệu( (làm|nấu|cho|để làm|để nấu))?( món)?\s*", "", heading
    ).strip()
    if not name or name.startswith(("cần", "chuẩn bị")):
        name = re.sub(
            r"^(Cách|Hướng dẫn|Công thức|Mách bạn cách|Bí quyết)( làm| nấu| chế biến| pha)?( món)?\s+",
            "",
            title,
        )
        name = re.split(
            r"[,:–\-]| ngon| đơn giản| tại nhà| siêu| cực| thơm| đậm đà", name
        )[0].strip()
    return name[:1].upper() + name[1:]


def bhx_row(url: str, html: str) -> dict[str, Any] | None:
    p = Blocks()
    p.feed(html)
    b = p.blocks
    ingredients = [t for k, t, _ in b if k == "ing" and t]
    title = next((t for k, t, _ in b if k == "h1"), "")
    name = dish_name(
        next((t for k, t, _ in b if k == "h3" and "Nguyên liệu" in t), ""), title
    )
    steps = steps_of(b)
    if len(ingredients) < 3 or len(steps) < 2:
        return None
    intro = next((t for k, t, img in b if k == "p" and not img and len(t) > 60), None)
    image = re.search(r'<meta property="og:image" content="([^"]+)"', html)
    serv = re.search(r"<b>Dành cho</b><br/?>\s*(\d+)\s*người", html)
    return {
        "source": "bachhoaxanh",
        "source_id": url.rsplit("-", 1)[-1],
        "source_url": url,
        "name": name,
        "title": title,
        "description": intro,
        "image_url": image.group(1) if image else None,
        "servings": int(serv.group(1)) if serv else None,
        "prep_minutes": minutes("Chuẩn bị", html),
        "cook_minutes": minutes("Chế biến", html),
        "ingredients": [{"raw": t} for t in ingredients],
        "steps": steps,
    }


def crawl_bhx(limit: int) -> None:
    path = OUT / "bhx.json"
    rows: list[dict[str, Any]] = (
        json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    )
    seen = {r["source_url"] for r in rows}
    names = {r["name"].lower() for r in rows}
    skipped = 0
    for page in range(1, 91):
        for cat in BHX_CATS:
            if len(rows) >= limit:
                break
            urls = re.findall(
                r"<loc>([^<]+)</loc>", get(BHX_SITEMAP.format(cat=cat, page=page))
            )
            time.sleep(DELAY)
            for url in urls:
                if len(rows) >= limit or url in seen or not RECIPE_SLUG.search(url):
                    continue
                seen.add(url)
                try:
                    row = bhx_row(url, get(url))
                except OSError as e:
                    print("  error", url, e)
                    row = None
                time.sleep(DELAY)
                if not row or row["name"].lower() in names:
                    skipped += 1
                    continue
                names.add(row["name"].lower())
                rows.append(row)
                if len(rows) % 10 == 0:
                    save("bhx.json", rows)
                    print(
                        f"bhx: {len(rows)} recipes ({skipped} pages skipped)",
                        flush=True,
                    )
    save("bhx.json", rows)
    print(f"bhx: {len(rows)} recipes, {skipped} pages skipped")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("source", choices=["mealdb", "bhx"])
    ap.add_argument("--limit", type=int, default=300)
    a = ap.parse_args()
    crawl_mealdb() if a.source == "mealdb" else crawl_bhx(a.limit)
