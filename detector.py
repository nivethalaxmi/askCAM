import cv2, os, math, sqlite3
from ultralytics import YOLO

MODEL = "yolov8n.pt"     # later: "models/best.pt" (your custom model)
VIDEO = 0
STAY_SEC = 10            # stayed long rule
BAG_SEC = 30             # bag left alone rule (use 5 to test fast)
BAGS = [24, 26, 28]      # backpack, handbag, suitcase

os.makedirs("screenshots", exist_ok=True)
db = sqlite3.connect("events.db")
db.execute("DROP TABLE IF EXISTS events")
db.execute("CREATE TABLE events(id INTEGER PRIMARY KEY, time TEXT, type TEXT, obj TEXT, image TEXT)")


def log(t, etype, obj, img, n):
    clock = f"{int(t)//60:02d}:{int(t)%60:02d}"
    path = f"screenshots/{n}_{etype}_{obj.replace(' ', '')}.jpg"
    cv2.imwrite(path, img)
    db.execute("INSERT INTO events(time,type,obj,image) VALUES (?,?,?,?)",
               (clock, etype, obj, path))
    db.commit()
    print(clock, etype, obj)


model = YOLO(MODEL)
cap = cv2.VideoCapture(VIDEO)
fps = cap.get(cv2.CAP_PROP_FPS) or 25
people = {}        # person id -> state
bag_alone = {}     # bag id -> time it became alone
bag_done = set()
zone = None
n = 0

while True:
    ok, frame = cap.read()
    if not ok:
        break
    n += 1
    t = n / fps
    h, w = frame.shape[:2]
    if zone is None:   # yellow zone box
        zone = (0, 0, w, h)

    r = model.track(frame, persist=True, classes=[0] + BAGS, verbose=False)[0]
    img = r.plot()
    cv2.rectangle(img, zone[:2], zone[2:], (0, 255, 255), 2)

    persons, bags = {}, {}
    if r.boxes.id is not None:
        for box, i, c in zip(r.boxes.xyxy, r.boxes.id, r.boxes.cls):
            x1, y1, x2, y2 = box.tolist()
            if int(c) == 0:
                persons[int(i)] = ((x1 + x2) / 2, y2)
            else:
                bags[int(i)] = ((x1 + x2) / 2, (y1 + y2) / 2)

    # Person rules: entered, stayed long, left
    for pid, (x, y) in persons.items():
        s = people.setdefault(pid, {"in": False, "t_in": 0, "long": False})
        inside = zone[0] <= x <= zone[2] and zone[1] <= y <= zone[3]
        if inside and not s["in"]:
            s["t_in"], s["long"] = t, False
            log(t, "entered", f"Person {pid}", img, n)
        if inside and not s["long"] and t - s["t_in"] >= STAY_SEC:
            s["long"] = True
            log(t, "stayed_long", f"Person {pid}", img, n)
        if not inside and s["in"]:
            log(t, "left", f"Person {pid}", img, n)
        s["in"] = inside

    # Bag rule: bag left alone
    for bid, bp in bags.items():
        near = any(math.dist(bp, p) < 150 for p in persons.values())
        if near:
            bag_alone.pop(bid, None)
        else:
            start = bag_alone.setdefault(bid, t)
            if t - start >= BAG_SEC and bid not in bag_done:
                bag_done.add(bid)
                log(t, "bag_left_alone", f"Bag {bid}", img, n)

    cv2.imshow("AskCam", img)
    if cv2.waitKey(1) == 27:   # Esc to stop
        break

cap.release()
cv2.destroyAllWindows()
print("Done. Events saved in events.db")
