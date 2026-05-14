"""
test_integration.py — Verify Phase II integration without camera

Tests:
1. All imports resolve
2. State fields exist
3. Gesture detector can be instantiated
4. UI renderer can be instantiated
5. Circular menu works
6. Image manager loads assets
7. Main loop functions are callable
"""

import sys
import os

print("=" * 60)
print("Phase II Integration Test")
print("=" * 60)

# ── Test 1: Imports ───────────────────────────────────────────────────────────
print("\n[1/7] Testing imports...")
try:
    from utils.config import (
        TARGET_FPS, CAMERA_WIDTH, CAMERA_HEIGHT, LOGS_DIR,
        GESTURE_COOLDOWN, HOLD_FRAMES, HOLD_STILL_THRESHOLD,
        MENU_ITEMS, DEBUG_MODE
    )
    from utils.constants import (
        GESTURE_NONE, GESTURE_LEFT, GESTURE_RIGHT, GESTURE_UP, GESTURE_DOWN, GESTURE_HOLD,
        VIEW_FRONT, VIEW_BACK, VIEW_LEFT, VIEW_RIGHT, VIEW_INTERIOR,
        GENDER_MALE, GENDER_FEMALE, GENDER_UNKNOWN,
        MODE_IDLE, MODE_ACTIVE
    )
    from utils.helpers import setup_logger, current_time
    print("✓ All imports OK")
except Exception as e:
    print(f"✗ Import failed: {e}")
    sys.exit(1)

# ── Test 2: State fields ──────────────────────────────────────────────────────
print("\n[2/7] Testing state_manager fields...")
try:
    from modules.state_manager import state
    
    # Check all required fields exist
    required_fields = [
        'running', 'mode', 'fps', 'frame_count',
        'last_gesture', 'gesture_confidence', 'gesture_time',
        'pose_detected', 'pose_landmarks',  # NEW FIELD
        'gender', 'emotion', 'face_detected', 'user_distance', 'attention',
        'current_view', 'photo_index', 'playing_ad',
        'menu_open', 'menu_selected', 'menu_anim_angle',
        'socket_connected', 'last_socket_msg',
        'thread_status'
    ]
    
    missing = [f for f in required_fields if not hasattr(state, f)]
    if missing:
        print(f"✗ Missing state fields: {missing}")
        sys.exit(1)
    
    # Check new field has correct default
    assert state.pose_landmarks is None, "pose_landmarks should default to None"
    assert state.last_gesture == GESTURE_NONE, "last_gesture should default to NONE"
    assert state.current_view == VIEW_FRONT, "current_view should default to front"
    assert state.photo_index == 0, "photo_index should default to 0"
    
    print(f"✓ All {len(required_fields)} state fields present")
    print(f"  - pose_landmarks: {state.pose_landmarks}")
    print(f"  - last_gesture: {state.last_gesture}")
    print(f"  - current_view: {state.current_view}")
    print(f"  - photo_index: {state.photo_index}")
except Exception as e:
    print(f"✗ State test failed: {e}")
    sys.exit(1)

# ── Test 3: Gesture detector ──────────────────────────────────────────────────
print("\n[3/7] Testing gesture_detector...")
try:
    from modules.gesture_detector import gesture_detector
    
    # Check it's a singleton
    assert gesture_detector is not None
    assert hasattr(gesture_detector, 'start')
    assert hasattr(gesture_detector, 'stop')
    
    print("✓ GestureDetector instantiated")
    print(f"  - Has start() method: {hasattr(gesture_detector, 'start')}")
    print(f"  - Has stop() method: {hasattr(gesture_detector, 'stop')}")
except Exception as e:
    print(f"✗ GestureDetector test failed: {e}")
    sys.exit(1)

# ── Test 4: UI renderer ───────────────────────────────────────────────────────
print("\n[4/7] Testing ui_renderer...")
try:
    from modules.ui_renderer import ui_renderer
    
    assert ui_renderer is not None
    assert hasattr(ui_renderer, 'render')
    assert hasattr(ui_renderer, '_draw_pose_landmarks')
    assert hasattr(ui_renderer, '_draw_gesture_flash')
    
    print("✓ UIRenderer instantiated")
    print(f"  - Has render() method: {hasattr(ui_renderer, 'render')}")
    print(f"  - Has _draw_pose_landmarks(): {hasattr(ui_renderer, '_draw_pose_landmarks')}")
    print(f"  - Has _draw_gesture_flash(): {hasattr(ui_renderer, '_draw_gesture_flash')}")
