"""The pure parts of the recipe crawl and import (scripts.crawl_recipes, scripts.import_recipes)."""

import uuid
from types import SimpleNamespace

from scripts.crawl_recipes import bhx_row, dish_name, mealdb_row
from scripts.import_recipes import catalogue_of, same_row, serving_facts

ARTICLE = """<html><head><meta property="og:image" content="https://cdn/x.jpg"/></head><body>
<h1>Cách làm sườn xào chua ngọt ngon bất bại, vô cùng đơn giản</h1>
<span><b>Chuẩn bị</b><br/> 20 phút</span><span><b>Chế biến</b><br/> 1 giờ</span><span><b>Dành cho</b><br/> 4 người</span>
<div class="ce-element paragraph">Sườn xào chua ngọt là món ăn bắt cơm và được rất nhiều người ưa thích trong bữa cơm.</div>
<h3 class="ce-element"><span>1</span>Nguyên liệu làm sườn xào chua ngọt</h3>
<ul class="ce-element ingredients"><li><div>500g <a href="#">sườn non</a></div></li><li><div>1 củ hành tây</div></li><li><div>1 trái chanh</div></li></ul>
<div class="ce-element paragraph"><img src="a.jpg"/><span>Nguyên liệu</span></div>
<h3>2 Cách làm sườn xào chua ngọt</h3>
<div class="ce-element paragraph"><b><span class="steps">Bước 1:</span> Sơ chế</b></div>
<div class="ce-element paragraph">Rửa sườn với nước muối.</div>
<div class="ce-element paragraph">Mẹo hay: chọn sườn màu hồng.</div>
<h4>Bước 2 Xào sườn</h4>
<div class="ce-element paragraph">Xào sườn với nước sốt <b>15 phút</b>.</div>
<h3>3 Xem thêm cách làm khác</h3>
<ul class="ingredients"><li>1kg sườn</li></ul>
<div class="ce-element paragraph">Bước 1: Một biến thể khác không được lấy.</div>
</body></html>"""


def test_bhx_article_keeps_the_first_recipe_only() -> None:
    r = bhx_row("https://www.bachhoaxanh.com/kinh-nghiem-hay/cach-lam-suon-xao-chua-ngot-964475", ARTICLE)
    assert r is not None
    assert (r["source_id"], r["name"], r["servings"], r["prep_minutes"], r["cook_minutes"]) == ("964475", "Sườn xào chua ngọt", 4, 20, 60)
    assert [i["raw"] for i in r["ingredients"]] == ["500g sườn non", "1 củ hành tây", "1 trái chanh"]  # not the variant's
    assert r["steps"] == ["Sơ chế: Rửa sườn với nước muối.", "Xào sườn: Xào sườn với nước sốt 15 phút."]  # tips left out
    assert r["image_url"] == "https://cdn/x.jpg"
    assert bhx_row("https://x/y-1", "<h1>Khuyến mãi</h1><div class='paragraph'>Mua 1 tặng 1</div>") is None  # not a recipe


def test_dish_name_from_heading_or_title() -> None:
    assert dish_name("Nguyên liệu làm món bầu xào trứng", "") == "Bầu xào trứng"
    assert dish_name("Nguyên liệu cần chuẩn bị", "Hướng dẫn làm thịt heo kho nấm rơm đậm đà, ăn cùng cơm") == "Thịt heo kho nấm rơm"


def test_mealdb_row_pairs_ingredients_with_measures_and_splits_steps() -> None:
    meal = {"idMeal": "1", "strMeal": " Pho ", "strCategory": "Beef", "strArea": "Vietnamese", "strMealThumb": "t.jpg",
            "strInstructions": "STEP 1\r\nBoil the bones.\r\n2. Add noodles.\r\n", "strIngredient1": "Beef", "strMeasure1": "500g",
            "strIngredient2": " ", "strMeasure2": " "}  # fmt: skip
    r = mealdb_row(meal)
    assert r["name"] == "Pho" and r["ingredients"] == [{"raw": "Beef", "measure": "500g"}]
    assert r["steps"] == ["Boil the bones.", "Add noodles."]


def test_ingredients_tie_to_the_catalogue_by_vietnamese_name() -> None:
    beef, egg, chicken = uuid.uuid4(), uuid.uuid4(), uuid.uuid4()
    ids = {"Beef": beef, "Eggs": egg, "Chicken": chicken}
    assert catalogue_of("Thịt bò xay", ids) == beef
    assert catalogue_of("trứng gà", ids) == egg
    assert catalogue_of("gà ta", ids) == chicken
    assert catalogue_of("gạo nếp", ids) is None  # Rice is not in these ids
    assert catalogue_of("gàu bò", ids) is None  # "gà" only as a whole word


def test_usda_rows_must_name_the_same_food() -> None:
    assert same_row("Milk, whole", "Milk, whole, 3.25% milkfat, with added vitamin D")
    assert not same_row("Milk, whole", "Yogurt, plain, whole milk")
    assert same_row("Beans, green, raw", "Beans, snap, green, raw")


def _row(description: str, kcal: float | None) -> SimpleNamespace:
    return SimpleNamespace(description=description, nutrients={"energy_kcal": [kcal, "kcal"], "protein": [10.0, "g"]} if kcal else {"protein": [10.0, "g"]})


def test_serving_facts_only_when_the_figures_hold() -> None:
    pork, oil = _row("Pork, fresh, spareribs, raw", 277.0), _row("Oil, soybean", 884.0)
    facts = serving_facts([(500.0, pork), (30.0, oil), (20.0, None)], servings=4)  # 530 of 550 g known
    assert facts is not None and facts["per_serving"]["energy_kcal"] == [412.5, "kcal"]  # 125 g pork + 7.5 g oil
    assert (facts["matched_grams"], facts["total_grams"]) == (530.0, 550.0)
    assert serving_facts([(500.0, pork), (300.0, None)], servings=4) is None  # 62 % known: a sum would mislead
    assert serving_facts([(500.0, pork), (500.0, _row("Fish, tilapia, raw", None))], servings=4) is None  # no energy listed
    assert serving_facts([(400.0, pork), (1000.0, oil)], servings=4) is None  # deep-fried: the oil is not eaten
    assert serving_facts([(2600.0, pork)], servings=2) is None  # 1.3 kg a serving: the serving count is wrong
