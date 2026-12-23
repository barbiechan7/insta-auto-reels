"""今回の投稿の台本を用意する(1日1本・夜)。
queue/日付-eve.json があればそれを使い、なければClaude APIで生成。
投稿時刻(表示用)は、枠の中から1分単位でランダムに決める(日付と枠から決まるので、同じ回で再実行しても同じ時刻)。
自動実行は1日1回・18:30 JST頃のcronで動く(due_slotは「今日まだ投稿していないか」だけを見る。
GitHubのcronは数十分〜数時間遅れることがあるが、密な分刻みcronと違って1日1回のcronは
日付を跨ぐほどは遅れないという前提。17時より前に発火した場合のみ、時間帯の前なのでスキップする)。"""
import datetime, json, os, random, shutil, sys
from zoneinfo import ZoneInfo
import generate

HOURS = {"eve": 18}   # 1日1本。夜の18:00〜19:59のあいだの、1分単位のランダムな時刻に投稿する(以前は昼+夜の2本)

def due_slot(now, today, hist):
    """1日1回のcronで呼ばれる。今日まだ1本も投稿していなくて、夜の時間帯に入っていれば、その枠を返す。"""
    if any(h.get("date") == today.isoformat() for h in hist): return None   # 1日1本: 今日すでに投稿済み
    return "eve" if now.hour >= 17 else None   # 17時より前の発火は時間帯の前なのでスキップ

def current_slot(now, today=None, hist=None):
    if os.environ.get("SLOT") in HOURS: return os.environ["SLOT"]            # 手動実行で枠を指定
    if os.environ.get("EVENT_NAME") == "schedule" or os.environ.get("POLL") == "true": return due_slot(now, today, hist or [])
    return "eve"

def random_time(date, slot):
    total = random.Random(f"{date.isoformat()}-{slot}").randrange(0, 120)   # 18:00〜19:59
    return f"{HOURS[slot] + total // 60}:{total % 60:02d}"

def set_output(key, value):
    path = os.environ.get("GITHUB_OUTPUT")
    if path:
        open(path, "a").write(f"{key}={value}\n")

def main(out):
    now = datetime.datetime.now(ZoneInfo("Asia/Tokyo"))
    today = now.date()
    hist = json.load(open(generate.HIST, encoding="utf-8")) if os.path.exists(generate.HIST) else []
    slot = current_slot(now, today, hist)
    if slot is None:
        print("skip: いま投稿する枠はありません"); set_output("skip", "true"); return
    # 二重投稿の防止: 今日すでに投稿済みなら何もしない(手動実行で枠を指定したときは、同じ枠だけを防ぐ)
    if any(h.get("date") == today.isoformat() and (h.get("slot") == slot or os.environ.get("EVENT_NAME") == "schedule" or os.environ.get("POLL") == "true") for h in hist):
        print("skip: already posted", today, slot); set_output("skip", "true"); return
    q = f"queue/{today.isoformat()}-{slot}.json"
    if os.path.exists(q):
        shutil.copy(q, out)
    else:
        generate.main(out)
    s = json.load(open(out, encoding="utf-8"))
    s["post_time"] = random_time(today, slot)
    s["slot"] = slot
    json.dump(s, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # 投稿の記録(history.json)は、投稿が成功したあとにワークフローで書く(失敗した枠を再試行できるようにする)
    print("slot:", slot, "post_time:", s["post_time"])

if __name__ == "__main__":
    main(sys.argv[1])
