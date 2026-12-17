from flask import Flask, jsonify, render_template, request

from calculate import simulate_probability

app = Flask(__name__)


# 成功確率(%)の下限と評価文。上から順に判定し、最初に条件を満たしたものを採用する
EVALUATION_THRESHOLDS = [
    (95, "成功確率は非常に高く、安定してキーカードに到達できる構築です。"),
    (85, "成功確率は高く、十分実用的な構築です。"),
    (70, "成功確率は良好です。さらに安定させたい場合は、ドロー・サーチ枠の見直しを検討してください。"),
    (50, "成功確率は標準的です。キーカードの枚数や、ドロー・サーチ枠の追加で改善の余地があります。"),
    (30, "成功確率はやや低めです。キーカードやドロー・サーチカードの増量、使用順位の見直しを検討してください。"),
    (10, "成功確率は低めです。デッキ構成や初手枚数・リソース枚数を大きく見直すことをおすすめします。"),
]
EVALUATION_LOWEST = "成功確率は非常に低く、現在の構成ではキーカードへの到達がほぼ見込めません。"


def build_evaluation(probability: float) -> str:
    """成功確率(%)に応じた評価文を返す。"""
    for threshold, message in EVALUATION_THRESHOLDS:
        if probability >= threshold:
            return message
    return EVALUATION_LOWEST


def calculate_probability(
    deck_count: int, hand_count: int, resource_count: int, records: dict, priority: list
) -> dict:
    """
    デッキ枚数・初手枚数・リソース枚数・登録カード情報から確率を計算する。
    """
    simulation = simulate_probability(
        deck_count, hand_count, resource_count, records, priority
    )
    evaluation = build_evaluation(simulation["probability"])
    return {
        **simulation,
        "evaluation": evaluation,
        "deckCount": deck_count,
        "handCount": hand_count,
        "resourceCount": resource_count,
        "records": records,
        "priority": priority,
    }


def generate_advice(
    deck_count: int, hand_count: int, resource_count: int, records: dict, priority: list
) -> dict:
    """
    現在のデッキ構成からAIアドバイスを生成する。
    """
    # TODO: AIアドバイス生成処理を実装する
    return {"result": "AI アドバイスの結果はここに表示される予定です。"}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/calculate", methods=["POST"])
def calculate():
    data = request.get_json(silent=True) or {}
    try:
        result = calculate_probability(
            deck_count=data.get("deckCount", 0),
            hand_count=data.get("handCount", 0),
            resource_count=data.get("resourceCount", 0),
            records=data.get("records", {}),
            priority=data.get("priority", []),
        )
    except ValueError as e:
        # 入力値の不整合(枚数超過など)はメッセージをフロントへ返す
        return jsonify({"error": str(e)}), 400
    return jsonify({"result": result})


@app.route("/api/advice", methods=["POST"])
def advice():
    data = request.get_json(silent=True) or {}
    result = generate_advice(
        deck_count=data.get("deckCount", 0),
        hand_count=data.get("handCount", 0),
        resource_count=data.get("resourceCount", 0),
        records=data.get("records", {}),
        priority=data.get("priority", []),
    )
    return jsonify({"result": result})


if __name__ == "__main__":
    app.run(debug=True)
