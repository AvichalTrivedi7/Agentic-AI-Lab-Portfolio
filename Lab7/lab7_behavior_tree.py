"""Lab 7: a campus delivery robot controlled by a behavior tree (py_trees).

The robot waits at the campus office, picks up a parcel there,
takes it to a staff room and comes back. A low battery always has priority.

Run:
    python lab7_behavior_tree.py            # all three scenarios
    python lab7_behavior_tree.py obstacle   # one scenario: normal, low_battery, obstacle or low_on_route
    python lab7_behavior_tree.py --fast     # no 0.5 s pause between ticks
"""
import datetime
import getpass
import sys
import time
from pathlib import Path

import py_trees
from py_trees.common import Access, Status

LOW_BATTERY = 20        # below this the robot must recharge
MOVE_COST = 5           # battery used for every tick of movement
CHARGE_RATE = 25        # battery gained for every tick at the dock
MOVE_TICKS = 4          # ticks needed to travel from the office to the staff room
RETURN_TICKS = 2        # ticks needed to travel back to the dock
ROUTES = ["main corridor", "side corridor", "garden path"]
MAX_TICKS = 20
TICK_PAUSE = 0.5        # seconds between ticks

OUT_DIR = Path(__file__).parent / "outputs"


# ---------------------------------------------------------------- base class
class RobotBehaviour(py_trees.behaviour.Behaviour):
    """A behaviour that gets its own blackboard client with the keys it needs.

    Subclasses list the keys they only read in READ and the keys they change in WRITE.
    All robot data lives on the blackboard, never in global variables.
    """
    READ = ()
    WRITE = ()

    def __init__(self, name):
        super().__init__(name)
        self.bb = self.attach_blackboard_client(name=name)
        for key in self.READ:
            self.bb.register_key(key, access=Access.READ)
        for key in self.WRITE:
            self.bb.register_key(key, access=Access.WRITE)


# ---------------------------------------------------------------- conditions
class BatteryOK(RobotBehaviour):
    """SUCCESS if the battery is at least 20% and the robot is not in the middle of charging."""
    READ = ("battery", "charging")

    def update(self):
        # 'charging' keeps the robot at the dock until it is full, instead of leaving at 21%
        if self.bb.battery >= LOW_BATTERY and not self.bb.charging:
            self.feedback_message = f"battery {self.bb.battery}%"
            return Status.SUCCESS
        self.feedback_message = f"battery {self.bb.battery}% (low or charging)"
        return Status.FAILURE


class ParcelAvailable(RobotBehaviour):
    """SUCCESS while there is a job: a parcel waiting at the office or already being carried."""
    READ = ("parcel_status",)

    def update(self):
        self.feedback_message = f"parcel {self.bb.parcel_status}"
        return Status.SUCCESS if self.bb.parcel_status in ("waiting", "carried") else Status.FAILURE


class PathClear(RobotBehaviour):
    """SUCCESS if the chosen route has no obstacle.

    It works like a sensor: when it sees the obstacle it also remembers that route as
    blocked, so the next attempt picks a different route.
    """
    READ = ("route", "obstacle_on")
    WRITE = ("blocked_routes",)

    def update(self):
        if self.bb.obstacle_on == self.bb.route:
            self.bb.blocked_routes = self.bb.blocked_routes + [self.bb.route]
            self.feedback_message = f"obstacle on {self.bb.route}"
            return Status.FAILURE
        self.feedback_message = f"{self.bb.route} is clear"
        return Status.SUCCESS


# ---------------------------------------------------------------- actions
class GoToDock(RobotBehaviour):
    """Drive to the dock (one tick) and charge until the battery is full."""
    WRITE = ("battery", "position", "charging")

    def update(self):
        if self.bb.position != "dock":
            self.bb.charging = True
            self.bb.position = "dock"
            self.feedback_message = "driving to the dock"
            return Status.RUNNING
        self.bb.charging = True
        self.bb.battery = min(100, self.bb.battery + CHARGE_RATE)
        if self.bb.battery < 100:
            self.feedback_message = f"charging, {self.bb.battery}%"
            return Status.RUNNING
        self.bb.charging = False
        self.feedback_message = "fully charged"
        return Status.SUCCESS


class PickParcel(RobotBehaviour):
    """Go to the office (one tick) and pick up the parcel."""
    WRITE = ("parcel_status", "position", "battery")

    def update(self):
        if self.bb.parcel_status == "carried":
            self.feedback_message = "already carrying the parcel"
            return Status.SUCCESS
        if self.bb.position != "office":
            self.bb.position = "office"
            self.bb.battery -= MOVE_COST
            self.feedback_message = "driving to the office"
            return Status.RUNNING
        self.bb.parcel_status = "carried"
        self.feedback_message = "parcel picked up"
        return Status.SUCCESS


class ChooseRoute(RobotBehaviour):
    """Pick the first route that is not known to be blocked."""
    READ = ("blocked_routes",)
    WRITE = ("route",)

    def update(self):
        for route in ROUTES:
            if route not in self.bb.blocked_routes:
                self.bb.route = route
                self.feedback_message = f"chose {route}"
                return Status.SUCCESS
        self.feedback_message = "every route is blocked"
        return Status.FAILURE


class MoveToDestination(RobotBehaviour):
    """Travel to the staff room. RUNNING for MOVE_TICKS ticks, using battery every tick."""
    READ = ("route",)
    WRITE = ("battery", "position")

    def initialise(self):
        self.ticks = 0          # called once each time the move starts

    def update(self):
        self.ticks += 1
        self.bb.battery -= MOVE_COST
        if self.ticks < MOVE_TICKS:
            self.bb.position = f"on the {self.bb.route} ({self.ticks}/{MOVE_TICKS})"
            self.feedback_message = f"moving, battery {self.bb.battery}%"
            return Status.RUNNING
        self.bb.position = "staff room"
        self.feedback_message = "reached the staff room"
        return Status.SUCCESS


