# LCA 4: Design a Safe Robot Brain

Avichal Trivedi, 24215206, B.Sc. Data Science and Artificial Intelligence (Hons.)
BDA403-6N Agentic AI, 6BDA, CHRIST (Deemed to be University), Delhi NCR Campus

## Step 1: Scenario

I chose **A. Canteen Order Robot**. The robot stands at the canteen counter, takes an order on its screen, checks stock, takes payment, collects the food from the kitchen and carries it to the customer's table.

It has three risky actions:
- taking money;
- serving food to someone who may be allergic;
- moving through a crowded canteen carrying hot food on a low battery.

## Step 2: Back-chaining from the goal

**Goal (as a condition): "Customer has the right food and has paid."**

I asked "what must be true before this?" four times:

| Level | Condition that must be true | Action that makes it true |
|---|---|---|
| 0 (goal) | Customer has the food and has paid | Hand over food |
| 1 | Robot is at the table with the food on its tray | Move to table |
| 1 | Payment is confirmed | Take payment |
| 2 | Food is on the tray | Collect food from kitchen |
| 2 | Battery is enough for the trip (h >= 0) | Go to charging dock, charge |
| 2 | The item is safe for this customer (no declared allergen) | (check only; if it fails, do not serve) |
| 3 | The item (or an accepted alternative) is in stock | Offer a similar item |
| 3 | The order is known | Take order on screen |
| 4 | A customer is at the counter | (wait at counter) |

As a chain:

Customer at counter? -> Take order -> Item in stock? (else offer alternative) -> No allergen? -> Take payment -> Payment confirmed? -> Collect food -> Battery enough for trip? -> Move to table -> Hand over food -> **Goal**

<!-- pagebreak -->

## Step 3: Behavior tree

![behavior tree](behavior_tree.png)

| Requirement | In my tree |
|---|---|
| at least 1 Selector | 2: root "Canteen robot", "Item available?" |
| at least 2 Sequences | 7: Recharge, Serve order, Take order, Alternative, Payment, Deliver, Safe stop |
| at least 3 Conditions | 8 (5 normal + 3 red safety checks) |
| at least 4 Actions | 11 |
| at least 10 nodes | 28 |

The root Selector tries its children from top to bottom on every tick:
1. Recharge, if the battery is below 20%;
2. otherwise Serve order;
3. if serving fails halfway with food on the tray, Safe stop;
4. otherwise Wait at counter.

<!-- pagebreak -->

## Step 4: Tracing three situations

S = SUCCESS, F = FAILURE, R = RUNNING, "not run" = never ticked.

### Situation 1: normal order

Battery 80%, a customer orders a veg sandwich (in stock, no allergens declared), pays by UPI, and the table is close (trip cost 10%).

| Node | Result |
|---|---|
| Battery < 20%? | F |
| Recharge | F |
| Customer at counter? | S |
| Take order on screen | S |
| Item in stock? | S (Alternative not run) |
| No declared allergen? | S |
| Take payment | S |
| Payment confirmed? | S |
| Collect food from kitchen | R, then S |
| h = 80 - 10 - 15 = 55 >= 0? | S |
| Move to table | R (a few ticks), then S |
| Hand over food | S |
| Serve order / Canteen robot | S / S (Safe stop and Wait not run) |

**Why:** the battery was fine, so Recharge failed at once and the Selector moved to Serve order, where every check passed.

### Situation 2: item out of stock

Battery 70%. The customer orders masala dosa, which is out of stock, and accepts idli instead.

| Node | Result |
|---|---|
| Battery < 20%? | F |
| Customer at counter? / Take order on screen | S / S |
| Item in stock? | F |
| Offer a similar item | S |
| Customer accepts? | S |
| Alternative / Item available? | S / S |
| No declared allergen? (checked on idli) | S |
| Payment, Collect, h = 70 - 10 - 15 = 45 >= 0? | S |
| Move to table, Hand over food | R then S, S |
| Serve order | S |

**Why:** the "Item available?" Selector fell back to its second child when the first condition failed. The allergen check comes after this Selector, so it checks the item actually served.

### Situation 3: battery too low for the trip

Battery 28%, which is above the 20% recharge line. The table is at the far end of the canteen (trip cost 18%).

| Node | Result |
|---|---|
| Battery < 20%? | F (28% is not below 20%) |
| Take order, Item in stock?, No allergen? | S |
| Take payment / Payment confirmed? | S / S |
| Collect food from kitchen | S |
| h = 28 - 18 - 15 = -5 >= 0? | **F** |
| Move to table, Hand over food | not run |
| Deliver / Serve order | F / F |
| Food on tray? | S |
| Hand tray to staff | S |
| Go to charging dock | R, then S |
| Safe stop / Canteen robot | S / S |

**Why:** the simple 20% rule would have let the robot leave, but the control barrier saw that the trip would end below the 15% reserve. Serve order failed, so the Selector chose Safe stop: a staff member takes the food and the robot goes to charge.

<!-- pagebreak -->

## Step 5: Safety

### a) Guardrails (rules the robot must never break)

1. **Never hand over or even collect food before payment is confirmed.** On the tree this is the red "Payment confirmed?" check (Guardrail 1). It sits before "Collect food from kitchen". If the payment fails, the Payment sequence fails and no food leaves the kitchen.
2. **Never serve an item that contains an allergen the customer declared.** On the tree this is the red "No declared allergen in the item?" check (Guardrail 2). It comes after the stock Selector, so a substituted item is checked too.

### b) Control barrier

**h(x) = battery - trip_cost(table) - 15**

- `battery` is the current charge in %.
- `trip_cost(table)` is the estimated % used to go to that table and back to the counter.
- 15 is the reserve the robot must always keep.

**h must stay >= 0 after every move.** The check runs right before "Move to table" (red oval marked "Control barrier"). If the move would make h negative:
- the robot does not move;
- Deliver fails, and the root Selector picks Safe stop;
- the robot hands the tray to a staff member and goes to the charging dock.

The 20% recharge rule alone is not enough. Situation 3 shows a robot at 28% that would have run flat in the middle of a crowded canteen with hot food.

## Step 6: Connecting to an assistant

Two actions from the tree written as tools an assistant could call:

| Tool name | Inputs | What it returns |
|---|---|---|
| `take_payment` | `order_id` (text), `amount` (number, rupees), `method` ("upi" or "card") | `{"status": "paid", "transaction_id": "..."}` or `{"status": "failed", "reason": "..."}` |
| `move_to_table` | `table_no` (number), `carrying_food` (true/false) | `"arrived"`, `"path_blocked"` or `"blocked_by_barrier"` (when h would go below 0) |

The barrier and the guardrails live inside the tools, not only in the assistant's prompt. Even if the model asks to move with too little battery, `move_to_table` refuses and says why. In the same way, the code that collects food refuses until `take_payment` has returned "paid".

## Step 7: Mentor feedback

A photo of the tree goes in the Classroom stream under this activity's topic.
