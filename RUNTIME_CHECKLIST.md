# Phase II Runtime Checklist

Use this checklist to verify all Phase II features are working correctly.

---

## Pre-Flight Check

### ✅ Environment Setup
- [ ] Virtual environment activated: `myenv\Scripts\activate`
- [ ] Dependencies installed: `pip list | grep -E "opencv|mediapipe|deepface|numpy"`
- [ ] Camera connected and not in use by other apps
- [ ] Good lighting in room
- [ ] Stand 1-2 meters from camera

### ✅ File Integrity
- [ ] Run integration test: `python test_integration.py`
- [ ] Expected output: `✓ ALL TESTS PASSED`
- [ ] Check logs directory exists: `logs/`
- [ ] Check asset directory exists: `Car phaseII/`

---

## Launch Verification

### ✅ Application Starts
```bash
python main_launcher.py
```

**Expected:**
- [ ] Window opens: "AI Automotive Interaction System"
- [ ] No crash or error messages
- [ ] Camera feed visible
- [ ] Window size: 640×480

### ✅ HUD Elements Visible
- [ ] **Top bar** (black strip at top):
  - [ ] `FPS: __` (left side, green or yellow)
  - [ ] `MODE: IDLE` or `MODE: ACTIVE` (center)
  - [ ] `SOCKET: OFF` (right side, red)

- [ ] **Bottom bar** (black strip at bottom):
  - [ ] `GESTURE: NONE (0%)` (left side)
  - [ ] `CONTEXT: Unknown | unknown` (center)
  - [ ] `MENU: CLOSED` (right side)

- [ ] **Car thumbnail** (top-left corner):
  - [ ] 160×120 pixel image visible
  - [ ] Label below: `FRONT [1/4]`
  - [ ] Semi-transparent dark background

- [ ] **Debug panel** (top-right corner, if DEBUG_MODE=True):
  - [ ] `-- DEBUG --` header
  - [ ] FPS, Gesture, Conf, Pose rows
  - [ ] Gender, Emotion, Distance rows
  - [ ] View, Menu item rows
  - [ ] Thread status at bottom

---

## Pose Detection

### ✅ Skeleton Appears
**Action:** Stand in front of camera, full body visible

**Expected:**
- [ ] **Cyan lines** appear connecting body joints
- [ ] **Green circles** at landmarks (shoulders, elbows, wrists, hips, knees, ankles)
- [ ] Skeleton tracks body movement in real-time
- [ ] Debug panel shows: `Pose: YES` (green)
- [ ] Bottom bar shows: `MODE: ACTIVE`

**If skeleton doesn't appear:**
- [ ] Check logs/gesture.log for "mediapipe loaded OK"
- [ ] Ensure full body visible in frame
- [ ] Improve lighting
- [ ] Move closer to camera

---

## Gesture Detection

### ✅ LEFT Gesture
**Action:** Swipe right hand from right to left (fast, >96px)

**Expected:**
- [ ] Large banner flashes: `<-- LEFT`
- [ ] Banner fades out over 1 second
- [ ] Car thumbnail changes: `FRONT [4/4]` → `FRONT [3/4]`
- [ ] Bottom bar shows: `GESTURE: LEFT (85%)` (green)
- [ ] Debug panel shows: `Gesture: LEFT`

### ✅ RIGHT Gesture
**Action:** Swipe right hand from left to right (fast, >96px)

**Expected:**
- [ ] Large banner flashes: `RIGHT -->`
- [ ] Banner fades out over 1 second
- [ ] Car thumbnail changes: `FRONT [1/4]` → `FRONT [2/4]`
- [ ] Bottom bar shows: `GESTURE: RIGHT (85%)` (green)
- [ ] Debug panel shows: `Gesture: RIGHT`

### ✅ UP Gesture
**Action:** Swipe right hand from bottom to top (fast, >72px)

**Expected:**
- [ ] Large banner flashes: `UP`
- [ ] Circular menu animates open from center
- [ ] 6 menu items visible in radial layout
- [ ] "Sports Cars" highlighted in cyan
- [ ] Bottom bar shows: `MENU: OPEN` (yellow)
- [ ] Debug panel shows: `Menu item: Sports Cars`

### ✅ DOWN Gesture
**Action:** (With menu open) Swipe right hand from top to bottom (fast, >72px)

