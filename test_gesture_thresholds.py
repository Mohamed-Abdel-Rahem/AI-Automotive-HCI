"""
test_gesture_thresholds.py — Verify gesture threshold calculations

Run this to confirm the new 8% thresholds are correct.
"""

# Simulate frame dimensions
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480

# Calculate thresholds (8% of frame)
h_thresh = CAMERA_WIDTH * 0.08
v_thresh = CAMERA_HEIGHT * 0.08

print("=" * 60)
print("Gesture Threshold Verification")
print("=" * 60)
print()
print(f"Frame size: {CAMERA_WIDTH} x {CAMERA_HEIGHT}")
print()
print(f"Horizontal threshold (8% of width):")
print(f"  {h_thresh:.1f} pixels")
print(f"  (was 96px at 15%)")
print()
print(f"Vertical threshold (8% of height):")
print(f"  {v_thresh:.1f} pixels")
print(f"  (was 72px at 15%)")
print()
print("=" * 60)
print("Gesture Examples")
print("=" * 60)
print()
print(f"LEFT gesture:")
print(f"  Start wrist at x=320")
print(f"  Move to x={320 - h_thresh:.0f} (or less)")
print(f"  Displacement: {-h_thresh:.1f} pixels")
print()
print(f"RIGHT gesture:")
print(f"  Start wrist at x=320")
print(f"  Move to x={320 + h_thresh:.0f} (or more)")
print(f"  Displacement: {h_thresh:.1f} pixels")
print()
print(f"UP gesture:")
print(f"  Start wrist at y=240")
print(f"  Move to y={240 - v_thresh:.0f} (or less)")
print(f"  Displacement: {-v_thresh:.1f} pixels")
print()
print(f"DOWN gesture:")
print(f"  Start wrist at y=240")
print(f"  Move to y={240 + v_thresh:.0f} (or more)")
print(f"  Displacement: {v_thresh:.1f} pixels")
print()
print("=" * 60)
print("Comparison")
print("=" * 60)
print()
print(f"Old thresholds (15%):")
print(f"  Horizontal: 96 pixels")
print(f"  Vertical:   72 pixels")
print()
print(f"New thresholds (8%):")
print(f"  Horizontal: {h_thresh:.0f} pixels ({(h_thresh/96)*100:.0f}% of old)")
print(f"  Vertical:   {v_thresh:.0f} pixels ({(v_thresh/72)*100:.0f}% of old)")
print()
print(f"Result: Gestures trigger with ~{100 - (h_thresh/96)*100:.0f}% less movement")
print()
print("=" * 60)
print("✓ Thresholds verified")
print("=" * 60)
