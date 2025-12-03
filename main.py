import cv2
import numpy as np
import time
from datetime import datetime

# Initialize camera
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
if not cap.isOpened():
    print("Error: Could not open camera")
    exit(1)

# Set camera resolution for better quality
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

time.sleep(2)
print("Capturing background... Please step out of frame.")

background = None
for i in range(60):
    ret, frame = cap.read()
    if ret:
        background = np.flip(frame, axis=1)

if background is None:
    print("Error: Could not capture background")
    cap.release()
    exit(1)

print("Background captured successfully!")

# Settings
blur_enabled = False
sharpen_enabled = False
fps_enabled = True
effect_enabled = True
recording_enabled = False
frame_count = 0
start_time = time.time()
color_mode = 0  # 0: Red, 1: Blue, 2: Green, 3: Yellow, 4: Cyan, 5: Magenta, 6: Orange, 7: Custom
video_writer = None
show_panel = True  # Toggle side panel visibility

# Panel width
PANEL_WIDTH = 280

# Color definitions with HSV ranges
COLOR_PRESETS = {
    0: {"name": "RED", "color": (0, 0, 255),
        "range1": ([0, 120, 70], [10, 255, 255]),
        "range2": ([170, 120, 70], [180, 255, 255])},
    1: {"name": "BLUE", "color": (255, 100, 0),
        "range1": ([100, 120, 70], [130, 255, 255]),
        "range2": ([100, 120, 70], [130, 255, 255])},
    2: {"name": "GREEN", "color": (0, 255, 0),
        "range1": ([40, 120, 70], [80, 255, 255]),
        "range2": ([40, 120, 70], [80, 255, 255])},
    3: {"name": "YELLOW", "color": (0, 255, 255),
        "range1": ([20, 100, 100], [35, 255, 255]),
        "range2": ([20, 100, 100], [35, 255, 255])},
    4: {"name": "CYAN", "color": (255, 255, 0),
        "range1": ([80, 120, 70], [100, 255, 255]),
        "range2": ([80, 120, 70], [100, 255, 255])},
    5: {"name": "MAGENTA", "color": (255, 0, 255),
        "range1": ([140, 120, 70], [170, 255, 255]),
        "range2": ([140, 120, 70], [170, 255, 255])},
    6: {"name": "ORANGE", "color": (0, 165, 255),
        "range1": ([10, 120, 70], [20, 255, 255]),
        "range2": ([10, 120, 70], [20, 255, 255])},
    7: {"name": "CUSTOM", "color": (255, 255, 255),
        "range1": ([0, 120, 70], [10, 255, 255]),
        "range2": ([0, 120, 70], [10, 255, 255])}
}

# Custom HSV values (for custom mode)
custom_hsv = {"h_min": 0, "s_min": 120, "v_min": 70, "h_max": 10, "s_max": 255, "v_max": 255}

# Slider states for mouse interaction
sliders = {
    "h_min": {"y": 0, "value": 0, "max": 180, "label": "H Min"},
    "h_max": {"y": 0, "value": 10, "max": 180, "label": "H Max"},
    "s_min": {"y": 0, "value": 120, "max": 255, "label": "S Min"},
    "s_max": {"y": 0, "value": 255, "max": 255, "label": "S Max"},
    "v_min": {"y": 0, "value": 70, "max": 255, "label": "V Min"},
    "v_max": {"y": 0, "value": 255, "max": 255, "label": "V Max"},
}

active_slider = None
mouse_x = 0


def get_color_range(mode):
    """Get HSV color range based on mode."""
    if mode == 7:  # Custom mode
        return (
            np.array([custom_hsv["h_min"], custom_hsv["s_min"], custom_hsv["v_min"]]),
            np.array([custom_hsv["h_max"], custom_hsv["s_max"], custom_hsv["v_max"]]),
            np.array([custom_hsv["h_min"], custom_hsv["s_min"], custom_hsv["v_min"]]),
            np.array([custom_hsv["h_max"], custom_hsv["s_max"], custom_hsv["v_max"]])
        )
    else:
        preset = COLOR_PRESETS[mode]
        return (
            np.array(preset["range1"][0]), np.array(preset["range1"][1]),
            np.array(preset["range2"][0]), np.array(preset["range2"][1])
        )


