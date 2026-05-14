# Gesture Detection Debug Guide

## Changes Made

### 1. Lowered Thresholds (8% from 15%)
- **Horizontal:** 51 pixels (was 96px) at 640 width
- **Vertical:** 38 pixels (was 72px) at 480 height
- **Result:** Gestures trigger with smaller hand movements

### 2. Reduced Cooldown (0.8s from 1.2s)
- Gestures can fire more frequently
- Less waiting between swipes

### 3. Shorter Window (10 frames from 12)
- Faster response time
- More immediate gesture detection

### 4. Reduced Minimum Frames (5 from 6)
- Gestures can trigger sooner

### 5. Added Comprehensive Console Logging

**On startup:**
```
============================================================
[GESTURE] GestureDetector started
[GESTURE] Thresholds: 8% of frame (51px horizontal, 38px vertical)
[GESTURE] Cooldown: 0.8s between gestures
[GESTURE] Tracking right wrist (landmark 16)
============================================================
```

**When pose detected:**
```
[GESTURE] ✓ Pose detected! Starting wrist tracking...
```

**During movement (every frame with 5+ samples):**
```
[GESTURE] Wrist: (320,240) | Cumulative: dx=45.2 dy=12.1 | Thresh: h=51.2 v=38.4
```

**When gesture fires:**
```
[GESTURE] *** HORIZONTAL DETECTED: RIGHT | score=0.85 | cum_dx=52.3

============================================================
[GESTURE] ✓✓✓ RIGHT TRIGGERED ✓✓✓
[GESTURE] Confidence: 85%
[GESTURE] Timestamp: 1715625123.456
============================================================
```

**When cooldown active:**
```
[GESTURE] Cooldown active: 0.3s / 0.8s
```

**In main loop:**
```
[MAIN] Handling gesture: RIGHT
[MAIN] → Next image
```

---

## Testing Procedure

### 1. Launch with Console Visible
```bash
python main_launcher.py
```

Watch console output for gesture detection messages.

### 2. Stand in Frame
**Expected console output:**
```
[GESTURE] ✓ Pose detected! Starting wrist tracking...
```

### 3. Move Right Hand Slowly Left/Right
**Expected console output (continuous):**
```
[GESTURE] Wrist: (320,240) | Cumulative: dx=12.3 dy=2.1 | Thresh: h=51.2 v=38.4
[GESTURE] Wrist: (315,241) | Cumulative: dx=17.8 dy=3.5 | Thresh: h=51.2 v=38.4
[GESTURE] Wrist: (308,242) | Cumulative: dx=29.4 dy=5.2 | Thresh: h=51.2 v=38.4
[GESTURE] Wrist: (298,243) | Cumulative: dx=41.7 dy=7.1 | Thresh: h=51.2 v=38.4
[GESTURE] Wrist: (285,244) | Cumulative: dx=54.2 dy=9.3 | Thresh: h=51.2 v=38.4
```

**Watch for:**
- `cum_dx` increasing (moving left = negative, moving right = positive)
- When `abs(cum_dx) > 51.2`, gesture should fire

### 4. Swipe Right Hand Left (Fast)
**Expected console output:**
```
[GESTURE] *** HORIZONTAL DETECTED: LEFT | score=0.92 | cum_dx=-58.7

============================================================
[GESTURE] ✓✓✓ LEFT TRIGGERED ✓✓✓
[GESTURE] Confidence: 92%
[GESTURE] Timestamp: 1715625123.456
============================================================

[MAIN] Handling gesture: LEFT
[MAIN] → Previous image
```

**Expected visual:**
- Large banner flashes: `<-- LEFT`
- Car thumbnail changes to previous image

### 5. Swipe Right Hand Right (Fast)
**Expected console output:**
```
[GESTURE] *** HORIZONTAL DETECTED: RIGHT | score=0.88 | cum_dx=55.3

============================================================
[GESTURE] ✓✓✓ RIGHT TRIGGERED ✓✓✓
[GESTURE] Confidence: 88%
[GESTURE] Timestamp: 1715625124.300
============================================================

[MAIN] Handling gesture: RIGHT
[MAIN] → Next image
```

**Expected visual:**
- Large banner flashes: `RIGHT -->`
- Car thumbnail changes to next image

### 6. Swipe Right Hand Up (Fast)
**Expected console output:**
```
[GESTURE] *** VERTICAL DETECTED: UP | score=0.85 | cum_dy=-42.1

============================================================
[GESTURE] ✓✓✓ UP TRIGGERED ✓✓✓
[GESTURE] Confidence: 85%
[GESTURE] Timestamp: 1715625125.150
============================================================

[MAIN] Handling gesture: UP
[MAIN] → Menu opened via gesture
```

**Expected visual:**
- Large banner flashes: `UP`
- Circular menu animates open

---

## Troubleshooting

### Console shows wrist tracking but no gesture fires

**Symptom:**
```
[GESTURE] Wrist: (320,240) | Cumulative: dx=35.2 dy=8.1 | Thresh: h=51.2 v=38.4
[GESTURE] Wrist: (315,241) | Cumulative: dx=42.8 dy=10.3 | Thresh: h=51.2 v=38.4
```
But `cum_dx` never exceeds 51.2

**Solution:**
- Swipe faster
- Swipe with larger motion
- Move entire arm, not just wrist