**Expected:**
- [ ] Large banner flashes: `DOWN`
- [ ] Circular menu animates closed
- [ ] Bottom bar shows: `MENU: CLOSED` (gray)

### ✅ HOLD Gesture
**Action:** Hold right hand completely still for 1.5 seconds

**Expected:**
- [ ] Large banner flashes: `[ HOLD ]`
- [ ] If menu open: selected item activates
- [ ] If "Exit" selected: application quits gracefully

**If gestures don't fire:**
- [ ] Check debug panel shows: `Pose: YES`
- [ ] Swipe faster (need >15% frame displacement)
- [ ] Wait 1.2 seconds between gestures (cooldown)
- [ ] Check logs/gesture.log for gesture events
- [ ] Try keyboard shortcuts to verify actions work

---

## Menu Navigation

### ✅ Menu Opens
**Action:** Press `M` key OR swipe UP

**Expected:**
- [ ] Menu animates open smoothly
- [ ] 6 items visible: Sports Cars, SUVs, Electric Cars, Favorites, Settings, Exit
- [ ] First item highlighted in cyan
- [ ] Center circle shows selected item name
- [ ] Bottom bar shows: `MENU: OPEN`

### ✅ Menu Rotates
**Action:** (With menu open) Swipe LEFT or RIGHT

**Expected:**
- [ ] Menu rotates clockwise (RIGHT) or counter-clockwise (LEFT)
- [ ] Highlighted item changes
- [ ] Center label updates
- [ ] Debug panel shows: `Menu item: SUVs` (or current selection)

### ✅ Menu Closes
**Action:** (With menu open) Press `M` key OR swipe DOWN

**Expected:**
- [ ] Menu animates closed smoothly
- [ ] Bottom bar shows: `MENU: CLOSED`

---

## Image Switching

### ✅ Next Image (Keyboard)
**Action:** Press `D` key or `→` arrow

**Expected:**
- [ ] Car thumbnail changes
- [ ] Label updates: `FRONT [1/4]` → `FRONT [2/4]`
- [ ] Debug panel shows: `View: front[1]`

### ✅ Previous Image (Keyboard)
**Action:** Press `A` key or `←` arrow

**Expected:**
- [ ] Car thumbnail changes
- [ ] Label updates: `FRONT [2/4]` → `FRONT [1/4]`
- [ ] Debug panel shows: `View: front[0]`

### ✅ Next Image (Gesture)
**Action:** (With menu closed) Swipe RIGHT

**Expected:**
- [ ] Same as keyboard `D`
- [ ] Plus: `RIGHT -->` banner flashes

### ✅ Previous Image (Gesture)
**Action:** (With menu closed) Swipe LEFT

**Expected:**
- [ ] Same as keyboard `A`
- [ ] Plus: `<-- LEFT` banner flashes

---

## View Cycling

### ✅ Cycle View
**Action:** Press `V` key

**Expected:**
- [ ] View cycles: front → back → left → right → interior → front
- [ ] Car thumbnail updates to new view
- [ ] Label updates: `FRONT [1/4]` → `BACK [1/4]`
- [ ] Photo index resets to 0
- [ ] Debug panel shows: `View: back[0]`

**Repeat 5 times to verify all views:**
- [ ] `FRONT [1/4]` (4 images)
- [ ] `BACK [1/4]` (4 images)
- [ ] `LEFT [1/3]` (3 images)
- [ ] `RIGHT [1/4]` (4 images)
- [ ] `INTERIOR [1/14]` (14 images)

---

## Context Awareness

### ✅ Face Detection
**Action:** Move face close to camera (>25% frame height)

**Expected (after ~1 second):**
- [ ] Bottom bar updates: `CONTEXT: Man | happy` (or Woman)
- [ ] Gender badge appears below car thumbnail:
  - [ ] Orange "Man" badge OR
  - [ ] Purple "Woman" badge
- [ ] Debug panel shows:
  - [ ] `Gender: Man` or `Woman`
  - [ ] `Emotion: happy` (or sad/angry/neutral)
  - [ ] `Distance: near`
- [ ] Top bar shows: `MODE: ACTIVE`

### ✅ Emotion Changes
**Action:** Change facial expression (smile, frown, neutral)

