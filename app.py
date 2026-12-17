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


# 成功確率(%)の下限とアドバイス文。評価文と同じ閾値で、上から順に判定する
ADVICE_THRESHOLDS = [
    (95, "このままで問題ありません。むしろ余裕があるので、ドロー・サーチ枠を減らして他の役割のカードを足す余地があります。"),
    (85, "ほぼ完成形です。細かく詰めるなら、使用順位を見直して無駄なリソース消費がないかを確認しましょう。"),
    (70, "あと一歩です。サーチカードを1枚増やす、または初手の枚数やリソースに余裕を持たせると安定しやすくなります。"),
    (50, "まずはキーカードの採用枚数を見直しましょう。あわせて、リソース消費の軽いドローカードを足すと改善しやすいです。"),
    (30, "引き込む手段が不足している可能性があります。ドロー・サーチカードの枚数を増やし、優先順位も見直してみてください。"),
    (10, "構成の土台から見直しが必要です。キーカードの枚数、デッキ枚数、リソース枚数のバランスを再確認しましょう。"),
]
ADVICE_LOWEST = "このままでは達成が困難です。キーカードの枚数を増やすか、デッキ枚数を絞ることから始めてください。"


def build_advice(probability: float) -> str:
    """成功確率(%)に応じたアドバイス文を返す。"""
    for threshold, message in ADVICE_THRESHOLDS:
        if probability >= threshold:
            return message
    return ADVICE_LOWEST


def generate_advice(
    deck_count: int, hand_count: int, resource_count: int, records: dict, priority: list
) -> dict:
    """
    現在のデッキ構成からAIアドバイスを生成する。
    """
    try:
        simulation = simulate_probability(
            deck_count, hand_count, resource_count, records, priority
        )
    except ValueError as e:
        # 入力値の不整合(キーカード未登録・枚数超過など)はそのまま案内する
        return {"result": str(e)}
    return {"result": build_advice(simulation["probability"])}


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
