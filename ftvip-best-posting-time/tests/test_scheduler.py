import datetime, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from scheduler import next_slots, learn, DATA, TZ
def test_all_platforms_have_slots():
    assert len(DATA["platforms"]) == 10
    for p, d in DATA["platforms"].items(): assert d["slots"] and d["source"]
def test_next_slot_future_and_day_match():
    after = datetime.datetime(2027,1,2,14,25,tzinfo=TZ)  # Saturday
    s = next_slots("TikTok", after)[0]
    assert s["when_pkt"] > after.isoformat(timespec="minutes")
    assert s["day"] == "Saturday" and s["time_pkt"] == "19:30"
def test_no_friday_jumuah_slot():
    for d in DATA["platforms"].values():
        for wd, hm, _ in d["slots"]:
            assert not (wd == 4 and "12:30" <= hm <= "14:30")
def test_unknown_platform():
    try: next_slots("Nope"); assert False
    except ValueError: pass
def test_learn_picks_best():
    r = learn([{"platform":"TikTok","day":"Saturday","time_pkt":"19:30","views":100,"replies":2},
               {"platform":"TikTok","day":"Wednesday","time_pkt":"19:00","views":900,"replies":5}])
    assert r["best_slots"][0]["day"] == "Wednesday"
if __name__ == "__main__":
    for n,f in list(globals().items()):
        if n.startswith("test_"): f(); print("PASS", n)