**Expected (after ~1 second):**
- [ ] Bottom bar updates: `CONTEXT: Man | sad` (or happy/angry/neutral)
- [ ] Debug panel shows: `Emotion: sad` (or current emotion)

**If context stays Unknown:**
- [ ] Move closer to camera
- [ ] Ensure good lighting
- [ ] Face camera directly
- [ ] Check logs/errors.log for DeepFace errors
- [ ] Verify DeepFace installed: `pip show deepface`

---

## Performance

### ✅ Frame Rate
**Expected:**
- [ ] Top bar shows: `FPS: 28-30` (green)
- [ ] Skeleton tracks smoothly, no lag
- [ ] Gestures respond within ~120ms
- [ ] Menu animation smooth

**If FPS < 20:**
- [ ] Edit `utils/config.py`: `DEEPFACE_INTERVAL = 60` (default 30)
- [ ] Set `DEBUG_MODE = False`
- [ ] Close other applications
- [ ] Check CPU usage

### ✅ Thread Status
**Expected (in debug panel):**
- [ ] `GestureThread: ok` (green)
- [ ] `ContextThread: ok` (green)
- [ ] `CameraThread: ok` (green)
- [ ] `SocketThread: ok` (green)

**If any thread shows error:**
- [ ] Check logs/errors.log
- [ ] Restart application

---

## Keyboard Controls

### ✅ All Keys Work
- [ ] `Q` → Application quits gracefully
- [ ] `M` → Menu toggles open/closed
- [ ] `A` → Previous image
- [ ] `D` → Next image
- [ ] `V` → View cycles
- [ ] `←` → Previous image (same as A)
- [ ] `→` → Next image (same as D)

---

## Edge Cases

### ✅ No Pose Detected
**Action:** Move out of camera frame

**Expected:**
- [ ] Skeleton disappears
- [ ] Debug panel shows: `Pose: NO` (red)
- [ ] Gestures don't fire
- [ ] Context detection continues (if face visible)

### ✅ Menu Open + Gesture
**Action:** Open menu, then swipe LEFT/RIGHT

**Expected:**
- [ ] Menu rotates (doesn't change images)
- [ ] Images only change when menu closed

### ✅ Rapid Gestures
**Action:** Swipe LEFT/RIGHT repeatedly

**Expected:**
- [ ] Only one gesture per 1.2 seconds (cooldown)
- [ ] Rapid swipes ignored
- [ ] No crash or lag

### ✅ Exit via Menu
**Action:** Open menu, navigate to "Exit", HOLD

**Expected:**
- [ ] Application quits gracefully
- [ ] Logs show: "Exit selected from menu"
- [ ] No error messages

---

## Final Verification

### ✅ Complete Demo Flow
1. [ ] Launch application
2. [ ] Stand in frame → skeleton appears
3. [ ] Swipe RIGHT → image changes, banner flashes
4. [ ] Swipe LEFT → image changes, banner flashes
5. [ ] Swipe UP → menu opens
6. [ ] Swipe RIGHT → menu rotates
7. [ ] Swipe LEFT → menu rotates back
8. [ ] Swipe DOWN → menu closes
9. [ ] Press V → view changes
10. [ ] Press M → menu toggles
11. [ ] Press Q → quit

**All steps work smoothly:** ✅ DEMO READY

---

## Troubleshooting Reference

| Issue | Solution |
|-------|----------|
| No skeleton | Install mediapipe, improve lighting, stand fully in frame |
| Gestures don't fire | Swipe faster, check Pose: YES, wait for cooldown |
| No images | Check Car phaseII folder, verify files exist |
| Context Unknown | Move closer, improve lighting, install deepface |
| Low FPS | Increase DEEPFACE_INTERVAL, disable DEBUG_MODE |
| Menu doesn't open | Try M key, check logs/errors.log |
| Crash on startup | Check logs/errors.log, verify dependencies |

---

## Success Criteria

✅ **All checkboxes ticked** → Phase II integration complete and functional

If any checkbox fails, see:
- `PHASE_II_INTEGRATION_STATUS.md` — Technical details
- `DEMO_READY.md` — Troubleshooting guide
- `logs/errors.log` — Error messages
- `logs/gesture.log` — Gesture events

---

**Phase II Demo Status:** READY ✅