### Console shows gesture detected but no action

**Symptom:**
```
[GESTURE] ✓✓✓ RIGHT TRIGGERED ✓✓✓
```
But no `[MAIN] Handling gesture` message

**Solution:**
- Check if gesture was consumed by previous action
- Verify `state.last_gesture` is being set
- Check main loop is running

### Console shows cooldown messages

**Symptom:**
```
[GESTURE] Cooldown active: 0.3s / 0.8s
```

**Solution:**
- Wait 0.8 seconds between gestures
- This is normal behavior to prevent spam

### No wrist tracking messages

**Symptom:**
No `[GESTURE] Wrist:` messages in console

**Solution:**
- Check if pose detected: look for `[GESTURE] ✓ Pose detected!`
- Ensure full body visible in frame
- Improve lighting
- Move closer to camera

---

## Gesture Thresholds Explained

### Horizontal (LEFT/RIGHT)
- **Threshold:** 51 pixels (8% of 640)
- **How to trigger:** Move right wrist 51+ pixels left or right
- **Example:** Start at x=320, move to x=269 (51px left) = LEFT gesture

### Vertical (UP/DOWN)
- **Threshold:** 38 pixels (8% of 480)
- **How to trigger:** Move right wrist 38+ pixels up or down
- **Example:** Start at y=240, move to y=202 (38px up) = UP gesture

### Cumulative Displacement
- Displacement is accumulated over 10 frames (~100ms)
- Each frame adds `dx` and `dy` to the cumulative total
- When cumulative exceeds threshold, gesture fires
- Buffer is cleared after gesture fires

---

## Expected Console Output (Full Session)

```
============================================================
[GESTURE] GestureDetector started
[GESTURE] Thresholds: 8% of frame (51px horizontal, 38px vertical)
[GESTURE] Cooldown: 0.8s between gestures
[GESTURE] Tracking right wrist (landmark 16)
============================================================

[GESTURE] ✓ Pose detected! Starting wrist tracking...

[GESTURE] Wrist: (320,240) | Cumulative: dx=5.2 dy=1.1 | Thresh: h=51.2 v=38.4
[GESTURE] Wrist: (315,241) | Cumulative: dx=10.8 dy=2.5 | Thresh: h=51.2 v=38.4
[GESTURE] Wrist: (308,242) | Cumulative: dx=22.4 dy=4.2 | Thresh: h=51.2 v=38.4
[GESTURE] Wrist: (298,243) | Cumulative: dx=34.7 dy=6.1 | Thresh: h=51.2 v=38.4
[GESTURE] Wrist: (285,244) | Cumulative: dx=49.2 dy=8.3 | Thresh: h=51.2 v=38.4
[GESTURE] Wrist: (270,245) | Cumulative: dx=64.2 dy=10.5 | Thresh: h=51.2 v=38.4

[GESTURE] *** HORIZONTAL DETECTED: LEFT | score=0.92 | cum_dx=-64.2

============================================================
[GESTURE] ✓✓✓ LEFT TRIGGERED ✓✓✓
[GESTURE] Confidence: 92%
[GESTURE] Timestamp: 1715625123.456
============================================================

[MAIN] Handling gesture: LEFT
[MAIN] → Previous image

[Wait 0.8 seconds...]

[GESTURE] Wrist: (270,245) | Cumulative: dx=8.3 dy=2.1 | Thresh: h=51.2 v=38.4
[GESTURE] Wrist: (278,246) | Cumulative: dx=16.7 dy=4.5 | Thresh: h=51.2 v=38.4
[GESTURE] Wrist: (290,247) | Cumulative: dx=28.4 dy=7.2 | Thresh: h=51.2 v=38.4
[GESTURE] Wrist: (305,248) | Cumulative: dx=43.1 dy=10.1 | Thresh: h=51.2 v=38.4
[GESTURE] Wrist: (325,249) | Cumulative: dx=63.4 dy=13.5 | Thresh: h=51.2 v=38.4

[GESTURE] *** HORIZONTAL DETECTED: RIGHT | score=0.88 | cum_dx=63.4

============================================================
[GESTURE] ✓✓✓ RIGHT TRIGGERED ✓✓✓
[GESTURE] Confidence: 88%
[GESTURE] Timestamp: 1715625124.300
============================================================

[MAIN] Handling gesture: RIGHT
[MAIN] → Next image
```

---

## Quick Test Commands

### Test keyboard (should work):
- Press `A` → Previous image
- Press `D` → Next image
- Press `M` → Toggle menu

### Test gestures (should match keyboard):
- Swipe LEFT → Same as `A`
- Swipe RIGHT → Same as `D`
- Swipe UP → Same as `M`

---

## Summary of Changes

| Parameter | Before | After | Impact |
|-----------|--------|-------|--------|
| Horizontal threshold | 96px (15%) | 51px (8%) | Easier to trigger |
| Vertical threshold | 72px (15%) | 38px (8%) | Easier to trigger |
| Window size | 12 frames | 10 frames | Faster response |
| Minimum frames | 6 | 5 | Quicker detection |
| Cooldown | 1.2s | 0.8s | More responsive |
| Console logging | Minimal | Comprehensive | Easy debugging |

**Result:** Gestures should now trigger with ~50% less movement and respond ~20% faster.
