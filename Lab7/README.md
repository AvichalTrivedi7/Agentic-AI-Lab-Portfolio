# Lab 7: Behavior Tree for a Campus Delivery Robot

Avichal Trivedi, 24215206, B.Sc. Data Science and Artificial Intelligence (Hons.)

A robot waits at the campus office, picks up a parcel, takes it to a staff room and returns to its charging dock. A behavior tree built with `py_trees` decides what it does on every tick. A low battery always comes first, and a blocked corridor makes it take another route. No LLM and no API key are used.

## How to run

```bash
pip install -r Lab7/requirements.txt
cd Lab7
python lab7_behavior_tree.py              # all four scenarios, 0.5 s between ticks
python lab7_behavior_tree.py obstacle     # one scenario: normal, low_battery, obstacle, low_on_route
python lab7_behavior_tree.py --fast       # no pause between ticks
```

Each run prints the tree with the status of every node after each tick, and saves the output to `outputs/scenario_<name>.txt`. It also saves the plain tree to `outputs/tree_diagram.txt`.

## Tree design

![tree](screenshots/tree_diagram.png)

The same tree as printed by `py_trees.display.unicode_tree` (`screenshots/tree_ascii.png`):

```text
[o] Robot                      Selector, memory=False
    [-] Recharge               Sequence
        -^- Battery low?       Inverter
            --> BatteryOK
        --> GoToDock
    {-} Deliver                Sequence, memory=True
        --> ParcelAvailable
        --> PickParcel
        -^- Retry other route  Retry, 3 failures
            {-} Try a route    Sequence, memory=True
                --> ChooseRoute
                --> PathClear
                --> MoveToDestination
        --> DeliverParcel
        --> ReturnToDock
    --> Idle at dock
```

- **Root Selector (fallback), memory=False.** Every tick starts again from the first child. Recharge is first, so a low battery can stop a delivery at any moment. If there is nothing to recharge, it tries Deliver, and if there is no parcel it falls back to Idle.
- **Sequences.** Recharge is "battery low, then go to the dock". Deliver is the five delivery steps in order: if one fails, the sequence fails. Deliver uses memory=True so that finished steps (like picking up the parcel) are not repeated while a later step is still RUNNING.
- **Conditions:** `BatteryOK`, `ParcelAvailable`, `PathClear`.
- **Actions:** `GoToDock`, `PickParcel`, `ChooseRoute`, `MoveToDestination`, `DeliverParcel`, `ReturnToDock`. Each `update()` returns SUCCESS, FAILURE or RUNNING.

### Blackboard

All robot data lives on the `py_trees` blackboard. Each behaviour registers only the keys it needs, with READ or WRITE access.

| Key | Meaning | Written by |
|---|---|---|
| `battery` | battery level in % | GoToDock, PickParcel, MoveToDestination, ReturnToDock |
| `charging` | true while the robot is charging, so it stays until full | GoToDock |
| `parcel_status` | waiting, carried or delivered | PickParcel, DeliverParcel |
| `position` | office, on a route, staff room, returning, dock | the movement actions |
| `route` | the route being tried | ChooseRoute |
| `obstacle_on` | the route that has an obstacle (the obstacle flag), or None | set by the scenario |
| `blocked_routes` | routes the robot has found blocked | PathClear |

`MoveToDestination` returns RUNNING for 3 ticks and SUCCESS on the 4th, and uses 5% battery every tick.

### Decorators

| Decorator | Where | Why |
|---|---|---|
| `Inverter` | around `BatteryOK`, named "Battery low?" | The Recharge branch must start when the battery is NOT ok. Flipping the existing condition avoids writing a second, almost identical one. |
| `Retry` (3 failures) | around "Try a route" | If `PathClear` sees an obstacle, the attempt fails. `Retry` runs it again instead of failing the whole delivery, and `ChooseRoute` then picks the next route that is not blocked. 3 is the number of routes, so it cannot loop forever. |

## Scenario results

All runs below are real. The full outputs are in `outputs/` and the screenshots in `screenshots/`. Each screenshot shows my username and the time of the run in the first line.

| Scenario | Start | What the tree did | Ticks |
|---|---|---|---|
| a) Normal delivery | battery 100%, no obstacle | Recharge failed (battery ok), Deliver ran: pick up, move 4 ticks on the main corridor, deliver, return 2 ticks. Then Idle. Battery ended at 70%. | 6 |
| b) Low battery at the start | battery 15% | "Battery low?" succeeded, so Recharge ran first: drive to the dock, charge 15, 40, 65, 90, 100. Only then did Deliver start: drive back to the office, pick up, deliver, return. | 12 |
| c) Obstacle on the path | obstacle on the main corridor | On tick 1 `PathClear` failed ("obstacle on main corridor") and Retry showed "1 failure from 3" but stayed RUNNING. On tick 2 `ChooseRoute` picked the side corridor and the delivery finished on it. | 7 |
| d) Battery runs low on the way (extra) | battery 30% | After 3 ticks of moving the battery was 15%. On tick 4 the root Selector switched to Recharge and Deliver was interrupted (shown as `[-]`). The robot charged to 100% with the parcel still on board, then started the move again and delivered. | 14 |

Screenshots: `scenario_normal.png`, `scenario_low_battery.png`, `scenario_obstacle.png`, `scenario_low_on_route.png`, `tree_diagram.png`, `tree_ascii.png`.

## How the tree reacted, and BT vs FSM

In the normal case the Recharge branch failed straight away and the Deliver sequence ran from start to end, one step per tick while moving. With a low battery, the inverted battery check made Recharge succeed first, so the robot charged to full before it even picked up the parcel. With an obstacle, `PathClear` failed, and instead of the whole delivery failing, the Retry decorator tried again and `ChooseRoute` picked the side corridor. In my extra case the battery dropped below 20% halfway, and because the root re-checks Recharge on every tick, the delivery was interrupted and resumed after charging.

A finite state machine would need a state for every situation and a transition for every pair of states. That means "low battery" arrows from picking up, moving, delivering and returning. Adding one new behaviour, such as waiting at a closed door, means touching many transitions. In the behavior tree, priority comes from the order of the children. Recharge is checked on every tick from one place, and a new behaviour is one new branch or one decorator, without changing the others. Each node is small and can be tested and reused alone.

## What failed, how I fixed it, what I would try next

My first test run did not test what I wanted, in two ways. The robot started at the dock, so in the low-battery case it charged on the spot and never had to drive there. I moved the start to the office, where the parcel is. My extra case first started at 35%, and the battery only fell below 20% on the way back, so it interrupted the return and not the delivery. At 30% it drops to 15% in the middle of the corridor, which shows the Selector stopping a running sequence. Two design points came from thinking through the ticks before running. Without a `charging` flag, `BatteryOK` would pass again at 21% and the robot would leave half-charged. And a condition alone cannot change the route, so I added `ChooseRoute` and let `PathClear` record the blocked route, which gives Retry something new to try. Next I would add a "wait" branch with a Timeout decorator for obstacles that clear on their own, and a guard that never starts a delivery the battery cannot finish.
