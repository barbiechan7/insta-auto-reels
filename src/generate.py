"""Claude APIで台本を生成。過去30日のテーマは避ける。"""
import json, os, random, sys, datetime
import anthropic

HIST = "history.json"
PAST = "data/past_posts_2026-10-17.csv"   # 過去投稿の タイトル/ビュー数(シリーズ,タイトル,ビュー数)

def past_summary():
    """過去実績から「当たり」と「外れ」のタイトルを渡す"""
    import csv
    rows = [(t, int(v)) for s, t, v in csv.reader(open(PAST, encoding="utf-8")) if s == "生まれた日"]
    rows.sort(key=lambda r: -r[1])
    return [t for t, _ in rows[:12]], [t for t, _ in rows[-8:]], {t for t, _ in rows}
THEMES = ["努力が実る人","運気が急上昇する人","愛される才能がある人","お金に愛される人","直感が冴えている人",
          "人生が豊かな人","周りに恵まれる人","突然チャンスが来る人","強運を持っている人","夢を叶える人"]

def main(out):
    """テーマ表リール(1テーマ+5位ランキングを5秒で見せる形式)を5本分まとめて生成し、
    動画側で5秒×5本=25秒に連結できるよう script["segments"] に入れる"""
    hist = json.load(open(HIST, encoding="utf-8")) if os.path.exists(HIST) else []
    recent = [h["theme"] for h in hist[-30:]]
    hit, miss, used = past_summary()
    days = random.sample(range(1, 32), 15)
    groups = ["・".join(map(str, sorted(days[i*3:i*3+3]))) for i in range(5)]
    prompt = f"""占い系ショート動画の台本をJSONのみで出力してください。1本の動画の中に、
テーマの異なるランキング表(テーマ表)を5つ連続で入れます(1つのテーマ表が5秒、5つで計25秒)。
- segments: 5件。各要素が1つのテーマ表で、次の形式:
  theme: 「〇〇な人」形式の10文字以内のタイトル。5つとも必ず異なるテーマにする。
    次は使用禁止: {recent} と過去に使った全タイトル {sorted(used)}。
    当たり(ビュー数が多い)タイトルの傾向: {hit}。共通点は「一生」「人生」「お金」「勝ち」など断定的で強い言葉。これに寄せつつ、新しい言い回しにする。
    外れの傾向(避ける): {miss}。復縁・才能・結ばれる系は弱い。
  ranks: 5件。各件 days は次の5グループを使う(5テーマとも同じグループを使い回してよいが、
    1位〜5位への割り当て順はテーマごとに変えてよい): {groups}
  lines は2要素、各16文字以内、前向きで具体的な文。1位ほど強い表現。
- caption: 140字以内。5つのテーマ全体を1つの投稿として紹介する内容。末尾に「※AI生成コンテンツ・娯楽としてお楽しみください」
- hashtags: 8個、配列、#付き
形式: {{"segments":[{{"theme":"","ranks":[{{"days":"","lines":["",""]}}]}}],"caption":"","hashtags":[]}}"""
    client = anthropic.Anthropic()
    last_err = None
    for attempt in range(3):
        msg = client.messages.create(
            model="claude-sonnet-5-5", max_tokens=4000, messages=[{"role": "user", "content": prompt}])
        txt = next(b.text for b in msg.content if b.type == "text")
        try:
            s = json.loads(txt[txt.index("{"):txt.rindex("}")+1])
            segs = s["segments"]
            assert len(segs) == 5
            assert len({seg["theme"] for seg in segs}) == 5
            assert all(len(seg["ranks"]) == 5 and all(len(r["lines"]) == 2 for r in seg["ranks"]) for seg in segs)
        except Exception as e:
            last_err = e
            continue
        s["theme"] = segs[0]["theme"]   # サムネイルやFB投稿タイトルに使う代表テーマ
        json.dump(s, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        return
    raise last_err

if __name__ == "__main__":
    main(sys.argv[1])
