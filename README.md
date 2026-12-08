# Car Radio

## Run locally

```
python3 -m http.server 8000
```

Open http://localhost:8000.

## Desktop widget (Windows)

A radio icon that stays on top of other windows. Hover over it to show the radio; click it to keep the radio open.

### Setup

1. Install [Python 3](https://www.python.org/downloads/).
2. Install pywebview:
   ```
   py -m pip install pywebview
   ```
3. Download [`car_radio.pyw`](https://tunglinn.github.io/car-radio/widget/car_radio.pyw).

### Run

Double-click `car_radio.pyw`.

If nothing appears, run it from a terminal to see the error:
```
py car_radio.pyw
```

### Use

- **Hover** over the icon to show the radio. Move the mouse away to hide it. The music keeps playing.
- **Click** the icon to keep the radio open. Click **–** (top right) to shrink it back to the icon.
- **Power** (bottom-right of the icon) turns the radio on or off without opening it.
- **Drag** the icon to move it. It remembers where you put it.
- **Close** it from the taskbar: right-click → Close window.

The widget loads the live site, so station changes show up without updating the file.