class DeliverParcel(RobotBehaviour):
    """Hand over the parcel."""
    WRITE = ("parcel_status",)

    def update(self):
        self.bb.parcel_status = "delivered"
        self.feedback_message = "parcel delivered"
        return Status.SUCCESS


class ReturnToDock(RobotBehaviour):
    """Travel back to the dock after the job. RUNNING for RETURN_TICKS ticks."""
    WRITE = ("battery", "position")

    def initialise(self):
        self.ticks = 0

    def update(self):
        self.ticks += 1
        self.bb.battery -= MOVE_COST
        if self.ticks < RETURN_TICKS:
            self.bb.position = "returning to the dock"
            self.feedback_message = "returning"
            return Status.RUNNING
        self.bb.position = "dock"
        self.feedback_message = "back at the dock"
        return Status.SUCCESS


# ---------------------------------------------------------------- the tree
def build_tree():
    """Root Selector: try Recharge first, else Deliver, else Idle."""
    # Decorator 1, Inverter: the branch must start when the battery is NOT ok.
    # I reuse the BatteryOK condition and flip its result instead of writing a second condition.
    battery_low = py_trees.decorators.Inverter(name="Battery low?", child=BatteryOK("BatteryOK"))
    recharge = py_trees.composites.Sequence("Recharge", memory=False,
                                            children=[battery_low, GoToDock("GoToDock")])

    # Decorator 2, Retry: if the chosen route is blocked, the whole attempt fails;
    # Retry runs it again (up to 3 times, one per route), and ChooseRoute then picks a new route.
    attempt = py_trees.composites.Sequence("Try a route", memory=True, children=[
        ChooseRoute("ChooseRoute"), PathClear("PathClear"), MoveToDestination("MoveToDestination")])
    move_with_retry = py_trees.decorators.Retry(name="Retry other route", child=attempt,
                                                num_failures=len(ROUTES))

    # memory=True: steps that already succeeded (like PickParcel) are not repeated on the next tick
    deliver = py_trees.composites.Sequence("Deliver", memory=True, children=[
        ParcelAvailable("ParcelAvailable"), PickParcel("PickParcel"), move_with_retry,
        DeliverParcel("DeliverParcel"), ReturnToDock("ReturnToDock")])

    idle = py_trees.behaviours.Success(name="Idle at dock")

    # memory=False on the root: every tick starts again from the first child,
    # so a low battery interrupts whatever the robot was doing.
    return py_trees.composites.Selector("Robot", memory=False, children=[recharge, deliver, idle])


SCENARIOS = {
    "normal": {"battery": 100, "obstacle_on": None},
    "low_battery": {"battery": 15, "obstacle_on": None},
    "obstacle": {"battery": 100, "obstacle_on": "main corridor"},
    # extra case: enough battery to start, but it drops below 20% on the way
    "low_on_route": {"battery": 30, "obstacle_on": None},
}


def reset_blackboard(start):
    """Write the starting values of a scenario on the blackboard."""
    writer = py_trees.blackboard.Client(name="Scenario setup")
    for key in ("battery", "charging", "parcel_status", "position", "route", "obstacle_on", "blocked_routes"):
        writer.register_key(key, access=Access.WRITE)
    writer.battery = start["battery"]
    writer.charging = False
    writer.parcel_status = "waiting"
    writer.position = "office"      # the robot waits at the office for a parcel
    writer.route = None
    writer.obstacle_on = start["obstacle_on"]
    writer.blocked_routes = []
    return writer


def run_scenario(name, pause):
    lines = []

    def out(text=""):
        print(text)
        lines.append(text)

    py_trees.blackboard.Blackboard.clear()
    state = reset_blackboard(SCENARIOS[name])
    tree = py_trees.trees.BehaviourTree(build_tree())

    out(f"Scenario: {name}   (run by {getpass.getuser()}, {datetime.datetime.now():%Y-%m-%d %H:%M:%S})")
    out(f"Start: battery {state.battery}%, obstacle on: {state.obstacle_on}")
    for tick in range(1, MAX_TICKS + 1):
        tree.tick()
        out(f"\n--- Tick {tick} | battery {state.battery}% | position: {state.position} | "
            f"parcel: {state.parcel_status} | route: {state.route} | blocked: {state.blocked_routes}")
        out(py_trees.display.unicode_tree(tree.root, show_status=True))
        # stop once the job is done and the robot is idle at the dock
        if tree.root.current_child is not None and tree.root.current_child.name == "Idle at dock":
            out(f"Job finished after {tick} ticks.")
            break
        time.sleep(pause)
    OUT_DIR.mkdir(exist_ok=True)
    (OUT_DIR / f"scenario_{name}.txt").write_text("\n".join(lines), encoding="utf-8")


def main():
    sys.stdout.reconfigure(encoding="utf-8")       # the tree uses unicode status symbols
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    pause = 0 if "--fast" in sys.argv else TICK_PAUSE
    names = args or list(SCENARIOS)

    # Save the tree diagram once (ASCII, statuses not shown)
    OUT_DIR.mkdir(exist_ok=True)
    (OUT_DIR / "tree_diagram.txt").write_text(py_trees.display.unicode_tree(build_tree()), encoding="utf-8")

    for name in names:
        if name not in SCENARIOS:
            print(f"Unknown scenario '{name}'. Choose from {list(SCENARIOS)}.")
            continue
        run_scenario(name, pause)
        print("\n" + "=" * 70 + "\n")


if __name__ == "__main__":
    main()