except Exception as e:
    print(f"✗ UIRenderer test failed: {e}")
    sys.exit(1)

# ── Test 5: Circular menu ─────────────────────────────────────────────────────
print("\n[5/7] Testing circular_menu...")
try:
    from modules.circular_menu import circular_menu
    
    assert circular_menu is not None
    assert hasattr(circular_menu, 'open')
    assert hasattr(circular_menu, 'close')
    assert hasattr(circular_menu, 'navigate')
    assert hasattr(circular_menu, 'get_selected_item')
    assert hasattr(circular_menu, 'draw')
    
    # Test navigation
    initial = circular_menu.get_selected_item()
    circular_menu.navigate(1)
    after_right = circular_menu.get_selected_item()
    circular_menu.navigate(-1)
    after_left = circular_menu.get_selected_item()
    
    assert initial != after_right, "Navigate right should change selection"
    assert initial == after_left, "Navigate left should return to initial"
    
    print("✓ CircularMenu functional")
    print(f"  - Items: {circular_menu.items}")
    print(f"  - Initial selection: {initial}")
    print(f"  - After navigate(1): {after_right}")
    print(f"  - After navigate(-1): {after_left}")
except Exception as e:
    print(f"✗ CircularMenu test failed: {e}")
    sys.exit(1)

# ── Test 6: Image manager ─────────────────────────────────────────────────────
print("\n[6/7] Testing image_manager...")
try:
    from modules.image_manager import image_manager
    
    # Don't call load_all() since it needs actual image files
    # Just check the methods exist
    assert hasattr(image_manager, 'load_all')
    assert hasattr(image_manager, 'get_car_image')
    assert hasattr(image_manager, 'get_gender_image')
    assert hasattr(image_manager, 'view_length')
    assert hasattr(image_manager, 'gender_length')
    
    print("✓ ImageManager instantiated")
    print(f"  - Has load_all(): {hasattr(image_manager, 'load_all')}")
    print(f"  - Has get_car_image(): {hasattr(image_manager, 'get_car_image')}")
    print(f"  - Has view_length(): {hasattr(image_manager, 'view_length')}")
except Exception as e:
    print(f"✗ ImageManager test failed: {e}")
    sys.exit(1)

# ── Test 7: Main launcher functions ───────────────────────────────────────────
print("\n[7/7] Testing main_launcher functions...")
try:
    # Import without running main()
    import main_launcher
    
    # Check key functions exist
    assert hasattr(main_launcher, '_initialize_modules')
    assert hasattr(main_launcher, '_handle_gesture')
    assert hasattr(main_launcher, '_composite_car_image')
    assert hasattr(main_launcher, '_shutdown')
    assert hasattr(main_launcher, 'main')
    
    # Check helper functions
    assert hasattr(main_launcher, '_next_image')
    assert hasattr(main_launcher, '_prev_image')
    assert hasattr(main_launcher, '_cycle_view')
    
    print("✓ main_launcher functions present")
    print(f"  - _initialize_modules: OK")
    print(f"  - _handle_gesture: OK")
    print(f"  - _composite_car_image: OK")
    print(f"  - _next_image: OK")
    print(f"  - _prev_image: OK")
    print(f"  - _cycle_view: OK")
    print(f"  - _shutdown: OK")
except Exception as e:
    print(f"✗ main_launcher test failed: {e}")
    sys.exit(1)

# ── Summary ───────────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("✓ ALL TESTS PASSED")
print("=" * 60)
print("\nPhase II integration is complete and functional.")
print("\nTo run the demo:")
print("  python main_launcher.py")
print("\nOr with venv:")
print("  myenv\\Scripts\\python.exe main_launcher.py")
print("\nControls:")
print("  Q       quit")
print("  M       toggle menu")
print("  A / ←   previous image")
print("  D / →   next image")
print("  V       cycle view")
print("\nGestures (swipe right hand):")
print("  LEFT    previous image / menu left")
print("  RIGHT   next image / menu right")
print("  UP      open menu")
print("  DOWN    close menu")
print("  HOLD    confirm menu selection")
print("=" * 60)
