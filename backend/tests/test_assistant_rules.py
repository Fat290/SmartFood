"""The assistant guardrail and the FoodData Central parser, without an LLM or a database."""

from app.modules.advisory.domain.assistant import (
    Cited,
    check_reply,
    is_thinking,
    plain_history,
    visible_so_far,
    without_shopping_question,
)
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
    assert reply.text.startswith("Ăn táo tốt cho tim mạch.\n\nUSDA chưa có số liệu") and reply.removed == 2 and reply.sources == []
    # The kitchen's best-before days count as a source for a duration
    assert check_reply("Táo của bạn còn 5 ngày đến hạn [1].", [HOME]).removed == 0
    # "100 g" is the reference serving, not an amount (seen live 2026-11-21: this sentence was dropped)
    assert check_reply("Trong 100 g ức gà, lượng đạm tuỳ phần thịt.", [FDC]).removed == 0


def test_figures_written_as_words_need_a_source_too() -> None:
    for text in ("Thịt bò giữ được hai tuần trong tủ lạnh.", "Để vài ngày vẫn ổn.", "It keeps a few days.", "Freeze it for a couple of months."):
        assert check_reply(text, []).removed == 1, text
    assert check_reply("Thịt bò giữ được hai tuần [1].", [FK]).removed == 0
    # A frequency or a question back is not a storage time
    for text in ("Ăn 2 bữa một ngày.", "Eat fruit once a day.", "Bạn mua mấy ngày rồi?", "Rửa rau năm lần."):
        assert check_reply(text, []).removed == 0, text


def test_the_stream_only_shows_checked_sentences_and_only_grows() -> None:
    text = "Táo giữ trong tủ lạnh 4-6 tuần [1]. Một quả táo có 95 kcal. Ăn táo tốt.\n\nTheo USDA [2], 100 g táo có:\n- Năng lượng: 52 kcal\n- Đạm: 0,3 g\nXong"
    shown = ""
    for end in range(len(text) + 1):
        now = visible_so_far(text[:end], [FK, FDC])
        assert now.startswith(shown), (shown, now)
        assert "95 kcal" not in now
        shown = now
    # The unfinished last line ("Xong") waits for check_reply; everything else is shown as checked
    assert shown == "Táo giữ trong tủ lạnh 4-6 tuần [1]. Ăn táo tốt.\n\nTheo USDA [2], 100 g táo có:\n- Năng lượng: 52 kcal\n- Đạm: 0,3 g"
    assert visible_so_far("Một quả táo có 95 kc", [FK]) == ""  # no half sentence, even one that has not shown its unit


def test_list_items_use_the_citation_of_their_lead_line() -> None:
    text = "Theo USDA [1], 100 g táo có:\n- Năng lượng: 52 kcal\n- Chất xơ: 2,4 g\n\nTáo giữ 3 tuần.\n- Đạm: 0,3 g"
    reply = check_reply(text, [FDC])
    # The first list is led by a nutrition source; the uncited sentence and the list after it are not
    assert reply.text == "Theo USDA [1], 100 g táo có:\n- Năng lượng: 52 kcal\n- Chất xơ: 2,4 g" and reply.removed == 2


def test_citations_are_renumbered_and_unknown_ones_dropped() -> None:
    reply = check_reply("Bạn có táo [3].\nTáo có 52 kcal [2]. Xem thêm [9].", [FK, FDC, HOME])
    assert reply.text == "Bạn có táo [2].\nTáo có 52 kcal [1]. Xem thêm." and reply.sources == [FDC, HOME]
    assert plain_history("Táo có 52 kcal [1].") == "Táo có 52 kcal."


