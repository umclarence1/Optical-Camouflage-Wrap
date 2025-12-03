# Optical Camouflage Wrap

A real-time invisibility cloak effect using Python and OpenCV. Detects a chosen color and replaces it with a captured background, making the cloak disappear.

## Features

- 8 color presets (Red, Blue, Green, Yellow, Cyan, Magenta, Orange, Custom)
- Interactive control panel with mouse-clickable color buttons
- Custom HSV sliders for fine-tuning any color
- Video recording to MP4
- Blur and sharpen effects
- FPS display
- Collapsible side panel

## Requirements

- Python 3.7+
- OpenCV
- NumPy

```bash
pip install opencv-python numpy
```

## Usage

1. Run the program:
   ```bash
   python main.py
   ```

2. Step out of frame during the 2-second countdown for background capture

3. Put on your colored cloak and watch it disappear

## Keyboard Controls

| Key   | Action                   |
|-------|--------------------------|
| `ESC` | Exit                     |
| `C`   | Cycle color mode         |
| `E`   | Toggle effect on/off     |
| `B`   | Toggle blur              |
| `S`   | Toggle sharpen           |
| `N`   | Capture new background   |
| `R`   | Start/stop recording     |
| `F`   | Toggle FPS display       |
| `P`   | Toggle side panel        |
| `H`   | Show help in console     |

## Color Modes

- **Red** – Default
- **Blue**
- **Green**
- **Yellow**
- **Cyan**
- **Magenta**
- **Orange**
- **Custom** – Use the panel sliders to adjust HSV values

## Tips

- Use a solid-colored cloth without patterns
- Ensure good, consistent lighting
- Keep the background static
- Press `N` to recapture background if the camera moves
- In Custom mode, adjust HSV sliders until only the cloak is detected

## License

Open source for educational purposes.
