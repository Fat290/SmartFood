"""The assistant guardrail and the FoodData Central parser, without an LLM or a database."""

from app.modules.advisory.domain.assistant import Cited, check_reply, plain_history
from app.modules.advisory.infrastructure.fooddata import nutrients_of, parse

FK = Cited("foodkeeper", "foodkeeper:248", "Apples", "Refrigerator: 4-6 Weeks.")
FDC = Cited("nutrition", "fdc:171688", "Apples, raw, with skin", "Per 100 g: energy 52 kcal")
HOME = Cited("kitchen", "kitchen", "Your kitchen", "Apple (Fridge): fresh, 5 days to its best-before date")


def test_figures_need_a_source_of_the_right_kind() -> None:
    reply = check_reply(
        "Táo giữ trong tủ lạnh 4-6 tuần [1]. Táo có 52 kcal mỗi 100 g [2]. Ăn táo tốt cho tim mạch.", [FK, FDC]
    )
    assert reply.removed == 0 and reply.sources == [FK, FDC]
    # A storage time cited to a nutrition row, a calorie count with no source: both go; general advice stays
    reply = check_reply("Táo giữ được 3 tuần [2]. Một quả táo có 95 kcal. Ăn táo tốt cho tim mạch.", [FK, FDC])
    assert reply.text == "Ăn táo tốt cho tim mạch." and reply.removed == 2 and reply.sources == []
    # The kitchen's best-before days count as a source for a duration
    assert check_reply("Táo của bạn còn 5 ngày đến hạn [1].", [HOME]).removed == 0
    # "100 g" is the reference serving, not an amount (seen live 2026-11-21: this sentence was dropped)
    assert check_reply("Trong 100 g ức gà, lượng đạm tuỳ phần thịt.", [FDC]).removed == 0


def test_list_items_use_the_citation_of_their_lead_line() -> None:
    text = "Theo USDA [1], 100 g táo có:\n- Năng lượng: 52 kcal\n- Chất xơ: 2,4 g\n\nTáo giữ 3 tuần.\n- Đạm: 0,3 g"
    reply = check_reply(text, [FDC])
    # The first list is led by a nutrition source; the uncited sentence and the list after it are not
    assert reply.text == "Theo USDA [1], 100 g táo có:\n- Năng lượng: 52 kcal\n- Chất xơ: 2,4 g" and reply.removed == 2


def test_citations_are_renumbered_and_unknown_ones_dropped() -> None:
    reply = check_reply("Bạn có táo [3].\nTáo có 52 kcal [2]. Xem thêm [9].", [FK, FDC, HOME])
    assert reply.text == "Bạn có táo [2].\nTáo có 52 kcal [1]. Xem thêm." and reply.sources == [FDC, HOME]
    assert plain_history("Táo có 52 kcal [1].") == "Táo có 52 kcal."


def test_fooddata_parser_keeps_known_nutrients_per_100_g() -> None:
    food = {
        "fdcId": 171688,
        "description": "Apples, raw, with skin ",
        "foodCategory": {"description": "Fruits and Fruit Juices"},
        "foodNutrients": [
            {"nutrient": {"number": "958", "unitName": "kcal"}, "amount": 58.4},
            {"nutrient": {"number": "208", "unitName": "kcal"}, "amount": 52},
            {"nutrient": {"number": "208", "unitName": "kJ"}, "amount": 218},
            {"nutrient": {"number": "203", "unitName": "g"}, "amount": 0.26},
            {"nutrient": {"number": "334", "unitName": "�g"}, "amount": 11},  # not one we keep
            {"nutrient": {"number": "418", "unitName": "�g"}, "amount": 0},
        ],
    }
    assert nutrients_of(food) == {"energy_kcal": [52.0, "kcal"], "protein": [0.26, "g"], "vitamin_b12": [0.0, "µg"]}
    rows = list(parse({"SRLegacyFoods": [food, {"fdcId": 1, "description": "Empty", "foodNutrients": []}]}, "SRLegacyFoods"))
    assert rows == [{
        "fdc_id": 171688, "description": "Apples, raw, with skin", "data_type": "sr_legacy_food",
        "category": "Fruits and Fruit Juices", "nutrients": nutrients_of(food),
    }]  # fmt: skip
