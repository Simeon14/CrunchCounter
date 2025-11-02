# CrunchCounter - Sit-Up Counter App

A computer vision-based sit-up counter that uses your Mac's camera to automatically count your sit-ups in real-time!

## Features

- 🎥 Real-time camera feed with pose detection overlay
- 🔢 Automatic sit-up counting using distance measurement
- 🎯 Visual feedback showing your body pose skeleton
- 🖥️ Clean UI with large counter display
- ⌨️ Simple keyboard controls
- 🔄 Works in any orientation (face left or right)

## Installation

The app is already set up with a Python 3.12 virtual environment and all dependencies installed!

## Usage

Simply run the launch script:
```bash
./run.sh
```

Or manually:
```bash
source venv/bin/activate
python situp_counter.py
```

### Controls

Once the app starts, use these keyboard shortcuts:

- **S** - Start/Stop counting
- **R** - Reset counter to zero
- **Q** - Quit the app

### Steps

1. Run the app and position yourself in profile view (side-facing the camera)
2. Make sure your shoulders and knees are visible in the frame
3. Press **S** to start counting
4. Perform your sit-ups - the app automatically counts each one!
5. Press **R** to reset or **Q** to quit

## How It Works

The app uses Google's MediaPipe library to detect your body pose in real-time. Instead of measuring angles, it tracks the **distance between your shoulders and knees**:

- **Lying down**: Shoulders and knees are far apart (distance > 0.35)
- **Sitting up**: Shoulders and knees are close together (distance < 0.22)

Each time you go from lying down to sitting up, it counts as one sit-up! The app measures both left and right sides and uses the minimum distance, so it works regardless of which way you're facing.

## Tips for Best Results

- Ensure **good lighting** in your room
- Position the camera to capture your **shoulders and knees** clearly
- Perform sit-ups in **profile view** (side-facing the camera)
- Face either direction - the app works both ways!
- The app displays "Distance: X.XX" so you can see the measurement in real-time

## Requirements

- Python 3.12
- Webcam/camera
- macOS (tested on Mac with M2 chip)

## Troubleshooting

- **Camera not working**: Grant camera permissions to Terminal/Python in System Settings → Privacy & Security → Camera
- **Not counting sit-ups**: Make sure both your shoulders and knees are visible in the frame
- **Counting incorrectly**: Watch the "Distance: X.XX" value - adjust your position so it goes below 0.22 when sitting up and above 0.35 when lying down
- **Poor detection**: Ensure good lighting and that your full upper body and legs are visible
- **Slow performance**: Close other applications using the camera

## Tech Stack

- **OpenCV** - Video capture and display
- **MediaPipe** - Real-time pose detection
- **NumPy** - Distance calculations
- **Python 3.12** - Main runtime