def draw_rounded_rect(img, pt1, pt2, color, thickness, radius):
    """Draw a rounded rectangle."""
    x1, y1 = pt1
    x2, y2 = pt2

    # Draw rectangles
    cv2.rectangle(img, (x1 + radius, y1), (x2 - radius, y2), color, thickness)
    cv2.rectangle(img, (x1, y1 + radius), (x2, y2 - radius), color, thickness)

    # Draw corners
    cv2.ellipse(img, (x1 + radius, y1 + radius), (radius, radius), 180, 0, 90, color, thickness)
    cv2.ellipse(img, (x2 - radius, y1 + radius), (radius, radius), 270, 0, 90, color, thickness)
    cv2.ellipse(img, (x1 + radius, y2 - radius), (radius, radius), 90, 0, 90, color, thickness)
    cv2.ellipse(img, (x2 - radius, y2 - radius), (radius, radius), 0, 0, 90, color, thickness)


def draw_panel(panel, frame_h):
    """Draw the control panel."""
    global sliders

    # Panel background
    panel[:] = (30, 30, 35)

    # Header
    cv2.rectangle(panel, (0, 0), (PANEL_WIDTH, 50), (45, 45, 50), -1)
    cv2.putText(panel, "CONTROLS", (15, 32), cv2.FONT_HERSHEY_DUPLEX, 0.7, (0, 255, 255), 1)

    y_offset = 70

    # Color selection section
    cv2.putText(panel, "COLOR MODE", (15, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 150, 150), 1)
    y_offset += 25

    # Color buttons (2 rows of 4)
    btn_w, btn_h = 60, 30
    btn_gap = 5
    for i in range(8):
        row = i // 4
        col = i % 4
        x = 15 + col * (btn_w + btn_gap)
        y = y_offset + row * (btn_h + btn_gap)

        preset = COLOR_PRESETS[i]
        color = preset["color"]

        # Button background
        if i == color_mode:
            cv2.rectangle(panel, (x, y), (x + btn_w, y + btn_h), color, -1)
            text_color = (0, 0, 0) if sum(color) > 400 else (255, 255, 255)
        else:
            cv2.rectangle(panel, (x, y), (x + btn_w, y + btn_h), (60, 60, 65), -1)
            cv2.rectangle(panel, (x, y), (x + btn_w, y + btn_h), color, 2)
            text_color = color

        # Button text
        text = preset["name"][:3]
        text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.4, 1)[0]
        text_x = x + (btn_w - text_size[0]) // 2
        text_y = y + (btn_h + text_size[1]) // 2
        cv2.putText(panel, text, (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX, 0.4, text_color, 1)

    y_offset += 80

    # Separator
    cv2.line(panel, (15, y_offset), (PANEL_WIDTH - 15, y_offset), (60, 60, 65), 1)
    y_offset += 20

    # Effect toggles section
    cv2.putText(panel, "EFFECTS", (15, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 150, 150), 1)
    y_offset += 25

    toggles = [
        ("Effect", effect_enabled, 'E'),
        ("Blur", blur_enabled, 'B'),
        ("Sharpen", sharpen_enabled, 'S'),
        ("FPS", fps_enabled, 'F'),
        ("Record", recording_enabled, 'R'),
    ]

    for label, enabled, key in toggles:
        # Toggle background
        bg_color = (0, 180, 0) if enabled else (80, 80, 85)
        cv2.rectangle(panel, (15, y_offset), (PANEL_WIDTH - 15, y_offset + 28), bg_color, -1)

        # Label
        cv2.putText(panel, f"{label}", (25, y_offset + 19), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

        # Key hint
        cv2.putText(panel, f"[{key}]", (PANEL_WIDTH - 50, y_offset + 19), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)

        y_offset += 35

    y_offset += 10

    # Separator
    cv2.line(panel, (15, y_offset), (PANEL_WIDTH - 15, y_offset), (60, 60, 65), 1)
    y_offset += 20

    # HSV sliders (only visible in custom mode)
    if color_mode == 7:
        cv2.putText(panel, "CUSTOM HSV", (15, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 150, 150), 1)
        y_offset += 25

        slider_names = ["h_min", "h_max", "s_min", "s_max", "v_min", "v_max"]
        for name in slider_names:
            slider = sliders[name]
            slider["y"] = y_offset

            # Label
            cv2.putText(panel, f"{slider['label']}: {slider['value']}", (15, y_offset + 12),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)

            # Slider track
            track_x1, track_x2 = 15, PANEL_WIDTH - 15
            track_y = y_offset + 25
            cv2.rectangle(panel, (track_x1, track_y - 3), (track_x2, track_y + 3), (70, 70, 75), -1)

            # Slider position
            pos = int(track_x1 + (slider['value'] / slider['max']) * (track_x2 - track_x1))
            cv2.circle(panel, (pos, track_y), 8, (0, 200, 255), -1)
            cv2.circle(panel, (pos, track_y), 8, (255, 255, 255), 2)

            y_offset += 45
    else:
        # Show current color info
        cv2.putText(panel, "CURRENT HSV RANGE", (15, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 150, 150), 1)
        y_offset += 25

        preset = COLOR_PRESETS[color_mode]
        r1 = preset["range1"]
        cv2.putText(panel, f"H: {r1[0][0]}-{r1[1][0]}", (15, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 200), 1)
        y_offset += 20
        cv2.putText(panel, f"S: {r1[0][1]}-{r1[1][1]}", (15, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 200), 1)
        y_offset += 20
        cv2.putText(panel, f"V: {r1[0][2]}-{r1[1][2]}", (15, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 200), 1)
        y_offset += 30

    # Help section at bottom
    help_y = frame_h - 120
    cv2.line(panel, (15, help_y), (PANEL_WIDTH - 15, help_y), (60, 60, 65), 1)
    help_y += 15

    cv2.putText(panel, "SHORTCUTS", (15, help_y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 150, 150), 1)
    help_y += 22

    shortcuts = [
        ("C", "Cycle colors"),
        ("N", "New background"),
        ("P", "Toggle panel"),
        ("ESC", "Exit"),
    ]

    for key, desc in shortcuts:
        cv2.putText(panel, f"{key}", (15, help_y), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
        cv2.putText(panel, f"- {desc}", (50, help_y), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (180, 180, 180), 1)
        help_y += 18


def draw_preview_ui(frame):
    """Draw minimal UI overlay on the preview."""
    h, w = frame.shape[:2]

    # Semi-transparent header bar
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (w, 55), (20, 20, 20), -1)
    cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)

    # Title
    cv2.putText(frame, "INVISIBLE CLOAK", (15, 35), cv2.FONT_HERSHEY_DUPLEX, 0.9, (0, 255, 255), 2)

    # Recording indicator
    if recording_enabled:
        cv2.circle(frame, (235, 28), 10, (0, 0, 255), -1)
        cv2.putText(frame, "REC", (252, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)

    # Current color indicator
    preset = COLOR_PRESETS[color_mode]
    color = preset["color"]
    cv2.rectangle(frame, (w - 140, 10), (w - 10, 45), color, -1)
    text = preset["name"]
    text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)[0]
    text_color = (0, 0, 0) if sum(color) > 400 else (255, 255, 255)
    cv2.putText(frame, text, (w - 75 - text_size[0]//2, 33), cv2.FONT_HERSHEY_SIMPLEX, 0.5, text_color, 1)

    # FPS display
    if fps_enabled:
        elapsed = time.time() - start_time
        fps = frame_count / elapsed if elapsed > 0 else 0
        cv2.putText(frame, f"{fps:.1f} FPS", (w - 100, h - 15), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)

    # Panel toggle hint
    if not show_panel:
        cv2.putText(frame, "[P] Show Panel", (15, h - 15), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (150, 150, 150), 1)


def mouse_callback(event, x, y, flags, param):
    """Handle mouse events for sliders."""
    global active_slider, mouse_x, color_mode, custom_hsv

    panel_x = x - param["frame_w"]  # Adjust for panel position

    if not show_panel or panel_x < 0:
        return

    # Check color button clicks
    if event == cv2.EVENT_LBUTTONDOWN:
        btn_w, btn_h = 60, 30
        btn_gap = 5
        btn_start_y = 95

        for i in range(8):
            row = i // 4
            col = i % 4
            bx = 15 + col * (btn_w + btn_gap)
            by = btn_start_y + row * (btn_h + btn_gap)

            if bx <= panel_x <= bx + btn_w and by <= y <= by + btn_h:
                color_mode = i
                print(f"Color mode: {COLOR_PRESETS[i]['name']}")
                return

    # Handle slider interaction (only in custom mode)
    if color_mode == 7:
        if event == cv2.EVENT_LBUTTONDOWN:
            for name, slider in sliders.items():
                if slider["y"] <= y <= slider["y"] + 35:
                    active_slider = name
                    mouse_x = panel_x
                    break

        elif event == cv2.EVENT_MOUSEMOVE and active_slider:
            track_x1, track_x2 = 15, PANEL_WIDTH - 15
            track_width = track_x2 - track_x1

            value = int(((panel_x - track_x1) / track_width) * sliders[active_slider]["max"])
            value = max(0, min(sliders[active_slider]["max"], value))
            sliders[active_slider]["value"] = value
            custom_hsv[active_slider] = value

        elif event == cv2.EVENT_LBUTTONUP:
            active_slider = None


# Create window and set mouse callback
cv2.namedWindow("Invisible Cloak", cv2.WINDOW_NORMAL)

# Main loop
while cap.isOpened():
    ret, img = cap.read()
    if not ret:
        break

    img = np.flip(img, axis=1)
    frame_count += 1

    # Resize frame to fit screen better
    frame_h, frame_w = img.shape[:2]

    if effect_enabled:
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

        # Get color range
        lower1, upper1, lower2, upper2 = get_color_range(color_mode)
        mask1 = cv2.inRange(hsv, lower1, upper1)
        mask2 = cv2.inRange(hsv, lower2, upper2)

        mask = mask1 + mask2

        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8), iterations=2)
        mask = cv2.dilate(mask, np.ones((7, 7), np.uint8), iterations=2)

        if blur_enabled:
            mask = cv2.GaussianBlur(mask, (15, 15), 0)

        mask_inv = cv2.bitwise_not(mask)

        # Resize background if needed
        if background.shape[:2] != img.shape[:2]:
            bg_resized = cv2.resize(background, (frame_w, frame_h))
        else:
            bg_resized = background

        res1 = cv2.bitwise_and(bg_resized, bg_resized, mask=mask)
        res2 = cv2.bitwise_and(img, img, mask=mask_inv)
        final_output = cv2.addWeighted(res1, 1, res2, 1, 0)

        if sharpen_enabled:
            kernel = np.array([[-1, -1, -1],
                               [-1,  9, -1],
                               [-1, -1, -1]]) / 1.2
            final_output = cv2.filter2D(final_output, -1, kernel)
    else:
        final_output = img.copy()

    # Draw preview UI
    draw_preview_ui(final_output)

    # Create combined view with panel
    if show_panel:
        panel = np.zeros((frame_h, PANEL_WIDTH, 3), dtype=np.uint8)
        draw_panel(panel, frame_h)
        combined = np.hstack([final_output, panel])
    else:
        combined = final_output

    # Set mouse callback with current frame width
    cv2.setMouseCallback("Invisible Cloak", mouse_callback, {"frame_w": frame_w})

    # Write frame if recording (without panel)
    if recording_enabled and video_writer:
        video_writer.write(final_output)

    cv2.imshow("Invisible Cloak", combined)

    # Resize window to fit screen on first frame
    if frame_count == 1:
        if show_panel:
            cv2.resizeWindow("Invisible Cloak", frame_w + PANEL_WIDTH, frame_h)
        else:
            cv2.resizeWindow("Invisible Cloak", frame_w, frame_h)

    key = cv2.waitKey(1) & 0xFF
    if key == 27:  # ESC - Exit
        break
    elif key == ord('b'):  # Toggle blur
        blur_enabled = not blur_enabled
        print(f"Blur: {'ON' if blur_enabled else 'OFF'}")
    elif key == ord('s'):  # Toggle sharpen
        sharpen_enabled = not sharpen_enabled
        print(f"Sharpen: {'ON' if sharpen_enabled else 'OFF'}")
    elif key == ord('f'):  # Toggle FPS display
        fps_enabled = not fps_enabled
    elif key == ord('e'):  # Toggle effect
        effect_enabled = not effect_enabled
        print(f"Effect: {'ON' if effect_enabled else 'OFF'}")
    elif key == ord('p'):  # Toggle panel
        show_panel = not show_panel
        if show_panel:
            cv2.resizeWindow("Invisible Cloak", frame_w + PANEL_WIDTH, frame_h)
        else:
            cv2.resizeWindow("Invisible Cloak", frame_w, frame_h)
    elif key == ord('n'):  # Capture new background
        print("Capturing new background... Please step out of frame.")
        time.sleep(1)
        for i in range(60):
            ret, frame = cap.read()
            if ret:
                background = np.flip(frame, axis=1)
        print("New background captured!")
    elif key == ord('r'):  # Toggle recording
        recording_enabled = not recording_enabled
        if recording_enabled:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"cloak_video_{timestamp}.mp4"
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            video_writer = cv2.VideoWriter(filename, fourcc, 30.0, (frame_w, frame_h))
            print(f"Recording started: {filename}")
        else:
            if video_writer:
                video_writer.release()
                video_writer = None
            print("Recording stopped")
    elif key == ord('c'):  # Cycle color mode
        color_mode = (color_mode + 1) % 8
        print(f"Color mode: {COLOR_PRESETS[color_mode]['name']}")
    elif key == ord('h'):  # Show help
        print("\n--- Controls ---")
        print("ESC  - Exit")
        print("C    - Cycle color (Red/Blue/Green/Yellow/Cyan/Magenta/Orange/Custom)")
        print("E    - Toggle effect on/off")
        print("B    - Toggle blur")
        print("S    - Toggle sharpen")
        print("N    - Capture new background")
        print("R    - Start/stop recording")
        print("F    - Toggle FPS display")
        print("P    - Toggle side panel")
        print("H    - Show this help")
        print("----------------\n")

cap.release()
if video_writer:
    video_writer.release()
cv2.destroyAllWindows()
