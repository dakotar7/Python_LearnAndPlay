"""The 96-mission curriculum and its chapter prerequisite graph."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Lesson:
    number: int
    title: str
    concept: str
    mission: str
    hint: str
    stage: str


def arc(start: int, concept: str, rows: tuple[tuple[str, str, str], ...]) -> tuple[Lesson, ...]:
    stages = ("INTRODUCE", "GUIDED PRACTICE", "INDEPENDENT CHALLENGE")
    return tuple(Lesson(start+i, title, concept, mission, hint, stages[i])
                 for i, (title, mission, hint) in enumerate(rows))


BLOCK_LESSONS = (
    *arc(1, "Coordinates", (("Meet the Grid", "Place a block on the single glowing coordinate.", "x moves across and y moves down."),
                             ("Coordinate Trail", "Fill three marked locations by reading their coordinates.", "Hover over a square to check its (x, y)."),
                             ("Coordinate Constellation", "Complete the five-point coordinate pattern.", "Work one target at a time."))),
    *arc(4, "Function calls", (("Call place_block", "Run one place_block instruction.", "Parentheses mean: do this function now."),
                                ("Three Arguments", "Use block, x, and y arguments to complete the marker.", "Arguments are information given to a function."),
                                ("Call Sequence", "Build the target using a sequence of function calls.", "Python runs calls from top to bottom."))),
    *arc(7, "Variables", (("A Box Named x", "Store a coordinate in x and place a diamond there.", "A variable is a labeled memory box."),
                          ("Remember x and y", "Use two variables to remember one location.", "The names x and y can hold different numbers."),
                          ("Move the Variables", "Change saved coordinates to complete both markers.", "Change the value without changing the later instruction."))),
    *arc(10, "for loops", (("Repeat an Instruction", "Use a loop to place four wood blocks.", "The indented instruction repeats."),
                            ("Build Upward", "Use one loop to make a vertical pillar.", "A loop variable changes on every repetition."),
                            ("Bridge Builder", "Complete the long bridge with one compact loop.", "Count how many repetitions the bridge needs."))),
    *arc(13, "range", (("Stop Before Stop", "Use range to fill the marked interval.", "range stops before its final number."),
                        ("Choose Start and Stop", "Build only between the two boundary markers.", "range(start, stop) includes start, not stop."),
                        ("Predict the End", "Choose a range that lands on every target and no extra square.", "The last x will be stop - 1."))),
    *arc(16, "Nested loops", (("A Loop Inside a Loop", "Fill a small rectangular platform.", "The inside loop completes for each outside step."),
                               ("Rows and Columns", "Fill a taller area using x and y loops.", "One loop controls rows; the other controls columns."),
                               ("Platform Constructor", "Build the large target with nested loops.", "Trace one full inner loop before moving to the next row."))),
    *arc(19, "if / else", (("Make a Choice", "Use if/else to alternate two block types.", "A condition chooses exactly one branch."),
                            ("Even or Odd", "Generate striped terrain from even and odd coordinates.", "% 2 is 0 for even numbers."),
                            ("Checkerboard Logic", "Complete a two-color checkerboard using one condition.", "The parity of x + y alternates in both directions."))),
    *arc(22, "Defining functions", (("Name a Builder", "Define and call a function that builds a wall.", "def teaches Python a new named action."),
                                     ("Reuse the Builder", "Call the same builder twice to make two towers.", "Reusable code should not be copied and pasted."),
                                     ("Beacon Capstone", "Use your builder function to complete the academy beacon.", "Break the structure into a base, column, and light."))),
)

ROBOT_LESSONS = (
    *arc(1, "Instruction sequences", (("One Step at a Time", "Move Byte to the nearby crystal and collect it.", "Commands run from top to bottom."),
                                       ("Longer Sequence", "Use a longer straight sequence without overshooting.", "Count squares before adding commands."),
                                       ("Sequence Checkpoint", "Write the complete ordered program independently.", "Collect only after Byte reaches the crystal."))),
    *arc(4, "Debugging", (("Find the Bonk", "Run the faulty route, identify the bad command, and repair it.", "A bug is evidence about what to change."),
                           ("Too Far", "Repair a program that moves one step too many.", "Compare expected and actual positions."),
                           ("Debugging Checkpoint", "Iterate on a route until it succeeds.", "Change one thing between runs."))),
    *arc(7, "Orientation state", (("Which Way Is Byte Facing?", "Turn, move, and observe Byte's remembered direction.", "The orange pointer shows orientation."),
                                   ("Two Corners", "Navigate two turns while tracking orientation.", "Turning changes direction, not position."),
                                   ("Orientation Checkpoint", "Solve the corner maze independently.", "Mentally update direction after every turn."))),
    *arc(10, "Applying for loops", (("Compress Three Moves", "Replace repeated moves with a repeat block.", "The result stays the same while the program gets shorter."),
                                     ("Choose the Count", "Set the loop count for a longer corridor.", "Count gaps between Byte and the crystal."),
                                     ("Loop Checkpoint", "Solve using a repeat block instead of copied moves.", "A short program can still perform many actions."))),
    *arc(13, "Boolean questions", (("True or False", "Ask whether Byte is at the crystal before collecting.", "A Boolean answer is True or False."),
                                    ("Safe Collection", "Use a Boolean collection block at the end of a route.", "The action runs only when the question is True."),
                                    ("Boolean Checkpoint", "Complete the mission using conditional collection.", "First make the condition become True."))),
    *arc(16, "if / else sensors", (("Ask path_clear", "Use a sensor step to react to one barrier.", "If clear, move; otherwise, turn."),
                                    ("Reactive Route", "Repeat sensor decisions around a longer obstacle.", "Each sensor step checks the current state again."),
                                    ("Sensor Checkpoint", "Solve the reactive maze using sensor blocks.", "Do not guess the obstacle; ask the program."))),
    *arc(19, "while loops", (("Move Until", "Use while to move until Byte reaches the crystal.", "while repeats while its condition is True."),
                              ("Unknown Distance", "Solve a longer corridor without counting its length.", "The condition controls when repetition stops."),
                              ("While Checkpoint", "Use condition-based repetition independently.", "Make sure the loop can eventually stop."))),
    *arc(22, "Defining functions", (("Name a Route", "Call a named route function.", "A function gives a useful name to a group of commands."),
                                     ("Reuse a Route", "Use the route function on a more complex maze.", "Hide detail behind a meaningful name."),
                                     ("Algorithm Capstone", "Complete the final maze with a decomposed route function.", "Divide the big route into smaller ideas."))),
)

GALAXY_LESSONS = (
    *arc(1, "Numeric variables", (("Meet gravity", "Change the gravity variable and observe.", "Variables can store decimal numbers."),
                                   ("Weak Gravity", "Set a weaker value and watch the orbit.", "Change only gravity."),
                                   ("Variable Checkpoint", "Choose and test a gravity value independently.", "Record the value you tested."))),
    *arc(4, "Controlled experiments", (("Change One Thing", "Run a one-variable gravity experiment.", "Keep everything else the same."),
                                        ("Compare Two Runs", "Reset and compare weak and strong gravity.", "A fair comparison starts from the same system."),
                                        ("Experiment Checkpoint", "Collect enough frames of fair evidence.", "Observe before deciding what happened."))),
    *arc(7, "Velocity", (("Speed Changes Position", "Launch a planet and observe its speed.", "Velocity describes motion each frame."),
                          ("Slow and Fast", "Compare two launches with different speeds.", "A longer drag creates more speed."),
                          ("Velocity Checkpoint", "Create a controlled-speed launch.", "Release after choosing the launch strength."))),
    *arc(10, "Vectors", (("x and y Motion", "Launch diagonally so both velocity components are nonzero.", "A vector combines direction and amount."),
                          ("Choose a Direction", "Launch toward the requested quadrant.", "Drag direction controls the signs of vx and vy."),
                          ("Vector Checkpoint", "Demonstrate independent x and y motion.", "A purely horizontal drag has almost no y component."))),
    *arc(13, "Update loops", (("One Frame", "Observe position changing every frame.", "Each update adds velocity to position."),
                               ("Two Hundred Updates", "Run the system for 200 measured frames.", "Animation is a fast repetition loop."),
                               ("Update Checkpoint", "Run and verify a sustained simulation.", "State must be saved between frames."))),
    *arc(16, "Measurement", (("Measure Distance", "Launch into the marked safe-distance band.", "Distance can be calculated from dx and dy."),
                              ("Tune an Orbit", "Adjust a launch using its measured trail.", "Measure, change one value, and try again."),
                              ("Measurement Checkpoint", "Maintain a measured safe orbit.", "A long trail provides better evidence."))),
    *arc(19, "Objects", (("A Body Has Data", "Create another Body with its own position and velocity.", "An object groups related data."),
                          ("Different Kinds", "Add a planet and a black hole object.", "Objects can share structure but have different kinds."),
                          ("Object Checkpoint", "Build a system containing multiple object types.", "Inspect the object count."))),
    *arc(22, "Collections", (("A List of Bodies", "Create enough bodies for Python to update as a collection.", "A list holds many objects."),
                              ("Update Every Object", "Run a crowded system long enough to see interactions.", "A loop applies the same rule to each object."),
                              ("Simulation Capstone", "Trigger a supernova collection of particles.", "Complexity can emerge from one repeated particle rule."))),
)

EVOLUTION_LESSONS = (
    *arc(1, "Attributes", (("Inspect One Creature", "Click a creature and read one stored trait.", "Attributes belong to an object."),
                            ("Compare Two Creatures", "Inspect creatures with different speeds.", "Compare the same attribute."),
                            ("Attribute Checkpoint", "Find a creature meeting the requested trait threshold.", "Read the data rather than guessing from color."))),
    *arc(4, "Hypotheses", (("Make a Prediction", "Choose which trait you expect to help.", "A hypothesis is a testable prediction."),
                            ("Test the Prediction", "Run one generation after predicting.", "Record the prediction before the result."),
                            ("Hypothesis Checkpoint", "Predict and test independently.", "A surprising result is still useful evidence."))),
    *arc(7, "Randomness", (("Different Each Time", "Reset twice and observe different populations.", "Random choices make runs vary."),
                            ("Random Mutation", "Run a generation containing random trait changes.", "The exact changes are not predetermined."),
                            ("Randomness Checkpoint", "Demonstrate variation across generations.", "Look at the spread, not one creature."))),
    *arc(10, "Probability", (("Chance from 0 to 1", "Set mutation chance and interpret its value.", "0 means never; 1 means always."),
                              ("Low and High Chance", "Compare low and high mutation settings.", "Probability affects frequency, not certainty."),
                              ("Probability Checkpoint", "Use a high probability to create measurable variation.", "One run may still be unusual."))),
    *arc(13, "Averages", (("Add Then Divide", "Calculate the population's average speed.", "Average is sum divided by count."),
                           ("Compare Averages", "Record averages across two generations.", "Averages summarize a whole list."),
                           ("Average Checkpoint", "Use averages to describe population change.", "Compare the same trait each time."))),
    *arc(16, "Filtering", (("Keep Matching Items", "Filter creatures using a food condition.", "Filtering keeps only items passing a test."),
                            ("Count Survivors", "Analyze how many creatures pass the filter.", "len gives the size of the filtered list."),
                            ("Filtering Checkpoint", "Build and interpret a survivor subset.", "State the condition clearly."))),
    *arc(19, "Models", (("A Simplified World", "Identify one simplification in the simulation.", "A model represents only selected parts of reality."),
                         ("Change the Model", "Change food and observe the simulated outcome.", "Model parameters define the world."),
                         ("Model Checkpoint", "Use the model to answer a specific question.", "Conclusions apply to the model's rules."))),
    *arc(22, "Controlled variables", (("Change One Variable", "Change food while holding mutation steady.", "A controlled experiment changes one thing."),
                                       ("Collect Three Runs", "Record evidence across three generations.", "Repeated results are stronger evidence."),
                                       ("Research Capstone", "Complete a controlled multi-generation investigation.", "Connect the changed variable to measured evidence."))),
)

LABS = {
    "blocks": {"title": "Block Builder Academy", "unlock": {}, "lessons": BLOCK_LESSONS},
    "robot": {"title": "Robot Algorithm Range", "unlock": {"blocks": 6}, "lessons": ROBOT_LESSONS},
    "galaxy": {"title": "Galactic Simulation Institute", "unlock": {"blocks": 12, "robot": 6}, "lessons": GALAXY_LESSONS},
    "evolution": {"title": "Creature Data Research Lab", "unlock": {"blocks": 24, "robot": 18, "galaxy": 21}, "lessons": EVOLUTION_LESSONS},
}
LAB_ORDER = ("blocks", "robot", "galaxy", "evolution")
CHAPTER_GATES = {
    ("robot", 2): {"blocks": 12}, ("robot", 3): {"blocks": 21}, ("robot", 4): {"blocks": 24},
    ("galaxy", 2): {"robot": 12}, ("galaxy", 3): {"robot": 18}, ("galaxy", 4): {"robot": 24},
    ("evolution", 2): {"galaxy": 24}, ("evolution", 3): {"robot": 21}, ("evolution", 4): {"robot": 24},
}


def completed_count(progress: dict, lab: str) -> int:
    return len(set(progress.get("completed", {}).get(lab, [])))


def lab_unlocked(progress: dict, lab: str) -> bool:
    return all(completed_count(progress, required) >= count for required, count in LABS[lab]["unlock"].items())


def level_requirements(lab: str, level: int) -> dict[str, int]:
    chapter = (level - 1) // 6 + 1
    return {**LABS[lab]["unlock"], **CHAPTER_GATES.get((lab, chapter), {})}


def level_unlocked(progress: dict, lab: str, level: int) -> bool:
    if not 1 <= level <= 24:
        return False
    requirements = level_requirements(lab, level)
    if not all(completed_count(progress, name) >= count for name, count in requirements.items()):
        return False
    return level == 1 or level - 1 in progress.get("completed", {}).get(lab, [])


def total_stars(progress: dict) -> int:
    return sum(completed_count(progress, lab) for lab in LAB_ORDER)


def next_objective(progress: dict) -> str:
    for lab in LAB_ORDER:
        count = completed_count(progress, lab)
        if count >= 24:
            continue
        level = count + 1
        requirements = level_requirements(lab, level)
        missing = [(name, needed) for name, needed in requirements.items() if completed_count(progress, name) < needed]
        if missing:
            name, needed = missing[0]
            return f"Earn {needed} stars in {LABS[name]['title']} to open the next chapter."
        return f"Next: {LABS[lab]['title']} — Mission {level}"
    return "All 96 academy missions complete. Keep creating in the sandboxes!"
