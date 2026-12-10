# LED current is capped by a configurable power budget

The **Board** is powered over USB with the **Strip** fed from the Pico's VBUS pin. A WS2812 draws about 60 mA at full white, so 48 **Cells** can pull about 2.9 A: far more than a computer USB port allows, and enough to brown out or reset the Pico.

Every **App** must keep the **Strip**'s estimated draw within a power budget. The budget is configurable per power source and defaults to the most conservative one:

| Source | Budget (mA, whole board) |
| --- | --- |
| USB 2.0 port (default) | 500 |
| USB 3.0 port | 900 |
| Powerbank | 1500 |

The Pico itself takes roughly 30 mA of the budget; the rest is the LED allowance. At the default that is about 15% of full-white brightness across all 48 **Cells**. The limits are enforced in one place in `lib/` (by scaling brightness) so no **App** can exceed them by accident. Before the host enumerates the Pico, USB only guarantees 100 mA, so the **Strip** stays dark at boot.

We chose a configurable cap over auto-detection because a Pico cannot reliably tell a USB port from a powerbank. Consequence: on a stronger source the user must raise the budget by hand to get full brightness. The powerbank figure is an assumption and should be checked against the actual powerbank.
