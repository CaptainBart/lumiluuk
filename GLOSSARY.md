# Lumiluuk

A handheld board for Luuk: 48 LEDs arranged as a grid, plus two rotary buttons, running a custom MasterMind game and light animations.

## Language

**Board**:
The whole physical device: the **Grid**, the two **Dials**, and the Pico that runs everything.
_Avoid_: Device, gadget

**Grid**:
The 6-column by 8-row surface of **Cells** that acts as game board or display panel, addressed by (x, y) with (0, 0) at bottom-left, so y counts up from the bottom row where MasterMind starts.
_Avoid_: Matrix, panel, screen

**Cell**:
One LED position in the **Grid**.
_Avoid_: Pixel, LED (when speaking of position)

**Strip**:
The single WS2812 chain wired serpentine through the **Grid**; a **Cell**'s position along it is its strip index.
_Avoid_: String

**Dial**:
One of the two rotary encoders with push button; the main user input, whose meaning depends on the running **App**. They are called left and right.
_Avoid_: Knob, encoder (in prose)

**App**:
A standalone program under `apps/` that is deployed to the **Board** and owns what the **Grid** shows and what the **Dials** do.
_Avoid_: Program, mode, game

**Game**:
A playable activity with rules and a win or lose outcome, such as Snake or Pong, run by an **App**.
_Avoid_: Level

**Arcade**:
An **App** that lets the user pick a **Game** from a menu with the **Dials** and play it.
_Avoid_: Launcher, game pack

**Animation**:
A pattern of moving light on the **Grid**, such as rainbow or fire, shown by an **App**. It has no win or lose outcome.
_Avoid_: Effect, screensaver

**Light show**:
An **App** that lets the user pick an **Animation** with the **Dials** and tweak it.
_Avoid_: Animation app, screensaver

**Power budget**:
The maximum current in mA the **Board** may draw, set per power source (USB 2.0, USB 3.0, powerbank), which caps **Strip** brightness.
_Avoid_: Power limit, brightness limit

**Simulator**:
The Wokwi virtual **Board** used to run **Apps** without hardware.
_Avoid_: Emulator