def test_several_sources_in_one_bracket_count_and_are_renumbered() -> None:
    # Seen live 2026-12-20: "112 kcal đến 120 kcal [26, 28]" was dropped and "[25, 26]" reached the screen
    text = "Táo có 52 kcal [2, 3]. Táo giữ 4-6 tuần [1; 3]."
    reply = check_reply(text, [FK, FDC, HOME])
    assert reply.removed == 0 and reply.text == "Táo có 52 kcal [2][3]. Táo giữ 4-6 tuần [1][3]." and reply.sources == [FK, FDC, HOME]
    assert visible_so_far(text + "\n", [FK, FDC, HOME]) =="Táo có 52 kcal [2][3]. Táo giữ 4-6 tuần [1][3]."


def test_a_dropped_storage_time_gets_the_storage_note() -> None:
    # Seen live 2026-12-20: a storage question was told to use the Meals tab
    assert "FoodKeeper chưa có thời hạn" in check_reply("Thịt gà để ngăn mát được 1-2 ngày.", []).text
    assert check_reply("Chicken keeps 1-2 days.", []).text.startswith("USDA FoodKeeper has no cited storage time")
    assert "USDA chưa có số liệu" in check_reply("Ức gà có 120 kcal.", []).text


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


def test_a_list_that_lost_every_figure_loses_its_intro_and_says_why() -> None:
    """Phở bò (2026-12-01): FoodData Central has no dish, the model listed figures from memory, every line was dropped
    and "Here is the nutrition per 100 g:" hung alone. Now the intro goes too and the app says there is no figure."""
    text = "Phở bò rất phổ biến. Dưới đây là dinh dưỡng ước tính cho 100g phở bò:\n- Năng lượng: 110 kcal\n- Đạm: 7 g\nNên ăn kèm rau."
    reply = check_reply(text, [])
    assert "Dưới đây" not in reply.text and "kcal" not in reply.text
    assert reply.text.startswith("Phở bò rất phổ biến.") and "Nên ăn kèm rau." in reply.text
    assert reply.text.endswith("để app tính theo gram.") and reply.removed == 3
    english = check_reply("Here it is:\n- Energy: 110 kcal", [])
    assert english.text.startswith("USDA has no cited figures")


def test_the_models_reasoning_is_told_from_an_answer() -> None:
    leak = "User asks what can be cooked with ingredients in the kitchen (thịt gà).\nLooking at the menu for today"
    assert is_thinking(leak, "Hôm nay nấu gì?")
    assert is_thinking("Let's see what we can suggest here", "what can I cook?")
    assert is_thinking("The dish fits the time they gave and the tools they have", "Hôm nay nấu gì?")
    assert not is_thinking("Hôm nay thực đơn có canh chua cá lóc, nấu trong 30 phút.", "Hôm nay nấu gì?")
    # English is fine when asked in English, or asked for
    assert not is_thinking("Chicken keeps one to two days in the fridge, see the source.", "How long does chicken keep?")
    assert not is_thinking("Chicken keeps one to two days in the fridge, see the source.", "Trả lời bằng tiếng Anh: thịt gà để bao lâu?")


def test_what_real_gemini_wrote_on_2026_12_30_is_cleaned() -> None:
    """Replies seen from real Gemini: the tools' "Source [1]" copied, a step left as a bare "1." once its sentence
    with an uncited figure went, and a shopping question without "mua sắm"."""
    reply = check_reply("Táo giòn Source [1].\n\nCách làm:\n1. Ngâm hành 2 ngày.\n2. Đun sôi giấm.\n3. Đậy nắp.", [FK])
    assert reply.text.startswith("Táo giòn [1].\n\nCách làm:\n1. Đun sôi giấm.\n2. Đậy nắp.\n\n") and reply.removed == 1
    assert visible_so_far("Món ngon Source [1].\n\nCách làm:\n1. Ngâm hành 2 ngày.\n", [FK]) == "Món ngon [1].\n\nCách làm:"
    assert without_shopping_question("Có sẵn hành.\n\nBạn có muốn thêm nguyên liệu nào khác vào danh sách không?") == "Có sẵn hành."
    assert without_shopping_question("Want me to add them to your list?") == ""
